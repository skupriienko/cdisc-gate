"""Mutation tests verifying broken OIDs, duplicate OIDs, and version tampering are caught."""

from __future__ import annotations

from cdisc_definexml_trc_gate.engine import validate_define_xml


def test_mutation_broken_itemref_oid_detected(sample_define_xml: str) -> None:
    mutated = sample_define_xml.replace('ItemOID="IT.DM.SEX"', 'ItemOID="IT.DM.MISSING"')
    report = validate_define_xml(mutated)
    assert report.valid is False
    assert any(f.code == "CDISC_BROKEN_ITEMREF_OID" for f in report.findings)


def test_mutation_broken_codelistref_oid_detected(sample_define_xml: str) -> None:
    mutated = sample_define_xml.replace('CodeListOID="CL.SEX"', 'CodeListOID="CL.MISSING"')
    report = validate_define_xml(mutated)
    assert report.valid is False
    assert any(f.code == "CDISC_BROKEN_CODELISTREF_OID" for f in report.findings)


def test_mutation_broken_methodref_oid_detected(sample_define_xml: str) -> None:
    mutated = sample_define_xml.replace('MethodOID="MT.DM.SEX"', 'MethodOID="MT.MISSING"')
    report = validate_define_xml(mutated)
    assert report.valid is False
    assert any(f.code == "CDISC_BROKEN_METHODREF_OID" for f in report.findings)


def test_mutation_duplicate_itemdef_oid_detected(sample_define_xml: str) -> None:
    mutated = sample_define_xml.replace('<ItemDef OID="IT.DM.USUBJID"', '<ItemDef OID="IT.TS.TSPARMCD"', 1)
    report = validate_define_xml(mutated)
    assert report.valid is False
    assert any(f.code == "CDISC_DUPLICATE_OID" for f in report.findings)


def test_mutation_define_version_20_rejected(sample_define_xml: str) -> None:
    mutated = sample_define_xml.replace('def:DefineVersion="2.1.0"', 'def:DefineVersion="2.0.0"')
    report = validate_define_xml(mutated)
    assert report.valid is False
    assert any(f.code == "CDISC_INVALID_DEFINE_VERSION" for f in report.findings)
