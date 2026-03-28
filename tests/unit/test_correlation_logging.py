"""Correlation context helpers (Phase 2 observability)."""

from __future__ import annotations

import importlib

import pytest

MODULES = [
    "org_adaptor.observability.logging",
    "memory_broker.observability.logging",
    "policy_engine.observability.logging",
    "eval_engine.observability.logging",
]


@pytest.mark.parametrize("mod_name", MODULES)
def test_correlation_extra_requires_all_fields(mod_name: str) -> None:
    mod = importlib.import_module(mod_name)
    extra = mod.correlation_extra
    with pytest.raises(ValueError, match="run_id"):
        extra(run_id="", company_id="c", agent_id="a", job_id="j")


@pytest.mark.parametrize("mod_name", MODULES)
def test_correlation_extra_ok(mod_name: str) -> None:
    mod = importlib.import_module(mod_name)
    d = mod.correlation_extra(
        run_id="r1",
        company_id="c1",
        agent_id="a1",
        job_id="j1",
        trace="x",
    )
    assert d["run_id"] == "r1"
    assert d["trace"] == "x"
