"""Quickstart example for cdisc-gate."""

from cdisc_gate import parse_and_check_oid_crossrefs, validate_define_xml

SAMPLE_DEFINE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<ODM xmlns="http://www.cdisc.org/ns/odm/v1.3"
     xmlns:def="http://www.cdisc.org/ns/def/v2.1"
     ODMVersion="1.3.2" FileType="Snapshot" FileOID="OID.SAMPLE" CreationDateTime="2026-12-08T00:00:00Z">
  <Study OID="STUDY.001">
    <GlobalVariables>
      <StudyName>SAMPLE-01</StudyName>
      <StudyDescription>Sample Define-XML 2.1 Study</StudyDescription>
      <ProtocolName>PROTO-01</ProtocolName>
    </GlobalVariables>
    <MetaDataVersion OID="MDV.01" Name="MDV" def:DefineVersion="2.1.0">
      <ItemGroupDef OID="IG.DM" Name="DM" Repeating="No" Purpose="Tabulation">
        <ItemRef ItemOID="IT.DM.USUBJID" Mandatory="Yes" OrderNumber="1"/>
      </ItemGroupDef>
      <ItemDef OID="IT.DM.USUBJID" Name="USUBJID" DataType="text" Length="32"/>
    </MetaDataVersion>
  </Study>
</ODM>
"""


def main() -> None:
    oid_report = parse_and_check_oid_crossrefs(SAMPLE_DEFINE_XML)
    report = validate_define_xml(SAMPLE_DEFINE_XML)
    print(f"OID Valid: {oid_report.valid} | Full Valid: {report.valid} | Findings: {len(report.findings)}")


if __name__ == "__main__":
    main()
