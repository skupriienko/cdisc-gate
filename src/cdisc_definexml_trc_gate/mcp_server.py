"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for cdisc-definexml-trc-gate."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from cdisc_definexml_trc_gate import __version__
from cdisc_definexml_trc_gate.engine import (
    _parse_xml_safe,
    parse_and_check_ct,
    parse_and_check_fda_trc,
    parse_and_check_oid_crossrefs,
    summarize_define_xml,
    validate_define_xml,
)
from cdisc_definexml_trc_gate.license_guard import check_license

PROTOCOL_VERSION = "2026-07-28"
MAX_MESSAGE_BYTES = 4 * 1024 * 1024  # 4 MiB guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "cdisc_validate_define_xml",
        "description": (
            "Validate a CDISC Define-XML 2.1 (ODM 1.3.2) document for XXE safety, "
            "OID cross-reference integrity, Controlled Terminology, and FDA TRC compliance."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "xml": {"type": "string", "description": "UTF-8 Define-XML 2.1 content."},
                "strict": {"type": "boolean", "default": False},
            },
            "required": ["xml"],
        },
    },
    {
        "name": "cdisc_check_oid_crossrefs",
        "description": (
            "Audit OID uniqueness and cross-references across ItemGroupDef, ItemRef, "
            "ItemDef, CodeListRef, CodeList, MethodDef, ValueListDef, and WhereClauseDef."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "xml": {"type": "string", "description": "UTF-8 Define-XML 2.1 content."},
            },
            "required": ["xml"],
        },
    },
    {
        "name": "cdisc_check_fda_trc",
        "description": (
            "Enforce FDA Study Data Technical Rejection Criteria (TRC): Study/MDV OIDs, "
            "TS and DM/ADSL domain presence, and safe .xpt/.json leaf hrefs."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "xml": {"type": "string", "description": "UTF-8 Define-XML 2.1 content."},
            },
            "required": ["xml"],
        },
    },
    {
        "name": "cdisc_check_controlled_terminology",
        "description": "Validate ODM DataType values and NCI Thesaurus C-code aliases (Context='nci:ExtCodeID').",
        "inputSchema": {
            "type": "object",
            "properties": {
                "xml": {"type": "string", "description": "UTF-8 Define-XML 2.1 content."},
                "strict": {"type": "boolean", "default": False},
            },
            "required": ["xml"],
        },
    },
    {
        "name": "cdisc_summarize_study",
        "description": "Extract Study OID, DefineVersion, Standards, Domains, Purposes, and OID counts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "xml": {"type": "string", "description": "UTF-8 Define-XML 2.1 content."},
            },
            "required": ["xml"],
        },
    },
]


def _jsonrpc_result(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_text_result(payload: dict[str, Any], *, is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(payload)}],
        "isError": is_error,
    }


def _dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    xml_text = str(args.get("xml", ""))
    strict = bool(args.get("strict", False))

    if name == "cdisc_validate_define_xml":
        report = validate_define_xml(xml_text, strict=strict)
        return _tool_text_result(report.to_dict(), is_error=not report.valid)

    if name == "cdisc_check_oid_crossrefs":
        report = parse_and_check_oid_crossrefs(xml_text)
        return _tool_text_result(report.to_dict(), is_error=not report.valid)

    if name == "cdisc_check_fda_trc":
        report = parse_and_check_fda_trc(xml_text)
        return _tool_text_result(report.to_dict(), is_error=not report.valid)

    if name == "cdisc_check_controlled_terminology":
        report = parse_and_check_ct(xml_text, strict=strict)
        return _tool_text_result(report.to_dict(), is_error=not report.valid)

    if name == "cdisc_summarize_study":
        root, findings = _parse_xml_safe(xml_text.encode("utf-8"))
        if root is None:
            return _tool_text_result({"findings": [f.to_dict() for f in findings]}, is_error=True)
        return _tool_text_result(summarize_define_xml(root).to_dict(), is_error=False)

    raise KeyError(f"Unknown tool: {name}")


def handle_request(msg: dict[str, Any]) -> dict[str, Any] | None:
    """Handle a single JSON-RPC 2.0 MCP request."""
    method = msg.get("method")
    req_id = msg.get("id")

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "cdisc-definexml-trc-gate", "version": __version__},
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        lic = check_license()
        if not lic.authorized:
            return _jsonrpc_error(req_id, -32002, f"License required: {lic.reason}")

        params = msg.get("params")
        if not isinstance(params, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid params: expected object.")
        tool_name = params.get("name")
        if not isinstance(tool_name, str):
            return _jsonrpc_error(req_id, -32602, "Invalid params: missing tool name.")
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid params: arguments must be an object.")
        try:
            result = _dispatch_tool(tool_name, arguments)
        except KeyError as exc:
            return _jsonrpc_error(req_id, -32601, str(exc))
        except (ValueError, TypeError) as exc:
            return _jsonrpc_error(req_id, -32602, str(exc))
        return _jsonrpc_result(req_id, result)

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
    """Run the MCP stdio JSON-RPC 2.0 loop with a 4 MiB line guard."""
    for raw_line in stdin:
        if len(raw_line.encode("utf-8", errors="replace")) > MAX_MESSAGE_BYTES:
            err = _jsonrpc_error(None, -32600, f"Message exceeds {MAX_MESSAGE_BYTES} bytes limit.")
            stdout.write(json.dumps(err) + "\n")
            stdout.flush()
            continue

        stripped = raw_line.strip()
        if not stripped:
            continue

        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError as exc:
            err = _jsonrpc_error(None, -32700, f"Parse error: {exc}")
            stdout.write(json.dumps(err) + "\n")
            stdout.flush()
            continue

        if not isinstance(payload, dict):
            err = _jsonrpc_error(None, -32600, "Invalid Request: expected JSON object.")
            stdout.write(json.dumps(err) + "\n")
            stdout.flush()
            continue

        response = handle_request(payload)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()

    return 0


def main() -> int:
    """Entry point for cdisc-definexml-trc-gate-mcp."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
