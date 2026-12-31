"""Where CineWave is. The defaults are the local Docker Compose stack."""

import ipaddress
import os
from dataclasses import dataclass
from typing import Self
from urllib.parse import urlsplit


class CliError(Exception):
    """A problem to show to the user as one line."""


def _is_local(host: str) -> bool:
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


@dataclass(frozen=True)
class Config:
    core_url: str = "http://localhost:8000"
    agent_url: str = "http://localhost:9000"
    portal_url: str = "http://localhost:3000"

    @classmethod
    def from_env(cls) -> Self:
        urls = {
            "core_url": "CINEWAVE_CORE_API_URL",
            "agent_url": "CINEWAVE_AGENT_API_URL",
            "portal_url": "CINEWAVE_PORTAL_URL",
        }
        values = {k: os.environ[v].rstrip("/") for k, v in urls.items() if os.environ.get(v)}
        for name, url in values.items():
            parts = urlsplit(url)
            # The password and tokens go to these addresses, so they must not travel in the clear.
            secure = parts.scheme == "https" or (
                parts.scheme == "http" and _is_local(parts.hostname or "")
            )
            if not secure:
                raise CliError(f"{urls[name]} must start with https://, or be on this computer.")
        return cls(**values)
