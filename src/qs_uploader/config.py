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
    """QS_API_KEY is required; QS_API_BASE overrides the API address (for example for staging)."""
    key = os.environ.get("QS_API_KEY", "").strip()
    if not key:
        raise ConfigError("Set QS_API_KEY to an API key from Settings → API keys.")
    return Settings(os.environ.get("QS_API_BASE", DEFAULT_BASE), key, float(os.environ.get("QS_TIMEOUT", "30")))
