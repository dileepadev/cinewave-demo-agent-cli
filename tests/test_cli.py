import httpx
import pytest
from typer.testing import CliRunner

from cinewave_cli import main
from conftest import CARD, FakeCineWave

runner = CliRunner()
ASKS = [{"type": "data-approval", "id": "c1", "data": CARD}]


def says(text: str) -> list[dict[str, str]]:
    return [{"type": "text-delta", "delta": text}, {"type": "text-end"}]


@pytest.fixture
def signed_in(server: FakeCineWave) -> None:
    result = runner.invoke(main.app, ["login"], input="a@example.com\nright\n")
    assert "Signed in as Alice" in result.output
    assert "right" not in result.output


@pytest.fixture
def at_keyboard(monkeypatch: pytest.MonkeyPatch) -> None:
    class Stdin:
        def isatty(self) -> bool:
            return True

    monkeypatch.setattr(main.sys, "stdin", Stdin())


def test_signing_in_is_required() -> None:
    result = runner.invoke(main.app, ["chat", "hi"])
    assert result.exit_code == 1
    assert "cinewave login" in result.output


@pytest.mark.usefixtures("signed_in")
class TestSignedIn:
    def test_whoami_and_logout(self, server: FakeCineWave) -> None:
        assert "Alice <a@example.com>" in runner.invoke(main.app, ["whoami"]).output
        assert "Signed out" in runner.invoke(main.app, ["logout"]).output
        assert server.logged_out == ["refresh1"]
        assert runner.invoke(main.app, ["whoami"]).exit_code == 1

    def test_a_conversation(self, server: FakeCineWave) -> None:
        server.answers = [says("Hello **you**"), says("Again"), says("Fresh")]
        result = runner.invoke(main.app, ["chat"], input="hi\nmore\n/new\nhi\n/exit\n")
        assert "Hello you" in result.output
        assert server.chats == [
            {"message": "hi"},
            {"message": "more", "conversation_id": "conv1"},
            {"message": "hi"},
        ]

    def test_links_point_to_the_portal(self, server: FakeCineWave) -> None:
        server.answers = [says("[Pay](/checkout/b1)")]
        result = runner.invoke(main.app, ["chat", "pay"])
        assert "http://localhost:3000/checkout/b1" in result.output

    @pytest.mark.usefixtures("at_keyboard")
    @pytest.mark.parametrize(
        ("typed", "sent"), [("y\n", True), ("n\n", False), ("\n", False), ("", False)]
    )
    def test_confirmations(
        self, server: FakeCineWave, monkeypatch: pytest.MonkeyPatch, typed: str, sent: bool
    ) -> None:
        answers = iter([typed.strip()] if typed else [])

        def read(*_: object, **__: object) -> str:
            try:
                return next(answers)
            except StopIteration:
                raise EOFError from None

        monkeypatch.setattr(main.console, "input", read)
        server.answers = [ASKS, says("Done")]
        main.turn(main.make_client(), message="hold A2")
        assert server.chats[1] == {"approvals": {"c1": sent}, "conversation_id": "conv1"}

    def test_a_script_can_never_confirm(self, server: FakeCineWave) -> None:
        server.answers = [ASKS, says("Nothing changed")]
        result = runner.invoke(main.app, ["chat", "hold A2"], input="y\ny\n")
        assert "Hold 1 seat" in result.output
        assert server.chats[1]["approvals"] == {"c1": False}

    def test_escape_sequences_are_removed(self, server: FakeCineWave) -> None:
        server.answers = [says("safe\x1b]0;owned\x07 \x1b[2Jtext\x9b2J")]
        output = runner.invoke(main.app, ["chat", "hi"]).output
        assert "safe" in output
        assert not {"\x1b", "\x07", "\x9b"} & set(output)

    def test_errors_are_one_line(self, server: FakeCineWave) -> None:
        server.answers = [[{"type": "error", "errorText": "CineAgent couldn't answer."}]]
        result = runner.invoke(main.app, ["chat", "hi"])
        assert (result.exit_code, "couldn't answer" in result.output) == (1, True)

        server.chat_error = httpx.Response(429, json={"detail": "Too many messages."})
        result = runner.invoke(main.app, ["chat", "hi"])
        assert (result.exit_code, "Too many messages." in result.output) == (1, True)

        server.down = True
        result = runner.invoke(main.app, ["chat", "hi"])
        assert "Can't reach CineAgent" in result.output
        assert "Traceback" not in result.output
