#!/usr/bin/env python3
# filename_hint: src/ticktick_field_guide/config_loader.py

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    output_dir: Path
    config_path: Path


@dataclass(frozen=True)
class TickTickConfig:
    live_test_project_name: str | None
    live_test_project_id: str | None
    live_project_fallback_names: list[str]
    live_create_allowed_project_names: list[str]
    config_path: Path | None


def resolve_config_path(config_path: Path | None = None) -> Path:
    if config_path is not None:
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        return config_path

    for candidate in (Path("config/config.yaml"), Path("config/config.example.yaml")):
        if candidate.exists():
            return candidate

    raise FileNotFoundError("No config file found in config/config.yaml or config/config.example.yaml")


def resolve_ticktick_config_path(config_path: Path | None = None, *, config_dir: Path | None = None) -> Path | None:
    if config_path is not None:
        if not config_path.exists():
            raise FileNotFoundError(f"TickTick config file not found: {config_path}")
        return config_path

    candidates: list[Path] = []
    if config_dir is not None:
        candidates.extend([config_dir / "ticktick.yaml", config_dir / "ticktick.example.yaml"])
    candidates.extend([Path("config/ticktick.yaml"), Path("config/ticktick.example.yaml")])

    seen: set[Path] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        if candidate.exists():
            return candidate
    return None


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def parse_simple_yaml(path: Path) -> dict[str, object]:
    data: dict[str, object] = {}
    current_list_key: str | None = None

    for lineno, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if raw_line.lstrip().startswith("- "):
            if current_list_key is None:
                raise ValueError(f"Invalid YAML list item in {path} at line {lineno}")
            item = raw_line.lstrip()[2:].strip()
            values = data.setdefault(current_list_key, [])
            if not isinstance(values, list):
                raise ValueError(f"Invalid YAML structure in {path} at line {lineno}")
            values.append(_strip_quotes(item))
            continue

        if ":" not in raw_line:
            raise ValueError(f"Invalid YAML line in {path} at line {lineno}: {raw_line}")

        key, value = raw_line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            raise ValueError(f"Missing YAML key in {path} at line {lineno}")

        if value:
            data[key] = _strip_quotes(value)
            current_list_key = None
        else:
            data[key] = []
            current_list_key = key

    return data


def load_app_config(config_path: Path | None = None) -> AppConfig:
    resolved_path = resolve_config_path(config_path)
    raw = parse_simple_yaml(resolved_path)
    try:
        return AppConfig(
            output_dir=Path(str(raw["output_dir"])),
            config_path=resolved_path,
        )
    except KeyError as exc:
        raise ValueError(f"Missing required config key: {exc.args[0]}") from exc


def _get_optional_string(raw: dict[str, object], key: str) -> str | None:
    value = raw.get(key)
    if value in (None, "", []):
        return None
    if isinstance(value, list):
        raise TypeError(f"{key} must be a string")
    return str(value)


def _get_string_list(raw: dict[str, object], key: str) -> list[str]:
    value = raw.get(key, [])
    if isinstance(value, list):
        return [str(item) for item in value]
    raise TypeError(f"{key} must be a list")


def load_ticktick_config(config_path: Path | None = None, *, config_dir: Path | None = None) -> TickTickConfig:
    resolved_path = resolve_ticktick_config_path(config_path, config_dir=config_dir)
    if resolved_path is None:
        return TickTickConfig(
            live_test_project_name=None,
            live_test_project_id=None,
            live_project_fallback_names=["TickTickPlayOffs", "Inbox", "Reminder"],
            live_create_allowed_project_names=[],
            config_path=None,
        )

    raw = parse_simple_yaml(resolved_path)
    return TickTickConfig(
        live_test_project_name=_get_optional_string(raw, "live_test_project_name"),
        live_test_project_id=_get_optional_string(raw, "live_test_project_id"),
        live_project_fallback_names=_get_string_list(raw, "live_project_fallback_names")
        or ["TickTickPlayOffs", "Inbox", "Reminder"],
        live_create_allowed_project_names=_get_string_list(raw, "live_create_allowed_project_names"),
        config_path=resolved_path,
    )


def override_config(config: AppConfig, *, output_dir: Path | None = None) -> AppConfig:
    return replace(config, output_dir=output_dir or config.output_dir)
