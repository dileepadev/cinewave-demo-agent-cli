import stat
from pathlib import Path

import httpx
import pytest

from cinewave_cli.client import Client
from cinewave_cli.config import CliError, Config
from cinewave_cli.session import SessionStore
from conftest import FakeCineWave, MemoryKeyring

HELLO = [{"type": "text-delta", "delta": "Hello"}]


def test_tokens_go_to_the_keyring(
    client: Client, memory_keyring: MemoryKeyring, tmp_path: Path
) -> None:
    assert client.login("a@example.com", "right")
    assert "refresh1" in next(iter(memory_keyring.values.values()))
    assert not list(tmp_path.rglob("*.json"))


def test_without_a_keyring_they_go_to_a_private_file(
    client: Client, store: SessionStore, memory_keyring: MemoryKeyring, tmp_path: Path
) -> None:
    memory_keyring.missing = True
    assert not client.login("a@example.com", "right")
    file = tmp_path / "config" / "session.json"
    assert stat.S_IMODE(file.stat().st_mode) == 0o600
    assert stat.S_IMODE(file.parent.stat().st_mode) == 0o700
    loaded = store.load()
    assert loaded
    assert loaded.user.name == "Alice"
    # Another server never gets this server's tokens
    assert SessionStore("https://other.example", file.parent).load() is None
    client.logout()
    assert not file.exists()


def test_tokens_are_not_in_a_printed_session(client: Client) -> None:
    client.login("a@example.com", "right")
    assert "access1" not in repr(client.session)


def test_a_wrong_password(client: Client) -> None:
    with pytest.raises(CliError, match="email or password is wrong"):
        client.login("a@example.com", "wrong")


def test_an_expiring_token_is_refreshed(client: Client, server: FakeCineWave) -> None:
    server.expires_in = 30
    client.login("a@example.com", "right")
    server.answers = [HELLO]
    assert list(client.chat(message="hi")) == HELLO
    assert server.generation == 2


def test_a_refused_token_is_refreshed_once(
    client: Client, server: FakeCineWave, store: SessionStore
) -> None:
    client.login("a@example.com", "right")
    assert client.session
    client.session.access_token = type(client.session.access_token)("stale")
    server.answers = [HELLO]
    assert list(client.chat(message="hi")) == HELLO
    assert len(server.chats) == 1
    saved = store.load()
    assert saved
    assert saved.refresh_token.get_secret_value() == "refresh2"


def test_two_terminals_share_a_refresh(client: Client, server: FakeCineWave) -> None:
    client.login("a@example.com", "right")
    other = Client(Config(), client.store, httpx.MockTransport(server.handle))
    other._refresh()
    assert client.whoami().name == "Alice"
    assert server.generation == 2


def test_an_ended_session(client: Client, server: FakeCineWave, store: SessionStore) -> None:
    client.login("a@example.com", "right")
    server.generation = 9
    with pytest.raises(CliError, match="session has ended"):
        client.whoami()
    assert store.load() is None


def test_signing_out_works_offline(
    client: Client, server: FakeCineWave, store: SessionStore
) -> None:
    client.login("a@example.com", "right")
    server.down = True
    client.logout()
    assert store.load() is None


@pytest.mark.parametrize(
    ("url", "allowed"),
    [
        ("https://api.example.com/", True),
        ("http://localhost:8000", True),
        ("http://127.0.0.1:8000", True),
        ("http://[::1]:8000", True),
        ("http://api.example.com", False),
        ("http://localhost.example.com", False),
        ("api.example.com", False),
    ],
)
def test_passwords_never_travel_in_the_clear(
    monkeypatch: pytest.MonkeyPatch, url: str, allowed: bool
) -> None:
    monkeypatch.setenv("CINEWAVE_CORE_API_URL", url)
    if allowed:
        assert Config.from_env().core_url == url.rstrip("/")
    else:
        with pytest.raises(CliError, match="https://"):
            Config.from_env()
