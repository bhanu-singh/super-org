"""Parse Hermes stdout for session + usage telemetry (contract line suffix)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

TELEMETRY_PREFIX = "SUPER_ORG_TELEMETRY_JSON:"


class UsageParseError(ValueError):
    """Raised when required telemetry line is missing or invalid."""


@dataclass(frozen=True, slots=True)
class ParsedTelemetry:
    summary_text: str
    session_id: str
    usage: dict[str, int]
    cost_usd: float | None


def _usage_dict(raw: dict[str, Any]) -> dict[str, int]:
    u = raw["usage"]
    if not isinstance(u, dict):
        raise UsageParseError("telemetry.usage must be an object")
    out: dict[str, int] = {}
    for k in ("input_tokens", "output_tokens", "total_tokens"):
        if k not in u:
            raise UsageParseError(f"telemetry.usage missing {k}")
        out[k] = int(u[k])
    return out


def parse_hermes_stdout(stdout: str) -> ParsedTelemetry:
    """Last non-empty line must be `SUPER_ORG_TELEMETRY_JSON:{...}`; earlier lines are summary."""
    text = stdout.rstrip("\n")
    if not text:
        raise UsageParseError("Hermes stdout is empty")
    lines = text.split("\n")
    last = lines[-1]
    if not last.startswith(TELEMETRY_PREFIX):
        raise UsageParseError("telemetry line must be the last line of Hermes stdout")
    summary = "\n".join(lines[:-1]).strip()
    payload = last[len(TELEMETRY_PREFIX) :].strip()
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as e:
        raise UsageParseError(f"invalid telemetry JSON: {e}") from e
    if not isinstance(data, dict):
        raise UsageParseError("telemetry payload must be a JSON object")
    session_id = data.get("session_id")
    if session_id is None or not isinstance(session_id, str):
        raise UsageParseError("telemetry.session_id must be a string")
    usage = _usage_dict(data)
    cost = data.get("cost_usd")
    cost_usd: float | None
    if cost is None:
        cost_usd = None
    elif isinstance(cost, (int, float)):
        cost_usd = float(cost)
    else:
        raise UsageParseError("telemetry.cost_usd must be a number or null")
    return ParsedTelemetry(
        summary_text=summary,
        session_id=session_id,
        usage=usage,
        cost_usd=cost_usd,
    )
