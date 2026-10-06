"""Where to send uploads and with which key."""

from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_BASE = "https://api-staging.quillsort.com/v2"


@dataclass
class Settings:
    base: str
    key: str
    timeout: float = 30.0


class ConfigError(Exception):
    pass


def load() -> Settings:
    key = os.environ.get("QS_API_KEY")
    if not key:
        raise ConfigError("Set QS_API_KEY.")
    return Settings(os.environ.get("QS_API_BASE", DEFAULT_BASE), key)
