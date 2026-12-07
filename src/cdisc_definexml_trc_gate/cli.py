"""Command-line interface for cdisc-definexml-trc-gate."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cdisc_definexml_trc_gate import __version__
from cdisc_definexml_trc_gate.engine import (
    _parse_xml_safe,
    parse_and_check_ct,
    parse_and_check_fda_trc,
    parse_and_check_oid_crossrefs,
    summarize_define_xml,
    validate_define_xml,
)
from cdisc_definexml_trc_gate.models import ValidationReport


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cdisc-definexml-trc-gate",
        description="FDA/PMDA CDISC Define-XML 2.1, OID Cross-Reference, CT, and FDA TRC Gate",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    for cmd_name, help_text in (
        ("validate", "Run full Define-XML 2.1, OID, CT, and FDA TRC gate"),
        ("oid-check", "Audit Define-XML 2.1 OID cross-reference integrity"),
        ("trc-check", "Enforce FDA Study Data Technical Rejection Criteria (TRC)"),
        ("ct-check", "Check ODM DataTypes and NCI Controlled Terminology C-codes"),
        ("summarize", "Extract study metadata, standards, domains, and OID counts"),
    ):
        p = sub.add_parser(cmd_name, help=help_text)
        p.add_argument("xml_path", type=Path, help="Path to define.xml file")
        if cmd_name in ("validate", "ct-check"):
            p.add_argument("--strict", action="store_true", help="Enable strict Define-XML 2.1 / CT mode")
        p.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_hc = sub.add_parser("healthcheck", help="Check CLI readiness")
    p_hc.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    return parser


def _emit_report(report: ValidationReport, *, as_json: bool, label: str) -> int:
    if as_json:
        print(json.dumps(report.to_dict()))
    else:
        state = "PASS" if report.valid else "FAIL"
        print(f"{label}: {state} (errors={report.error_count}, warnings={report.warning_count})")
        for finding in report.findings:
            print(f"  [{finding.severity.value.upper()}] {finding.code}: {finding.message}")
    return 0 if report.valid else 1


def main(argv: list[str] | None = None) -> int:
    """Entry point for cdisc-definexml-trc-gate CLI."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "healthcheck":
        payload = {"status": "ok", "version": __version__, "standard": "Define-XML 2.1"}
        if args.as_json:
            print(json.dumps(payload))
        else:
            print(f"cdisc-definexml-trc-gate {__version__} OK (Define-XML 2.1)")
        return 0

    xml_path: Path = args.xml_path
    if not xml_path.is_file():
        print(f"Error: file not found: {xml_path}", file=sys.stderr)
        return 2
    xml_bytes = xml_path.read_bytes()

    if args.command == "validate":
        return _emit_report(
            validate_define_xml(xml_bytes, strict=bool(args.strict)),
            as_json=bool(args.as_json),
            label="CDISC Define-XML 2.1 Gate",
        )

    if args.command == "oid-check":
        return _emit_report(
            parse_and_check_oid_crossrefs(xml_bytes),
            as_json=bool(args.as_json),
            label="CDISC OID Cross-Ref Check",
        )

    if args.command == "trc-check":
        return _emit_report(
            parse_and_check_fda_trc(xml_bytes),
            as_json=bool(args.as_json),
            label="FDA TRC Check",
        )

    if args.command == "ct-check":
        return _emit_report(
            parse_and_check_ct(xml_bytes, strict=bool(args.strict)),
            as_json=bool(args.as_json),
            label="CDISC CT Check",
        )

    if args.command == "summarize":
        root, findings = _parse_xml_safe(xml_bytes)
        if root is None:
            return _emit_report(
                ValidationReport(valid=False, summary=None, findings=findings),
                as_json=bool(args.as_json),
                label="CDISC Study Summary",
            )
        summary = summarize_define_xml(root)
        if args.as_json:
            print(json.dumps(summary.to_dict()))
        else:
            print(f"Study: {summary.study_oid} ({summary.study_name})")
            print(f"Define-XML: {summary.define_version} | Domains: {', '.join(summary.domains)}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
