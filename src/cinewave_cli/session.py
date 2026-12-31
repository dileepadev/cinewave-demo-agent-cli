"""The sign-in, kept in the system's keyring, or in a private file where there is none."""

import os
from contextlib import suppress
from datetime import datetime
from pathlib import Path

import keyring
from keyring.errors import KeyringError
from platformdirs import user_config_path
from pydantic import BaseModel, SecretStr, ValidationError, field_serializer

SERVICE = "cinewave-cli"


class User(BaseModel):
    email: str
    name: str
    role: str
    is_demo: bool = False


class Session(BaseModel):
    access_token: SecretStr
    refresh_token: SecretStr
    expires_at: datetime
    user: User

    @field_serializer("access_token", "refresh_token", when_used="json")
    def reveal(self, value: SecretStr) -> str:
        return value.get_secret_value()


class SessionStore:
    """One session per server, so a token never goes to another one."""

    def __init__(self, core_url: str, directory: Path | None = None) -> None:
        self._key = core_url
        self._file = (directory or user_config_path("cinewave")) / "session.json"

    def load(self) -> Session | None:
        raw = None
        with suppress(KeyringError):
            raw = keyring.get_password(SERVICE, self._key)
        if raw is None and self._file.exists():
            server, _, saved = self._file.read_text().partition("\n")
            raw = saved if server == self._key else None
        try:
            return Session.model_validate_json(raw) if raw else None
        except ValidationError:
            return None

    def save(self, session: Session) -> bool:
        """True if the keyring took it, False if it went to the file."""
        raw = session.model_dump_json()
        try:
            keyring.set_password(SERVICE, self._key, raw)
        except KeyringError:
            self._file.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            # Written to a new file that only this user could ever open, then moved into place
            temporary = self._file.with_suffix(f".{os.getpid()}")
            temporary.unlink(missing_ok=True)
            with os.fdopen(
                os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w"
            ) as file:
                file.write(f"{self._key}\n{raw}")
            temporary.replace(self._file)
            return False
        self._file.unlink(missing_ok=True)
        return True

    def clear(self) -> None:
        with suppress(KeyringError):
            if keyring.get_password(SERVICE, self._key) is not None:
                keyring.delete_password(SERVICE, self._key)
        self._file.unlink(missing_ok=True)
