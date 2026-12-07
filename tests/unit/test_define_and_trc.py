"""Unit tests for CDISC Define-XML 2.1, OID cross-refs, CT, FDA TRC, and license guard."""

from __future__ import annotations

import pytest

from cdisc_definexml_trc_gate.engine import validate_define_xml
from cdisc_definexml_trc_gate.license_guard import check_license


def test_valid_define_xml_passes(sample_define_xml: str) -> None:
    report = validate_define_xml(sample_define_xml, strict=True)
    assert report.valid is True
    assert report.error_count == 0
    assert report.summary is not None
    assert report.summary.define_version == "2.1.0"
    assert report.summary.domains == ["DM", "TS"]


def test_xxe_doctype_blocked(sample_define_xml: str) -> None:
    xxe = '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>' + sample_define_xml[38:]
    report = validate_define_xml(xxe)
    assert report.valid is False
    assert any(f.code == "CDISC_XXE_FORBIDDEN" for f in report.findings)


def test_fda_trc_missing_ts_domain_fails(sample_define_xml: str) -> None:
    no_ts = sample_define_xml.replace('Domain="TS"', 'Domain="XX"').replace('Name="TS"', 'Name="XX"')
    report = validate_define_xml(no_ts)
    assert report.valid is False
    assert any(f.code == "FDA_TRC_TS_DOMAIN_REQUIRED" for f in report.findings)


def test_fda_trc_unsafe_leaf_path_fails(sample_define_xml: str) -> None:
    bad_leaf = sample_define_xml.replace('xlink:href="dm.xpt"', 'xlink:href="../secret/dm.xpt"')
    report = validate_define_xml(bad_leaf)
    assert report.valid is False
    assert any(f.code == "FDA_TRC_LEAF_UNSAFE_PATH" for f in report.findings)


def test_invalid_nci_ccode_in_strict_mode(sample_define_xml: str) -> None:
    bad_ct = sample_define_xml.replace('Name="C20197"', 'Name="BADCODE"')
    report = validate_define_xml(bad_ct, strict=True)
    assert report.valid is False
    assert any(f.code == "CDISC_INVALID_NCI_CCODE" for f in report.findings)


def test_license_guard_enforcement(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CDISC_GATE_ENFORCE_LICENSE", "0")
    assert check_license().authorized is True

    monkeypatch.setenv("CDISC_GATE_ENFORCE_LICENSE", "1")
    monkeypatch.delenv("CDISC_GATE_LICENSE_KEY", raising=False)
    assert check_license().authorized is False

    monkeypatch.setenv("CDISC_GATE_LICENSE_KEY", "cdisc_gate_live_0123456789abcdef")
    assert check_license().authorized is True
