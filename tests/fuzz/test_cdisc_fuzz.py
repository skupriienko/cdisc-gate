"""Fuzz tests for malformed XML, unexpected roots, and MCP 4 MiB frame guard."""

from __future__ import annotations

import io
import json

from cdisc_definexml_trc_gate.engine import validate_define_xml
from cdisc_definexml_trc_gate.mcp_server import MAX_MESSAGE_BYTES, serve_stdio


def test_fuzz_malformed_xml_never_crashes() -> None:
    for payload in ("", "   ", "<ODM>", "<ODM><Study></ODM>", "\x00\xff\xfe", "<NotODM/>"):
        report = validate_define_xml(payload)
        assert report.valid is False
        assert report.error_count >= 1


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = "x" * (MAX_MESSAGE_BYTES + 128)
    stdin = io.StringIO(oversized + "\n{bad-json}\n[]\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0
    lines = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(lines) == 3
    assert lines[0]["error"]["code"] == -32600
    assert lines[1]["error"]["code"] == -32700
    assert lines[2]["error"]["code"] == -32600
