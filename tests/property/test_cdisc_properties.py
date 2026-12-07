"""Property-based tests for CDISC Define-XML 2.1 OIDs, DataTypes, and leaf extensions."""

from __future__ import annotations

from cdisc_definexml_trc_gate.engine import VALID_ODM_DATATYPES, validate_define_xml


def test_property_all_valid_odm_datatypes_accepted(sample_define_xml: str) -> None:
    for dtype in sorted(VALID_ODM_DATATYPES):
        xml = sample_define_xml.replace('DataType="text" Length="8"', f'DataType="{dtype}" Length="8"')
        report = validate_define_xml(xml, strict=True)
        assert report.valid is True, f"DataType {dtype} unexpectedly failed: {report.findings}"


def test_property_valid_xpt_and_json_leaf_extensions_accepted(sample_define_xml: str) -> None:
    for ext in (".xpt", ".json"):
        xml = sample_define_xml.replace('xlink:href="dm.xpt"', f'xlink:href="datasets/dm{ext}"')
        report = validate_define_xml(xml)
        assert report.valid is True


def test_property_adam_requires_adsl_and_passes_when_present(sample_define_xml: str) -> None:
    adam_xml = (
        sample_define_xml.replace('Purpose="Tabulation"', 'Purpose="Analysis"')
        .replace('Domain="TS"', 'Domain="ADAE"')
        .replace('Name="TS"', 'Name="ADAE"')
        .replace('Domain="DM"', 'Domain="ADSL"')
        .replace('Name="DM"', 'Name="ADSL"')
    )
    report = validate_define_xml(adam_xml)
    assert report.valid is True
