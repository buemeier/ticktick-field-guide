#!/usr/bin/env python3
# filename_hint: tests/test_smoke.py

from datetime import datetime, timezone
from pathlib import Path

from ticktick_field_guide.config_loader import TickTickConfig, load_app_config, load_ticktick_config
from ticktick_field_guide.env_loader import load_dotenv
from ticktick_field_guide.live_experiments import (
    _build_live_field_scan_specs,
    _build_live_test_payloads,
    _compare_field_outcomes,
    _guard_create_target,
    _pick_target_project,
)
from ticktick_field_guide.ticktick_api import TickTickProject


def test_load_app_config_reads_output_dir(tmp_path: Path) -> None:
    config_path = tmp_path / "config.yaml"
    config_path.write_text("output_dir: output\n", encoding="utf-8")

    config = load_app_config(config_path)

    assert config.output_dir == Path("output")
    assert config.config_path == config_path


def test_load_dotenv_reads_simple_env_file(tmp_path: Path) -> None:
    env_path = tmp_path / ".env"
    env_path.write_text(
        "\n".join(
            [
                "# comment",
                "TICKTICK_API_TOKEN=secret-token",
                "TICKTICK_TEST_PROJECT_NAME=TickTickPlayOffs",
            ]
        ),
        encoding="utf-8",
    )

    values = load_dotenv(env_path)

    assert values["TICKTICK_API_TOKEN"] == "secret-token"
    assert values["TICKTICK_TEST_PROJECT_NAME"] == "TickTickPlayOffs"


def test_load_ticktick_config_reads_project_rules(tmp_path: Path) -> None:
    config_dir = tmp_path / "config"
    config_dir.mkdir(parents=True)
    config_path = config_dir / "ticktick.yaml"
    config_path.write_text(
        "\n".join(
            [
                "live_test_project_name: TickTickPlayOffs",
                "live_test_project_id:",
                "live_project_fallback_names:",
                "  - TickTickPlayOffs",
                "  - Reminder",
                "live_create_allowed_project_names:",
                "  - TickTickPlayOffs",
            ]
        ),
        encoding="utf-8",
    )

    config = load_ticktick_config(config_dir=config_dir)

    assert config.live_test_project_name == "TickTickPlayOffs"
    assert config.live_project_fallback_names == ["TickTickPlayOffs", "Reminder"]
    assert config.live_create_allowed_project_names == ["TickTickPlayOffs"]
    assert config.config_path == config_path


def test_pick_target_project_prefers_name() -> None:
    projects = [
        TickTickProject(id="1", name="Work", group_id=None, view_mode=None, kind=None, raw={}),
        TickTickProject(id="2", name="Inbox", group_id=None, view_mode=None, kind=None, raw={}),
    ]

    chosen = _pick_target_project(projects, preferred_name="Inbox", preferred_id=None)

    assert chosen.id == "2"


def test_pick_target_project_uses_fallback_order() -> None:
    projects = [
        TickTickProject(id="1", name="Reminder", group_id=None, view_mode=None, kind=None, raw={}),
        TickTickProject(id="2", name="TickTickPlayOffs", group_id=None, view_mode=None, kind=None, raw={}),
    ]

    chosen = _pick_target_project(
        projects,
        preferred_name=None,
        preferred_id=None,
        fallback_names=["TickTickPlayOffs", "Reminder"],
    )

    assert chosen.id == "2"


def test_build_live_test_payloads_returns_four_payloads() -> None:
    project = TickTickProject(id="project-1", name="Inbox", group_id=None, view_mode=None, kind=None, raw={})
    payloads = _build_live_test_payloads(project, now=datetime(2026, 3, 17, 10, 0, tzinfo=timezone.utc))

    assert len(payloads) == 4
    assert payloads[0]["payload"]["projectId"] == "project-1"
    assert payloads[1]["payload"]["reminders"] == ["TRIGGER:PT0S"]
    assert payloads[3]["payload"]["repeatFlag"] == "RRULE:FREQ=DAILY;INTERVAL=1"


def test_build_live_field_scan_specs_covers_unclear_fields() -> None:
    project = TickTickProject(id="project-1", name="TickTickPlayOffs", group_id=None, view_mode=None, kind=None, raw={})
    specs = _build_live_field_scan_specs(project, now=datetime(2026, 3, 17, 10, 0, tzinfo=timezone.utc))

    labels = [spec["label"] for spec in specs]

    assert "🏷️ tags" in labels
    assert "📅 due-only" in labels
    assert "☑️ checklist-items" in labels
    assert any("items" in spec["payload"] for spec in specs)


def test_compare_field_outcomes_distinguishes_accepted_and_ignored() -> None:
    outcomes = _compare_field_outcomes(
        {"tags": ["a"], "createdTime": "2020-01-02T03:04:05+0000"},
        {"id": "task-1", "tags": ["a"]},
        ["tags", "createdTime"],
    )

    assert outcomes == [
        {"field": "tags", "outcome": "accepted"},
        {"field": "createdTime", "outcome": "ignored"},
    ]


def test_compare_field_outcomes_detects_coerced_values() -> None:
    outcomes = _compare_field_outcomes(
        {"status": 1, "dueDate": "2026-03-17T13:19:00+0000"},
        {"status": 0, "dueDate": "2026-03-17T13:19:00.000+0000"},
        ["status", "dueDate"],
    )

    assert outcomes == [
        {"field": "status", "outcome": "coerced"},
        {"field": "dueDate", "outcome": "accepted"},
    ]


def test_guard_create_target_blocks_wrong_project() -> None:
    project = TickTickProject(id="project-1", name="Reminder", group_id=None, view_mode=None, kind=None, raw={})
    config = TickTickConfig(
        live_test_project_name="TickTickPlayOffs",
        live_test_project_id=None,
        live_project_fallback_names=["TickTickPlayOffs", "Reminder"],
        live_create_allowed_project_names=["TickTickPlayOffs"],
        config_path=None,
    )

    try:
        _guard_create_target(project, config)
    except ValueError as exc:
        assert "TickTickPlayOffs" in str(exc)
    else:
        raise AssertionError("Expected create guard to block the wrong project")
