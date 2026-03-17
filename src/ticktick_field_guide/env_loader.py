#!/usr/bin/env python3
# filename_hint: src/ticktick_field_guide/env_loader.py

from __future__ import annotations

import os
from pathlib import Path


def load_dotenv(path: Path = Path(".env")) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("'").strip('"')
    return values


def get_env_value(key: str, dotenv_values: dict[str, str] | None = None) -> str | None:
    if key in os.environ:
        return os.environ[key]
    if dotenv_values is not None:
        return dotenv_values.get(key)
    return None
