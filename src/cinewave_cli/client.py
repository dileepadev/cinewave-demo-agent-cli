"""Talks to the core API for the sign-in, and to the agent API for the chat."""

import json
from collections.abc import Iterator
from contextlib import suppress
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from . import __version__
from .config import CliError, Config
from .session import Session, SessionStore, User

EXPIRED = "Your session has ended. Run `cinewave login` to sign in again."


def _problem(response: httpx.Response) -> str:
    """The API's own explanation, if it gave one."""
    response.read()
    with suppress(ValueError):
        body = response.json()
        if isinstance(body, dict) and isinstance(body.get("detail"), str):
            return body["detail"]
    return f"CineWave answered with an error ({response.status_code}). Try again later."


class Client:
    def __init__(
        self, config: Config, store: SessionStore, transport: httpx.BaseTransport | None = None
    ) -> None:
        self.config = config
        self.store = store
        self.session = store.load()
        self.conversation_id: str | None = None
        # The first answer of a free model or a sleeping host can take a while.
        self._http = httpx.Client(
            transport=transport,
            timeout=httpx.Timeout(15, read=90),
            headers={"User-Agent": f"cinewave-cli/{__version__}"},
        )

    def close(self) -> None:
        self._http.close()

    def _post(self, path: str, body: dict[str, Any]) -> httpx.Response:
        try:
            return self._http.post(f"{self.config.core_url}{path}", json=body)
        except httpx.HTTPError as exc:
            raise CliError(f"Can't reach CineWave at {self.config.core_url}.") from exc

    def _keep(self, tokens: dict[str, Any]) -> bool:
        self.session = Session(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            expires_at=datetime.now(UTC) + timedelta(seconds=tokens["expires_in"]),
            user=User.model_validate(tokens["user"]),
        )
        return self.store.save(self.session)

    def login(self, email: str, password: str) -> bool:
        response = self._post("/v1/auth/login", {"email": email, "password": password})
        if response.is_error:
            raise CliError(_problem(response))
        return self._keep(response.json())

    def logout(self) -> None:
        """Forget the session here even if the server can't be told."""
        if self.session:
            token = self.session.refresh_token.get_secret_value()
            with suppress(CliError):
                self._post("/v1/auth/logout", {"refresh_token": token})
        self.store.clear()
        self.session = None

    def _refresh(self) -> None:
        if self.session is None:
            raise CliError(EXPIRED)
        used = self.session.refresh_token
        # Another terminal may have refreshed already. A refresh token works only once.
        stored = self.store.load()
        if stored and stored.refresh_token != used:
            self.session = stored
            return
        response = self._post("/v1/auth/refresh", {"refresh_token": used.get_secret_value()})
        if response.status_code == 401:
            self.store.clear()
            self.session = None
            raise CliError(EXPIRED)
        if response.is_error:
            raise CliError(_problem(response))
        self._keep(response.json())

    def _signed_in(self) -> Session:
        if self.session is None:
            raise CliError("You aren't signed in. Run `cinewave login` first.")
        if self.session.expires_at - datetime.now(UTC) < timedelta(minutes=1):
            self._refresh()
        return self.session

    def whoami(self) -> User:
        for attempt in range(2):
            token = self._signed_in().access_token.get_secret_value()
            try:
                response = self._http.get(
                    f"{self.config.core_url}/v1/me", headers={"Authorization": f"Bearer {token}"}
                )
            except httpx.HTTPError as exc:
                raise CliError(f"Can't reach CineWave at {self.config.core_url}.") from exc
            if response.status_code == 401 and not attempt:
                self._refresh()
                continue
            if response.is_error:
                raise CliError(_problem(response))
            return User.model_validate(response.json())
        raise CliError(EXPIRED)

    def chat(self, **body: Any) -> Iterator[dict[str, Any]]:
        """Send `message` or `approvals`, and yield the stream's chunks."""
        if self.conversation_id:
            body["conversation_id"] = self.conversation_id
        for attempt in range(2):
            token = self._signed_in().access_token.get_secret_value()
            try:
                with self._http.stream(
                    "POST",
                    f"{self.config.agent_url}/v1/chat",
                    json=body,
                    headers={"Authorization": f"Bearer {token}"},
                ) as response:
                    # A refused token means that nothing ran, so trying again is safe.
                    if response.status_code == 401 and not attempt:
                        self._refresh()
                        continue
                    if response.is_error:
                        raise CliError(_problem(response))
                    self.conversation_id = response.headers.get("x-conversation-id")
                    for line in response.iter_lines():
                        data = line.removeprefix("data: ")
                        if data != line and data != "[DONE]":
                            yield json.loads(data)
                    return
            except httpx.ConnectError as exc:
                raise CliError(f"Can't reach CineAgent at {self.config.agent_url}.") from exc
            except (httpx.HTTPError, ValueError) as exc:
                raise CliError(
                    "The connection was lost. If you had just confirmed something, ask for "
                    "your bookings before you try again."
                ) from exc
        raise CliError(EXPIRED)
