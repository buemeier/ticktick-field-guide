#!/usr/bin/env python3
# filename_hint: src/ticktick_field_guide/live_experiments.py

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone, tzinfo
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .config_loader import TickTickConfig, load_ticktick_config
from .env_loader import get_env_value, load_dotenv
from .io_utils import ensure_dir, save_json
from .ticktick_api import TickTickApiError, TickTickClient, TickTickProject


def _normalize_name(value: str) -> str:
    return " ".join(value.casefold().split())


def _last_sunday(year: int, month: int) -> int:
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)
    last_day = next_month - timedelta(days=1)
    while last_day.weekday() != 6:
        last_day -= timedelta(days=1)
    return last_day.day


def _fallback_european_timezone(name: str, reference: datetime | None = None) -> tzinfo:
    if name not in {"Europe/Copenhagen", "Europe/Oslo", "Europe/Paris"}:
        return timezone.utc

    reference = reference or datetime.utcnow()
    year = reference.year
    dst_start_day = _last_sunday(year, 3)
    dst_end_day = _last_sunday(year, 10)
    dst_start = datetime(year, 3, dst_start_day, 1, 0, 0)
    dst_end = datetime(year, 10, dst_end_day, 1, 0, 0)

    is_dst = dst_start <= reference.replace(tzinfo=None) < dst_end
    offset_hours = 2 if is_dst else 1
    return timezone(timedelta(hours=offset_hours), name=name)


def _resolve_timezone(name: str, reference: datetime | None = None) -> tzinfo:
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        return _fallback_european_timezone(name, reference=reference)


def _format_ticktick_datetime(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000")


def _format_ticktick_allday(day: datetime) -> str:
    local_midnight = day.replace(hour=0, minute=0, second=0, microsecond=0)
    return _format_ticktick_datetime(local_midnight)


def _project_summary(project: TickTickProject) -> dict[str, Any]:
    return {
        "id": project.id,
        "name": project.name,
        "groupId": project.group_id,
        "viewMode": project.view_mode,
        "kind": project.kind,
    }


def _pick_target_project(
    projects: list[TickTickProject],
    preferred_name: str | None,
    preferred_id: str | None,
    fallback_names: list[str] | None = None,
) -> TickTickProject:
    if preferred_id:
        for project in projects:
            if project.id == preferred_id:
                return project
        raise ValueError(f"Could not find project with id {preferred_id}")

    if preferred_name:
        normalized = _normalize_name(preferred_name)
        for project in projects:
            if _normalize_name(project.name) == normalized:
                return project
        raise ValueError(f"Could not find project with name {preferred_name!r}")

    normalized_fallbacks = fallback_names or ["TickTickPlayOffs", "Inbox", "Reminder"]
    for wanted in (_normalize_name(name) for name in normalized_fallbacks):
        for project in projects:
            if _normalize_name(project.name) == wanted:
                return project

    return projects[0]


def _build_live_test_payloads(project: TickTickProject, *, now: datetime) -> list[dict[str, Any]]:
    tz_name = "Europe/Copenhagen"
    base = now.astimezone(_resolve_timezone(tz_name, reference=now)).replace(second=0, microsecond=0)
    timed_start = base + timedelta(hours=2)
    timed_due = timed_start + timedelta(hours=1)
    all_day_day = (base + timedelta(days=1)).replace(hour=0, minute=0)
    recurring_day = (base + timedelta(days=2)).replace(hour=0, minute=0)
    stamp = base.strftime("%Y-%m-%d %H:%M")

    return [
        {
            "label": "🟢 simple",
            "payload": {
                "title": f"🧪 API test • simple • {stamp}",
                "projectId": project.id,
                "content": "🎯 Simple create test from ticktick-field-guide.",
                "priority": 0,
            },
        },
        {
            "label": "🟡 timed",
            "payload": {
                "title": f"🧪 API test • timed • {stamp}",
                "projectId": project.id,
                "priority": 1,
                "timeZone": tz_name,
                "startDate": _format_ticktick_datetime(timed_start),
                "dueDate": _format_ticktick_datetime(timed_due),
                "isAllDay": False,
                "reminders": ["TRIGGER:PT0S"],
            },
        },
        {
            "label": "🟠 all-day",
            "payload": {
                "title": f"🧪 API test • all-day • {stamp}",
                "projectId": project.id,
                "priority": 0,
                "timeZone": tz_name,
                "startDate": _format_ticktick_allday(all_day_day),
                "dueDate": _format_ticktick_allday(all_day_day),
                "isAllDay": True,
            },
        },
        {
            "label": "🔁 recurrence",
            "payload": {
                "title": f"🧪 API test • recurrence • {stamp}",
                "projectId": project.id,
                "priority": 0,
                "timeZone": tz_name,
                "startDate": _format_ticktick_allday(recurring_day),
                "dueDate": _format_ticktick_allday(recurring_day),
                "isAllDay": True,
                "repeatFlag": "RRULE:FREQ=DAILY;INTERVAL=1",
            },
        },
    ]


def _build_live_field_scan_specs(project: TickTickProject, *, now: datetime) -> list[dict[str, Any]]:
    tz_name = "Europe/Copenhagen"
    base = now.astimezone(_resolve_timezone(tz_name, reference=now)).replace(second=0, microsecond=0)
    timed_due = base + timedelta(hours=4)
    created_time = datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
    stamp = base.strftime("%Y-%m-%d %H:%M")

    return [
        {
            "label": "🏷️ tags",
            "payload": {
                "title": f"🧪 API test • tags • {stamp}",
                "projectId": project.id,
                "tags": ["api-test", "ticktick-playoffs"],
            },
            "field_checks": ["tags"],
            "notes": "Tests whether tags can be set directly on create.",
        },
        {
            "label": "📅 due-only",
            "payload": {
                "title": f"🧪 API test • due-only • {stamp}",
                "projectId": project.id,
                "timeZone": tz_name,
                "dueDate": _format_ticktick_datetime(timed_due),
                "isAllDay": False,
            },
            "field_checks": ["dueDate", "timeZone", "isAllDay"],
            "notes": "Tests whether due date works without startDate.",
        },
        {
            "label": "🕰️ createdTime",
            "payload": {
                "title": f"🧪 API test • createdTime • {stamp}",
                "projectId": project.id,
                "createdTime": _format_ticktick_datetime(created_time),
            },
            "field_checks": ["createdTime"],
            "notes": "Tests whether createdTime is accepted or ignored on create.",
        },
        {
            "label": "📦 status",
            "payload": {
                "title": f"🧪 API test • status • {stamp}",
                "projectId": project.id,
                "status": 1,
            },
            "field_checks": ["status"],
            "notes": "Tests whether status can be set directly on create.",
        },
        {
            "label": "☑️ checklist-items",
            "payload": {
                "title": f"🧪 API test • checklist • {stamp}",
                "projectId": project.id,
                "items": [
                    {"title": "First item"},
                    {"title": "Second item"},
                ],
            },
            "field_checks": ["items"],
            "notes": "Tests a likely checklist form through items[].",
        },
    ]


@dataclass
class TickTickLiveContext:
    client: TickTickClient
    token_present: bool
    preferred_project_name: str | None
    preferred_project_id: str | None
    fallback_project_names: list[str]
    allowed_create_project_names: list[str]
    ticktick_config_path: Path | None


def _pick_setting(env_key: str, config_value: str | None, dotenv_values: dict[str, str]) -> str | None:
    return get_env_value(env_key, dotenv_values) or config_value


def _normalize_field_value(value: Any) -> Any:
    if isinstance(value, str):
        return value.replace(".000+", "+")
    if isinstance(value, list):
        if all(isinstance(item, str) for item in value):
            return sorted(value)
        if all(isinstance(item, dict) and "title" in item for item in value):
            return [str(item["title"]) for item in value]
    return value


def _compare_field_outcomes(payload: dict[str, Any], response: dict[str, Any], field_checks: list[str]) -> list[dict[str, str]]:
    outcomes: list[dict[str, str]] = []
    for field in field_checks:
        if field in response:
            if _normalize_field_value(payload.get(field)) == _normalize_field_value(response.get(field)):
                outcome = "accepted"
            else:
                outcome = "coerced"
        elif field in payload:
            outcome = "ignored"
        else:
            outcome = "not_sent"
        outcomes.append({"field": field, "outcome": outcome})
    return outcomes


def _guard_create_target(project: TickTickProject, ticktick_config: TickTickConfig) -> None:
    if not ticktick_config.live_create_allowed_project_names:
        return

    allowed = {_normalize_name(name) for name in ticktick_config.live_create_allowed_project_names}
    if _normalize_name(project.name) not in allowed:
        allowed_display = ", ".join(ticktick_config.live_create_allowed_project_names)
        raise ValueError(
            "Live create is blocked by config. "
            f"Target project was {project.name!r}, but allowed projects are: {allowed_display}"
        )


def load_live_context(*, config_dir: Path | None = None) -> TickTickLiveContext:
    dotenv_values = load_dotenv()
    ticktick_config = load_ticktick_config(config_dir=config_dir)
    token = get_env_value("TICKTICK_API_TOKEN", dotenv_values)
    if not token:
        raise ValueError("TICKTICK_API_TOKEN is missing from the environment or .env")

    preferred_project_name = _pick_setting(
        "TICKTICK_TEST_PROJECT_NAME",
        ticktick_config.live_test_project_name,
        dotenv_values,
    )
    preferred_project_id = _pick_setting(
        "TICKTICK_TEST_PROJECT_ID",
        ticktick_config.live_test_project_id,
        dotenv_values,
    )
    insecure_ssl = (get_env_value("TICKTICK_INSECURE_SSL", dotenv_values) or "").strip().lower() in {
        "1",
        "true",
        "yes",
    }

    return TickTickLiveContext(
        client=TickTickClient(api_token=token, verify_ssl=not insecure_ssl),
        token_present=True,
        preferred_project_name=preferred_project_name,
        preferred_project_id=preferred_project_id,
        fallback_project_names=ticktick_config.live_project_fallback_names,
        allowed_create_project_names=ticktick_config.live_create_allowed_project_names,
        ticktick_config_path=ticktick_config.config_path,
    )


def run_live_probe(output_dir: Path, *, config_dir: Path | None = None) -> tuple[Path, Path]:
    context = load_live_context(config_dir=config_dir)
    projects = context.client.get_projects()

    report = {
        "format": "ticktick_live_probe",
        "project_count": len(projects),
        "preferred_project_name": context.preferred_project_name,
        "preferred_project_id": context.preferred_project_id,
        "fallback_project_names": context.fallback_project_names,
        "allowed_create_project_names": context.allowed_create_project_names,
        "ticktick_config_path": str(context.ticktick_config_path) if context.ticktick_config_path else None,
        "projects": [_project_summary(project) for project in projects],
    }

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"{stamp}_ticktick_live_probe.json"
    markdown_path = output_dir / f"{stamp}_ticktick_live_probe.md"

    save_json(report, json_path)
    ensure_dir(markdown_path.parent)
    markdown_path.write_text(render_live_probe_markdown(report), encoding="utf-8")
    return json_path, markdown_path


def render_live_probe_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# 🛰️ TickTick live probe",
        "",
        f"- Projects/lists found: `{report['project_count']}`",
        f"- Preferred project name: `{report['preferred_project_name'] or ''}`",
        f"- Preferred project id: `{report['preferred_project_id'] or ''}`",
        f"- TickTick-config: `{report['ticktick_config_path'] or ''}`",
        f"- Fallback order: `{', '.join(report['fallback_project_names'])}`",
        f"- Allowed create lists: `{', '.join(report['allowed_create_project_names'])}`",
        "",
        "## 📚 Projects found",
        "",
    ]

    for project in report["projects"]:
        lines.append(f"- `{project['name']}` → id `{project['id']}`")

    lines.append("")
    return "\n".join(lines)


def run_live_create_experiment(output_dir: Path, *, config_dir: Path | None = None) -> tuple[Path, Path]:
    context = load_live_context(config_dir=config_dir)
    projects = context.client.get_projects()
    target_project = _pick_target_project(
        projects,
        preferred_name=context.preferred_project_name,
        preferred_id=context.preferred_project_id,
        fallback_names=context.fallback_project_names,
    )
    _guard_create_target(
        target_project,
        TickTickConfig(
            live_test_project_name=context.preferred_project_name,
            live_test_project_id=context.preferred_project_id,
            live_project_fallback_names=context.fallback_project_names,
            live_create_allowed_project_names=context.allowed_create_project_names,
            config_path=context.ticktick_config_path,
        ),
    )

    now = datetime.now(tz=_resolve_timezone("Europe/Copenhagen"))
    experiments = _build_live_test_payloads(target_project, now=now)
    results: list[dict[str, Any]] = []

    for experiment in experiments:
        response = context.client.create_task(experiment["payload"])
        results.append(
            {
                "label": experiment["label"],
                "payload": experiment["payload"],
                "response": response,
            }
        )

    report = {
        "format": "ticktick_live_create_experiment",
        "target_project": _project_summary(target_project),
        "ticktick_config_path": str(context.ticktick_config_path) if context.ticktick_config_path else None,
        "allowed_create_project_names": context.allowed_create_project_names,
        "experiment_count": len(results),
        "results": results,
    }

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"{stamp}_ticktick_live_create_experiment.json"
    markdown_path = output_dir / f"{stamp}_ticktick_live_create_experiment.md"

    save_json(report, json_path)
    ensure_dir(markdown_path.parent)
    markdown_path.write_text(render_live_create_markdown(report), encoding="utf-8")
    return json_path, markdown_path


def render_live_create_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# 🧪 TickTick live create experiment",
        "",
        f"- Target project: `{report['target_project']['name']}` (`{report['target_project']['id']}`)",
        f"- TickTick-config: `{report['ticktick_config_path'] or ''}`",
        f"- Allowed create lists: `{', '.join(report['allowed_create_project_names'])}`",
        f"- Create attempts: `{report['experiment_count']}`",
        "",
        "## ✅ Results",
        "",
    ]

    for result in report["results"]:
        response = result["response"]
        response_id = response.get("id") or response.get("taskId") or ""
        lines.extend(
            [
                f"### {result['label']}",
                "",
                f"- Created id: `{response_id}`",
                "",
                "```json",
                json.dumps(result["payload"], ensure_ascii=False, indent=2),
                "```",
                "",
            ]
        )

    lines.extend(
        [
            "## 🧭 Next steps",
            "",
            "1. Check the TickTick UI to see whether dates, reminders, and recurrence look right.",
            "2. Export a fresh backup and compare it with the expected fields.",
            "3. Only then extend further into subtasks 🪜 and checklist ☑️.",
            "",
        ]
    )
    return "\n".join(lines)


def run_live_field_scan(output_dir: Path, *, config_dir: Path | None = None) -> tuple[Path, Path]:
    context = load_live_context(config_dir=config_dir)
    projects = context.client.get_projects()
    target_project = _pick_target_project(
        projects,
        preferred_name=context.preferred_project_name,
        preferred_id=context.preferred_project_id,
        fallback_names=context.fallback_project_names,
    )
    _guard_create_target(
        target_project,
        TickTickConfig(
            live_test_project_name=context.preferred_project_name,
            live_test_project_id=context.preferred_project_id,
            live_project_fallback_names=context.fallback_project_names,
            live_create_allowed_project_names=context.allowed_create_project_names,
            config_path=context.ticktick_config_path,
        ),
    )

    now = datetime.now(tz=_resolve_timezone("Europe/Copenhagen"))
    specs = _build_live_field_scan_specs(target_project, now=now)
    results: list[dict[str, Any]] = []

    for spec in specs:
        payload = spec["payload"]
        try:
            response = context.client.create_task(payload)
            results.append(
                {
                    "label": spec["label"],
                    "payload": payload,
                    "response": response,
                    "field_outcomes": _compare_field_outcomes(payload, response, spec["field_checks"]),
                    "notes": spec["notes"],
                    "success": True,
                }
            )
        except TickTickApiError as exc:
            results.append(
                {
                    "label": spec["label"],
                    "payload": payload,
                    "error": str(exc),
                    "field_outcomes": [{"field": field, "outcome": "rejected"} for field in spec["field_checks"]],
                    "notes": spec["notes"],
                    "success": False,
                }
            )

    parent_payload = {
        "title": f"🧪 API test • parent • {now.strftime('%Y-%m-%d %H:%M')}",
        "projectId": target_project.id,
        "content": "🪜 Parent for parentId test.",
    }
    parent_result: dict[str, Any] = {
        "label": "🪜 parentId",
        "payload": parent_payload,
        "notes": "Tests whether a child task can be created directly with parentId.",
    }
    try:
        parent_response = context.client.create_task(parent_payload)
        parent_result["parent_response"] = parent_response
        child_payload = {
            "title": f"🧪 API test • child • {now.strftime('%Y-%m-%d %H:%M')}",
            "projectId": target_project.id,
            "parentId": parent_response["id"],
        }
        parent_result["child_payload"] = child_payload
        try:
            child_response = context.client.create_task(child_payload)
            parent_result["child_response"] = child_response
            parent_result["field_outcomes"] = _compare_field_outcomes(child_payload, child_response, ["parentId"])
            parent_result["success"] = True
        except TickTickApiError as exc:
            parent_result["child_error"] = str(exc)
            parent_result["field_outcomes"] = [{"field": "parentId", "outcome": "rejected"}]
            parent_result["success"] = False
    except TickTickApiError as exc:
        parent_result["parent_error"] = str(exc)
        parent_result["field_outcomes"] = [{"field": "parentId", "outcome": "blocked"}]
        parent_result["success"] = False
    results.append(parent_result)

    report = {
        "format": "ticktick_live_field_scan",
        "target_project": _project_summary(target_project),
        "ticktick_config_path": str(context.ticktick_config_path) if context.ticktick_config_path else None,
        "allowed_create_project_names": context.allowed_create_project_names,
        "experiment_count": len(results),
        "results": results,
    }

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"{stamp}_ticktick_live_field_scan.json"
    markdown_path = output_dir / f"{stamp}_ticktick_live_field_scan.md"

    save_json(report, json_path)
    ensure_dir(markdown_path.parent)
    markdown_path.write_text(render_live_field_scan_markdown(report), encoding="utf-8")
    return json_path, markdown_path


def render_live_field_scan_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# 🧪 TickTick live field scan",
        "",
        f"- Target project: `{report['target_project']['name']}` (`{report['target_project']['id']}`)",
        f"- TickTick-config: `{report['ticktick_config_path'] or ''}`",
        f"- Allowed create lists: `{', '.join(report['allowed_create_project_names'])}`",
        f"- Field tests: `{report['experiment_count']}`",
        "",
        "## ✅ Results",
        "",
    ]

    for result in report["results"]:
        status_icon = "🟢" if result.get("success") else "🔴"
        lines.append(f"### {status_icon} {result['label']}")
        lines.append("")
        lines.append(f"- Notes: {result.get('notes', '')}")
        field_outcomes = result.get("field_outcomes", [])
        if field_outcomes:
            compact = ", ".join(f"`{item['field']}` → {item['outcome']}" for item in field_outcomes)
            lines.append(f"- Field outcomes: {compact}")
        if "error" in result:
            lines.append(f"- Error: `{result['error']}`")
        if "parent_error" in result:
            lines.append(f"- Parent error: `{result['parent_error']}`")
        if "child_error" in result:
            lines.append(f"- Child error: `{result['child_error']}`")
        if result.get("response"):
            response_id = result["response"].get("id") or ""
            lines.append(f"- Created id: `{response_id}`")
        if result.get("child_response"):
            child_id = result["child_response"].get("id") or ""
            lines.append(f"- Child id: `{child_id}`")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(result.get("payload", {}), ensure_ascii=False, indent=2))
        lines.append("```")
        if result.get("child_payload"):
            lines.append("")
            lines.append("```json")
            lines.append(json.dumps(result["child_payload"], ensure_ascii=False, indent=2))
            lines.append("```")
        lines.append("")

    lines.extend(
        [
            "## 🧭 Reading",
            "",
            "- `accepted` means the field came back with the same effective value.",
            "- `coerced` means TickTick kept the field but changed the value.",
            "- `ignored` means create succeeded but the field was not preserved.",
            "- `rejected` means TickTick rejected the payload.",
            "- `blocked` means a required parent step failed before the field test itself.",
            "",
        ]
    )
    return "\n".join(lines)
