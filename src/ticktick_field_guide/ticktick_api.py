#!/usr/bin/env python3
# filename_hint: src/ticktick_field_guide/ticktick_api.py

from __future__ import annotations

import json
import ssl
from dataclasses import dataclass
from typing import Any
from urllib import error, request


class TickTickApiError(RuntimeError):
    """🌩️ Domain error for the TickTick Open API."""


@dataclass(frozen=True)
class TickTickProject:
    id: str
    name: str
    group_id: str | None
    view_mode: str | None
    kind: str | None
    raw: dict[str, Any]


def _as_project(item: dict[str, Any]) -> TickTickProject:
    project_id = str(item.get("id") or item.get("projectId") or "")
    name = str(item.get("name") or item.get("title") or "")
    if not project_id or not name:
        raise TickTickApiError(f"Unexpected project payload from TickTick: {item}")
    return TickTickProject(
        id=project_id,
        name=name,
        group_id=item.get("groupId"),
        view_mode=item.get("viewMode"),
        kind=item.get("kind"),
        raw=item,
    )


class TickTickClient:
    """🛰️ Minimal TickTick Open API client for probes and field tests."""

    def __init__(self, api_token: str, base_url: str = "https://api.ticktick.com/open/v1", *, verify_ssl: bool = True) -> None:
        if not api_token:
            raise TickTickApiError("TICKTICK_API_TOKEN is missing")
        self.api_token = api_token
        self.base_url = base_url.rstrip("/")
        self.verify_ssl = verify_ssl

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "ticktick-field-guide/0.1.0",
        }

    def _request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> Any:
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = request.Request(
            url=f"{self.base_url}{path}",
            data=body,
            headers=self._headers(),
            method=method,
        )
        try:
            context = ssl._create_unverified_context() if not self.verify_ssl else None
            with request.urlopen(req, timeout=30, context=context) as response:
                raw = response.read().decode("utf-8")
                return json.loads(raw) if raw else None
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise TickTickApiError(f"TickTick API HTTP {exc.code} on {path}: {detail or exc.reason}") from exc
        except error.URLError as exc:
            raise TickTickApiError(f"Could not reach TickTick API on {path}: {exc.reason}") from exc

    def get_projects(self) -> list[TickTickProject]:
        payload = self._request("GET", "/project")
        if not isinstance(payload, list):
            raise TickTickApiError(f"Unexpected project response from TickTick: {payload!r}")
        return [_as_project(item) for item in payload if isinstance(item, dict)]

    def create_task(self, payload: dict[str, Any]) -> dict[str, Any]:
        response = self._request("POST", "/task", payload=payload)
        if not isinstance(response, dict):
            raise TickTickApiError(f"Unexpected task response from TickTick: {response!r}")
        return response
