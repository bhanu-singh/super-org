"""Child process env merge order."""

from __future__ import annotations

import pytest

from org_adaptor.services.hermes_runner import merge_process_env


def test_paperclip_env_overwrites_workspace(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZZZ_BASE", "from-os")
    merged = merge_process_env(
        workspace_env={"ZZZ_BASE": "workspace", "ONLY_WS": "1"},
        paperclip_env={"ZZZ_BASE": "paperclip", "ONLY_PC": "2"},
    )
    assert merged["ZZZ_BASE"] == "paperclip"
    assert merged["ONLY_WS"] == "1"
    assert merged["ONLY_PC"] == "2"
