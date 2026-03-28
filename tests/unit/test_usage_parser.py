"""Hermes stdout telemetry parsing — edge cases and failures."""

from __future__ import annotations

import json

import pytest

from org_adaptor.services.usage_parser import (
    TELEMETRY_PREFIX,
    UsageParseError,
    parse_hermes_stdout,
)


def _line(**kwargs: object) -> str:
    base = {
        "session_id": "s",
        "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
        "cost_usd": None,
    }
    base.update(kwargs)
    return TELEMETRY_PREFIX + json.dumps(base)


def test_parse_multiline_summary() -> None:
    p = parse_hermes_stdout(f"line1\nline2\n{_line(session_id='sx')}")
    assert p.summary_text == "line1\nline2"
    assert p.session_id == "sx"


def test_parse_telemetry_only_line() -> None:
    p = parse_hermes_stdout(_line(session_id="only"))
    assert p.summary_text == ""
    assert p.session_id == "only"


def test_parse_cost_usd_number() -> None:
    raw = TELEMETRY_PREFIX + json.dumps(
        {
            "session_id": "x",
            "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2},
            "cost_usd": 0.01,
        }
    )
    p = parse_hermes_stdout(f"hi\n{raw}")
    assert p.cost_usd == pytest.approx(0.01)


def test_missing_telemetry_rejected() -> None:
    with pytest.raises(UsageParseError, match="last line"):
        parse_hermes_stdout("no telemetry here")


def test_empty_stdout_rejected() -> None:
    with pytest.raises(UsageParseError, match="empty"):
        parse_hermes_stdout("")


def test_telemetry_not_last_line_rejected() -> None:
    raw = _line()
    with pytest.raises(UsageParseError, match="last line"):
        parse_hermes_stdout(f"{raw}\ntrailing")


def test_invalid_json_rejected() -> None:
    with pytest.raises(UsageParseError, match="invalid telemetry JSON"):
        parse_hermes_stdout(f"x\n{TELEMETRY_PREFIX}{{{{broken")


def test_session_id_must_be_string() -> None:
    raw = TELEMETRY_PREFIX + json.dumps(
        {
            "session_id": 99,
            "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
        }
    )
    with pytest.raises(UsageParseError, match="session_id"):
        parse_hermes_stdout(raw)


def test_usage_token_keys_required() -> None:
    raw = TELEMETRY_PREFIX + json.dumps(
        {"session_id": "a", "usage": {"input_tokens": 1}}
    )
    with pytest.raises(UsageParseError, match="output_tokens"):
        parse_hermes_stdout(raw)
