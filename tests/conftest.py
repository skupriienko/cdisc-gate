"""Shared fixtures for cdisc-definexml-trc-gate test suite."""

from __future__ import annotations

import pytest

VALID_DEFINE_XML_21 = """<?xml version="1.0" encoding="UTF-8"?>
<ODM xmlns="http://www.cdisc.org/ns/odm/v1.3"
     xmlns:def="http://www.cdisc.org/ns/def/v2.1"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     FileType="Snapshot"
     FileOID="CDISC.SDTM.TEST.001"
     CreationDateTime="2026-04-15T12:00:00Z"
     ODMVersion="1.3.2">
  <Study OID="STUDY.001">
    <GlobalVariables>
      <StudyName>ONCO-2026-01</StudyName>
      <StudyDescription>Phase 2 Oncology Trial</StudyDescription>
      <ProtocolName>ONCO-2026-01</ProtocolName>
    </GlobalVariables>
    <MetaDataVersion OID="MDV.SDTM.001" Name="Study ONCO-2026-01 SDTM" def:DefineVersion="2.1.0">
      <def:Standards>
        <def:Standard OID="STD.SDTMIG.3.4" Name="SDTMIG" Type="IG" PublishingSet="CDISC" Version="3.4"/>
      </def:Standards>
      <ItemGroupDef OID="IG.TS" Name="TS" Domain="TS" Repeating="Yes" Purpose="Tabulation">
        <ItemRef ItemOID="IT.TS.TSPARMCD" OrderNumber="1" Mandatory="Yes"/>
        <def:leaf ID="LF.TS" xlink:href="ts.xpt">
          <def:title>ts.xpt</def:title>
        </def:leaf>
      </ItemGroupDef>
      <ItemGroupDef OID="IG.DM" Name="DM" Domain="DM" Repeating="No" Purpose="Tabulation">
        <ItemRef ItemOID="IT.DM.USUBJID" OrderNumber="1" Mandatory="Yes"/>
        <ItemRef ItemOID="IT.DM.SEX" OrderNumber="2" Mandatory="Yes" MethodOID="MT.DM.SEX"/>
        <def:leaf ID="LF.DM" xlink:href="dm.xpt">
          <def:title>dm.xpt</def:title>
        </def:leaf>
      </ItemGroupDef>
      <ItemDef OID="IT.TS.TSPARMCD" Name="TSPARMCD" DataType="text" Length="8"/>
      <ItemDef OID="IT.DM.USUBJID" Name="USUBJID" DataType="text" Length="40"/>
      <ItemDef OID="IT.DM.SEX" Name="SEX" DataType="text" Length="2">
        <CodeListRef CodeListOID="CL.SEX"/>
      </ItemDef>
      <CodeList OID="CL.SEX" Name="Sex" DataType="text">
        <CodeListItem CodedValue="M">
          <Decode><TranslatedText xml:lang="en">Male</TranslatedText></Decode>
          <Alias Context="nci:ExtCodeID" Name="C20197"/>
        </CodeListItem>
        <CodeListItem CodedValue="F">
          <Decode><TranslatedText xml:lang="en">Female</TranslatedText></Decode>
          <Alias Context="nci:ExtCodeID" Name="C16576"/>
        </CodeListItem>
      </CodeList>
      <MethodDef OID="MT.DM.SEX" Name="Derive Sex" Type="Computation">
        <Description><TranslatedText xml:lang="en">Mapped from CRF</TranslatedText></Description>
      </MethodDef>
    </MetaDataVersion>
  </Study>
</ODM>
"""


@pytest.fixture
def sample_define_xml() -> str:
    """Return a valid CDISC Define-XML 2.1 SDTM document."""
    return VALID_DEFINE_XML_21
