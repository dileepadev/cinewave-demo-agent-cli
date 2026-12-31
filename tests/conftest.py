"""No test may touch the real keyring, the real configuration or the network."""

import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx
import keyring
import pytest
from keyring.backend import KeyringBackend
from keyring.errors import NoKeyringError

from cinewave_cli import main
from cinewave_cli.client import Client
from cinewave_cli.config import Config
from cinewave_cli.session import SessionStore

CARD = {"tool_call_id": "c1", "title": "Hold 1 seat", "lines": ["Orbit Nine", "Seats A2"]}


class MemoryKeyring(KeyringBackend):
    priority = 1  # type: ignore[assignment]

    def __init__(self) -> None:
        super().__init__()
        self.values: dict[tuple[str, str], str] = {}
        self.missing = False

    def _check(self) -> None:
        if self.missing:
            raise NoKeyringError

    def get_password(self, service: str, username: str) -> str | None:
        self._check()
        return self.values.get((service, username))

    def set_password(self, service: str, username: str, password: str) -> None:
        self._check()
        self.values[service, username] = password

    def delete_password(self, service: str, username: str) -> None:
        self._check()
        del self.values[service, username]


@dataclass
class FakeCineWave:
    """Both APIs. `answers` are the streams that the agent gives, in order."""

    answers: list[list[dict[str, Any]]] = field(default_factory=list)
    chats: list[dict[str, Any]] = field(default_factory=list)
    generation: int = 0
    expires_in: int = 900
    chat_error: httpx.Response | None = None
    down: bool = False
    logged_out: list[str] = field(default_factory=list)

    def tokens(self) -> httpx.Response:
        self.generation += 1
        user = {"email": "a@example.com", "name": "Alice", "role": "customer", "is_demo": False}
        return httpx.Response(
            200,
            json={
                "access_token": f"access{self.generation}",
                "refresh_token": f"refresh{self.generation}",
                "expires_in": self.expires_in,
                "user": user,
            },
        )

    def handle(self, request: httpx.Request) -> httpx.Response:
        if self.down:
            raise httpx.ConnectError("down")
        body = json.loads(request.content) if request.content else {}
        path = request.url.path
        if path == "/v1/auth/login":
            if body["password"] != "right":
                detail = "The email or password is wrong."
                return httpx.Response(401, json={"code": "bad_credentials", "detail": detail})
            return self.tokens()
        if path == "/v1/auth/refresh":
            if body["refresh_token"] != f"refresh{self.generation}":
                return httpx.Response(401, json={"detail": "No."})
            return self.tokens()
        if path == "/v1/auth/logout":
            self.logged_out.append(body["refresh_token"])
            return httpx.Response(204)
        if request.headers["authorization"] != f"Bearer access{self.generation}":
            return httpx.Response(401, json={"detail": "Sign in to continue."})
        if path == "/v1/me":
            return httpx.Response(
                200, json={"email": "a@example.com", "name": "Alice", "role": "customer"}
            )
        assert path == "/v1/chat"
        self.chats.append(body)
        if self.chat_error:
            return self.chat_error
        chunks = [f"data: {json.dumps(c)}\n\n" for c in self.answers.pop(0)]
        return httpx.Response(
            200,
            text="".join([*chunks, "data: [DONE]\n\n"]),
            headers={"x-conversation-id": "conv1", "content-type": "text/event-stream"},
        )


@pytest.fixture(autouse=True)
def memory_keyring() -> Iterator[MemoryKeyring]:
    before = keyring.get_keyring()
    memory = MemoryKeyring()
    keyring.set_keyring(memory)
    yield memory
    keyring.set_keyring(before)


@pytest.fixture
def server() -> FakeCineWave:
    return FakeCineWave()


@pytest.fixture
def store(tmp_path: Path) -> SessionStore:
    return SessionStore("http://localhost:8000", tmp_path / "config")


@pytest.fixture
def client(server: FakeCineWave, store: SessionStore) -> Client:
    return Client(Config(), store, httpx.MockTransport(server.handle))


@pytest.fixture(autouse=True)
def cli_uses_the_fake(
    monkeypatch: pytest.MonkeyPatch, server: FakeCineWave, store: SessionStore
) -> None:
    transport = httpx.MockTransport(server.handle)
    monkeypatch.setattr(main, "make_client", lambda: Client(Config.from_env(), store, transport))
