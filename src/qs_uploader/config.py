"""Where to send uploads and with which key."""

from __future__ import annotations

import os
import tomllib
from pathlib import Path
from dataclasses import dataclass

DEFAULT_BASE = "https://api-staging.quillsort.com/v2"
CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


@dataclass
class Settings:
    base: str
    key: str
    timeout: float = 30.0


class ConfigError(Exception):
    pass


def load(env: str = "staging") -> Settings:
    path = CONFIG_DIR / f"{env}.toml"
    if not path.is_file():
        raise ConfigError(f"No config for environment {env!r} ({path}).")
    with path.open("rb") as f:
        c = tomllib.load(f)
    key = c.get("api_key") or os.environ.get(c.get("api_key_env", "QS_API_KEY"), "")
    if not key:
        raise ConfigError(f"No API key for {env!r}: set api_key or {c.get('api_key_env', 'QS_API_KEY')}.")
    return Settings(c.get("api_base", DEFAULT_BASE), key, float(c.get("timeout", 30)))
