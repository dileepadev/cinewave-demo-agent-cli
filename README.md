# CineWave Agent CLI

> Chat with CineAgent, the assistant of the CineWave demo cinema, in your terminal. Find a movie, hold seats, and look after your bookings. Nothing changes until you type yes.

[![CI](https://github.com/dileepadev/cinewave-demo-agent-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/dileepadev/cinewave-demo-agent-cli/actions/workflows/ci.yml)
[![CodeQL](https://github.com/dileepadev/cinewave-demo-agent-cli/actions/workflows/codeql.yml/badge.svg)](https://github.com/dileepadev/cinewave-demo-agent-cli/actions/workflows/codeql.yml)

**Demo project.** The cinema and its movies are made up, and payments run in test mode only.

**Stack:** Python 3.14 · Typer · Rich · HTTPX · uv

```text
You: Hold E4, E5 for Orbit Nine
╭─ Hold 2 seats ───────────────────────╮
│ Orbit Nine                           │
│ Fri 1 Jan, 19:30, Hall 1             │
│ Seats E4, E5                         │
│ LKR 3,000, to pay within 10 minutes  │
╰──────────────────────────────────────╯
Confirm? [y/n] (n): y
Seats E4, E5 for Orbit Nine are held for ten minutes.
```

## The four repositories

| Repository | What it does |
| --- | --- |
| [cinewave-demo-core-api](https://github.com/dileepadev/cinewave-demo-core-api) | Accounts, catalog, bookings, payments, admin |
| [cinewave-demo-agent-api](https://github.com/dileepadev/cinewave-demo-agent-api) | CineAgent, the assistant that finds movies and holds seats |
| [cinewave-demo-portal](https://github.com/dileepadev/cinewave-demo-portal) | The web app for customers and staff |
| **cinewave-demo-agent-cli** (this one) | CineAgent in the terminal |

## Quickstart

1. Start CineWave on your computer with the [core API's quickstart](https://github.com/dileepadev/cinewave-demo-core-api#quickstart).
2. Install the CLI with [uv](https://docs.astral.sh/uv/):

   ```bash
   uv tool install git+https://github.com/dileepadev/cinewave-demo-agent-cli
   ```

3. Sign in with the demo account, and chat:

   ```bash
   cinewave login --demo
   cinewave chat
   ```

## Commands

| Command | What it does |
| --- | --- |
| `cinewave login` | Signs in. The password is asked for, never taken as an option |
| `cinewave login --demo` | Signs in to the public demo account |
| `cinewave chat` | Starts a chat. `/new` starts again, `/exit` leaves |
| `cinewave chat "My bookings"` | Asks one thing and exits. Works in scripts, which can never confirm an action |
| `cinewave whoami` | Shows who is signed in |
| `cinewave logout` | Signs out, here and on the server |

## Configuration

| Variable | Default |
| --- | --- |
| `CINEWAVE_CORE_API_URL` | `http://localhost:8000` |
| `CINEWAVE_AGENT_API_URL` | `http://localhost:9000` |
| `CINEWAVE_PORTAL_URL` | `http://localhost:3000`, for the checkout links |

An address on another computer must use `https://`.

## Security

- The session is kept in your system's keyring. Where there is none, it goes to a file that only you can read, and `login` says so.
- Access tokens last 15 minutes and are renewed by themselves. Tokens are never printed.
- Confirmations default to no, and show what the core API says will happen.
- Terminal control codes in answers are removed.

## Development

```bash
uv sync
uv run ruff check . && uv run ruff format --check .
uv run pyright
uv run pytest
```

The tests use fake servers and a fake keyring, so they never touch your own session.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
