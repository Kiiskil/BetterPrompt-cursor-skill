import sys

import pytest


def test_cli_exits_2_without_mcp_config(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("BETTERPROMPT_MCP_ARGV_JSON", raising=False)
    monkeypatch.delenv("MCP_ARGV_JSON", raising=False)
    monkeypatch.setattr(sys, "argv", ["betterprompt-enrich", "hello"])

    from betterprompt.cli_enrich import main

    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2


def test_cli_exits_2_empty_stdin(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["betterprompt-enrich"])
    monkeypatch.setattr(sys, "stdin", type("T", (), {"read": lambda self: "  \n"})())

    from betterprompt.cli_enrich import main

    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
