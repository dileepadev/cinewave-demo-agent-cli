"""The `cinewave` command."""

import re
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated, Any

import typer
from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.text import Text

from . import __version__
from .client import Client
from .config import CliError, Config
from .session import SessionStore

app = typer.Typer(
    help="Chat with CineAgent, the assistant of the CineWave demo cinema.",
    no_args_is_help=True,
    pretty_exceptions_enable=False,  # Its tracebacks print local variables, tokens included.
)
console = Console()
errors = Console(stderr=True)

DEMO = ("demo@cinewave.example", "cinewave-demo")
WORKING = {
    "list_movies": "Looking at the movies",
    "movie_details": "Reading about the movie",
    "find_showtimes": "Looking for showtimes",
    "seat_map": "Checking the seats",
    "my_bookings": "Looking at your bookings",
    "hold_seats": "Checking the seats",
    "cancel_booking": "Looking at your booking",
}
# Everything a terminal could take as a command, except new lines and tabs
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")


def clean(text: str) -> str:
    return CONTROL.sub("", text)


def make_client() -> Client:
    config = Config.from_env()
    return Client(config, SessionStore(config.core_url))


@contextmanager
def connected() -> Iterator[Client]:
    client = None
    try:
        client = make_client()
        yield client
    except CliError as exc:
        errors.print(Text(clean(str(exc)), style="red"))
        raise typer.Exit(1) from exc
    finally:
        if client:
            client.close()


@app.command()
def login(
    demo: Annotated[bool, typer.Option("--demo", help="Use the public demo account.")] = False,
) -> None:
    """Sign in with a CineWave account."""
    with connected() as client:
        if demo:
            email, password = DEMO
        else:
            email = Prompt.ask("Email", console=console)
            password = Prompt.ask("Password", console=console, password=True)
        in_keyring = client.login(email.strip(), password)
        name = client.session.user.name if client.session else email
        console.print(Text(f"Signed in as {clean(name)}.", style="green"))
        if not in_keyring:
            console.print("No keyring was found, so the session is in a file only you can read.")


@app.command()
def logout() -> None:
    """Sign out, here and on the server."""
    with connected() as client:
        client.logout()
        console.print("Signed out.")


@app.command()
def whoami() -> None:
    """Show who is signed in."""
    with connected() as client:
        user = client.whoami()
        console.print(Text(clean(f"{user.name} <{user.email}>")))


@app.command()
def chat(
    message: Annotated[str | None, typer.Argument(help="Ask one thing and exit.")] = None,
) -> None:
    """Chat with CineAgent."""
    with connected() as client:
        if message is not None:
            if not turn(client, message=message):
                raise typer.Exit(1)
            return
        console.print("[bold]CineAgent[/bold]  /new starts again, /exit leaves.\n")
        while True:
            try:
                message = Prompt.ask("[bold cyan]You[/bold cyan]", console=console).strip()
            except EOFError, KeyboardInterrupt:
                console.print()
                return
            if message in ("/exit", "/quit"):
                return
            if message == "/new":
                client.conversation_id = None
                console.print("A new chat.\n")
            elif message:
                try:
                    turn(client, message=message)
                except KeyboardInterrupt:
                    console.print("\nStopped reading. CineAgent still finishes its answer.")
                except CliError as exc:
                    errors.print(Text(clean(str(exc)), style="red"))
                    if client.session is None:
                        raise typer.Exit(1) from exc
                console.print()


def turn(client: Client, **body: Any) -> bool:
    """One message, with every confirmation it leads to. False if CineAgent failed."""
    while True:
        cards, ok = show(client, client.chat(**body))
        if not cards:
            return ok
        body = {"approvals": {card["tool_call_id"]: ask(card) for card in cards}}


def show(client: Client, chunks: Iterator[dict[str, Any]]) -> tuple[list[dict[str, Any]], bool]:
    """Print the answer while it arrives, and return the open confirmations."""
    answer, cards, ok = "", [], True

    def view() -> Markdown:
        # The agent links to pages of the portal, such as the checkout.
        absolute = answer.replace("](/", f"]({client.config.portal_url}/")
        return Markdown(absolute, hyperlinks=False)

    status = console.status("Thinking")
    live = Live(console=console, auto_refresh=False)
    status.start()
    try:
        for chunk in chunks:
            match chunk.get("type"):
                case "text-delta":
                    if not answer:
                        status.stop()
                        live.start()
                    answer += clean(chunk["delta"])
                    live.update(view(), refresh=console.is_terminal)
                case "text-end":
                    answer += "\n\n"
                case "tool-input-start":
                    status.update(WORKING.get(chunk.get("toolName", ""), "Thinking"))
                case "data-approval":
                    cards.append(chunk["data"])
                case "error":
                    ok = False
                    status.stop()
                    errors.print(Text(clean(chunk["errorText"]), style="red"))
    finally:
        status.stop()
        live.stop()
    return cards, ok


def ask(card: dict[str, Any]) -> bool:
    """Only a typed yes is a yes."""
    lines = Text(clean("\n".join(card.get("lines", []))))
    title = Text(clean(card.get("title", "Confirm this action")), style="bold")
    console.print(Panel(lines, title=title, title_align="left", expand=False))
    if not sys.stdin.isatty():
        console.print("Declined: a confirmation needs someone at the keyboard.")
        return False
    try:
        return Confirm.ask("Confirm?", console=console, default=False)
    except EOFError, KeyboardInterrupt:
        console.print()
        return False


def show_version(value: bool) -> None:
    if value:
        console.print(__version__)
        raise typer.Exit


@app.callback()
def main(
    version: Annotated[
        bool, typer.Option("--version", callback=show_version, is_eager=True, help="Show it.")
    ] = False,
) -> None:
    pass
