"""Integration tests for CLI commands and MCP 2026-07-28 stdio JSON-RPC 2.0 server."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from cdisc_definexml_trc_gate import cli
from cdisc_definexml_trc_gate.mcp_server import PROTOCOL_VERSION, serve_stdio


def test_cli_all_subcommands(
    tmp_path: Path,
    sample_define_xml: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    xml_file = tmp_path / "define.xml"
    xml_file.write_text(sample_define_xml, encoding="utf-8")

    assert cli.main(["healthcheck", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "ok"

    for cmd in ("validate", "oid-check", "trc-check", "ct-check"):
        assert cli.main([cmd, str(xml_file), "--json"]) == 0
        out = json.loads(capsys.readouterr().out)
        assert out["valid"] is True

    assert cli.main(["summarize", str(xml_file), "--json"]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["study_oid"] == "STUDY.001"
    assert summary["domains"] == ["DM", "TS"]


def test_mcp_stdio_full_session(sample_define_xml: str) -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": PROTOCOL_VERSION}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "cdisc_validate_define_xml", "arguments": {"xml": sample_define_xml, "strict": True}},
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "cdisc_summarize_study", "arguments": {"xml": sample_define_xml}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0

    responses = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(responses) == 5
    assert responses[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert responses[1]["result"] == {}
    assert len(responses[2]["result"]["tools"]) >= 4

    val_payload = json.loads(responses[3]["result"]["content"][0]["text"])
    assert val_payload["valid"] is True

    sum_payload = json.loads(responses[4]["result"]["content"][0]["text"])
    assert sum_payload["study_oid"] == "STUDY.001"
