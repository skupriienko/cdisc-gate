"""Core CDISC Define-XML 2.1, OID cross-reference, Controlled Terminology, and FDA TRC Gate."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET

from cdisc_definexml_trc_gate.models import Severity, StudySummary, ValidationFinding, ValidationReport

ODM_NAMESPACE = "http://www.cdisc.org/ns/odm/v1.3"
DEF_V21_NAMESPACE = "http://www.cdisc.org/ns/def/v2.1"
MAX_XML_BYTES = 16 * 1024 * 1024  # 16 MiB

VALID_ODM_DATATYPES = frozenset(
    {
        "text",
        "integer",
        "float",
        "date",
        "datetime",
        "time",
        "partialDate",
        "partialTime",
        "partialDatetime",
        "durationDatetime",
        "boolean",
        "hexBinary",
        "base64Binary",
        "hexFloat",
        "base64Float",
        "URI",
    }
)

VALID_DATASET_EXTENSIONS = (".xpt", ".json")
_XXE_RE = re.compile(r"<!\s*(DOCTYPE|ENTITY)\b", re.IGNORECASE)
_C_CODE_RE = re.compile(r"^C\d+$")
_LEAF_PATH_TRAVERSAL_RE = re.compile(r"(^|[\\/])\.\.([\\/]|$)")


def _local_name(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def _attr_local(el: ET.Element, name: str) -> str | None:
    if name in el.attrib:
        val = el.attrib[name].strip()
        return val if val else None
    for k, v in el.attrib.items():
        if _local_name(k) == name:
            val = v.strip()
            return val if val else None
    return None


def _find_child(parent: ET.Element, name: str) -> ET.Element | None:
    for child in parent:
        if _local_name(child.tag) == name:
            return child
    return None


def _find_all_local(root: ET.Element, name: str) -> list[ET.Element]:
    return [el for el in root.iter() if _local_name(el.tag) == name]


def _child_text(parent: ET.Element, name: str) -> str | None:
    child = _find_child(parent, name)
    if child is None or child.text is None:
        return None
    val = child.text.strip()
    return val if val else None


def _to_xml_bytes(xml_data: str | bytes) -> bytes:
    if isinstance(xml_data, bytes):
        return xml_data
    return xml_data.encode("utf-8")


def _parse_xml_safe(xml_bytes: bytes) -> tuple[ET.Element | None, list[ValidationFinding]]:
    findings: list[ValidationFinding] = []
    if len(xml_bytes) > MAX_XML_BYTES:
        findings.append(
            ValidationFinding(
                code="CDISC_XML_TOO_LARGE",
                severity=Severity.ERROR,
                message=f"XML payload exceeds {MAX_XML_BYTES} bytes limit.",
            )
        )
        return None, findings

    head = xml_bytes[:4096].decode("utf-8", errors="replace")
    if _XXE_RE.search(head) or _XXE_RE.search(xml_bytes.decode("utf-8", errors="replace")):
        findings.append(
            ValidationFinding(
                code="CDISC_XXE_FORBIDDEN",
                severity=Severity.ERROR,
                message="XML DOCTYPE/ENTITY declarations are forbidden (XXE protection).",
            )
        )
        return None, findings

    try:
        root = ET.fromstring(xml_bytes)  # noqa: S314
    except ET.ParseError as exc:
        findings.append(
            ValidationFinding(
                code="CDISC_XML_MALFORMED",
                severity=Severity.ERROR,
                message=f"Malformed XML: {exc}",
            )
        )
        return None, findings

    return root, findings


def check_oid_crossrefs(root: ET.Element) -> list[ValidationFinding]:
    """Audit Define-XML 2.1 OID uniqueness and cross-reference integrity."""
    findings: list[ValidationFinding] = []

    item_group_oids: set[str] = set()
    item_def_oids: set[str] = set()
    codelist_oids: set[str] = set()
    method_def_oids: set[str] = set()
    value_list_oids: set[str] = set()
    where_clause_oids: set[str] = set()

    def _collect_oids(tag_name: str, target: set[str]) -> None:
        for el in _find_all_local(root, tag_name):
            oid = _attr_local(el, "OID")
            if not oid:
                findings.append(
                    ValidationFinding(
                        code="CDISC_MISSING_OID",
                        severity=Severity.ERROR,
                        message=f"<{tag_name}> is missing mandatory OID attribute.",
                        xpath=f"//{tag_name}",
                    )
                )
                continue
            if oid in target:
                findings.append(
                    ValidationFinding(
                        code="CDISC_DUPLICATE_OID",
                        severity=Severity.ERROR,
                        message=f"Duplicate {tag_name} OID '{oid}'.",
                        oid=oid,
                        xpath=f"//{tag_name}[@OID='{oid}']",
                    )
                )
            target.add(oid)

    _collect_oids("ItemGroupDef", item_group_oids)
    _collect_oids("ItemDef", item_def_oids)
    _collect_oids("CodeList", codelist_oids)
    _collect_oids("MethodDef", method_def_oids)
    _collect_oids("ValueListDef", value_list_oids)
    _collect_oids("WhereClauseDef", where_clause_oids)

    for ref in _find_all_local(root, "ItemRef"):
        item_oid = _attr_local(ref, "ItemOID")
        if not item_oid or item_oid not in item_def_oids:
            findings.append(
                ValidationFinding(
                    code="CDISC_BROKEN_ITEMREF_OID",
                    severity=Severity.ERROR,
                    message=f"ItemRef/@ItemOID '{item_oid}' does not resolve to any ItemDef/@OID.",
                    oid=item_oid,
                    xpath="//ItemRef/@ItemOID",
                )
            )
        method_oid = _attr_local(ref, "MethodOID")
        if method_oid is not None and method_oid not in method_def_oids:
            findings.append(
                ValidationFinding(
                    code="CDISC_BROKEN_METHODREF_OID",
                    severity=Severity.ERROR,
                    message=f"ItemRef/@MethodOID '{method_oid}' does not resolve to any MethodDef/@OID.",
                    oid=method_oid,
                    xpath="//ItemRef/@MethodOID",
                )
            )

    for cl_ref in _find_all_local(root, "CodeListRef"):
        cl_oid = _attr_local(cl_ref, "CodeListOID")
        if not cl_oid or cl_oid not in codelist_oids:
            findings.append(
                ValidationFinding(
                    code="CDISC_BROKEN_CODELISTREF_OID",
                    severity=Severity.ERROR,
                    message=f"CodeListRef/@CodeListOID '{cl_oid}' does not resolve to any CodeList/@OID.",
                    oid=cl_oid,
                    xpath="//CodeListRef/@CodeListOID",
                )
            )

    for vl_ref in _find_all_local(root, "ValueListRef"):
        vl_oid = _attr_local(vl_ref, "ValueListOID")
        if not vl_oid or vl_oid not in value_list_oids:
            findings.append(
                ValidationFinding(
                    code="CDISC_BROKEN_VALUELISTREF_OID",
                    severity=Severity.ERROR,
                    message=f"ValueListRef/@ValueListOID '{vl_oid}' does not resolve to any ValueListDef/@OID.",
                    oid=vl_oid,
                    xpath="//ValueListRef/@ValueListOID",
                )
            )

    for wc_ref in _find_all_local(root, "WhereClauseRef"):
        wc_oid = _attr_local(wc_ref, "WhereClauseOID")
        if not wc_oid or wc_oid not in where_clause_oids:
            findings.append(
                ValidationFinding(
                    code="CDISC_BROKEN_WHERECLAUSEREF_OID",
                    severity=Severity.ERROR,
                    message=f"WhereClauseRef/@WhereClauseOID '{wc_oid}' does not resolve to any WhereClauseDef/@OID.",
                    oid=wc_oid,
                    xpath="//WhereClauseRef/@WhereClauseOID",
                )
            )

    for rc in _find_all_local(root, "RangeCheck"):
        rc_item_oid = _attr_local(rc, "ItemOID")
        if rc_item_oid is not None and rc_item_oid not in item_def_oids:
            findings.append(
                ValidationFinding(
                    code="CDISC_BROKEN_RANGECHECK_ITEMOID",
                    severity=Severity.ERROR,
                    message=f"RangeCheck/@ItemOID '{rc_item_oid}' does not resolve to any ItemDef/@OID.",
                    oid=rc_item_oid,
                    xpath="//RangeCheck/@ItemOID",
                )
            )

    return findings


def check_controlled_terminology(root: ET.Element, *, strict: bool = False) -> list[ValidationFinding]:
    """Validate ODM ItemDef DataTypes and NCI Controlled Terminology C-code aliases."""
    findings: list[ValidationFinding] = []

    for item_def in _find_all_local(root, "ItemDef"):
        oid = _attr_local(item_def, "OID")
        dtype = _attr_local(item_def, "DataType")
        if not dtype or dtype not in VALID_ODM_DATATYPES:
            findings.append(
                ValidationFinding(
                    code="CDISC_INVALID_DATATYPE",
                    severity=Severity.ERROR,
                    message=f"ItemDef '{oid}' has invalid or missing ODM DataType '{dtype}'.",
                    oid=oid,
                    xpath=f"//ItemDef[@OID='{oid}']/@DataType",
                )
            )

    for cl in _find_all_local(root, "CodeList"):
        cl_oid = _attr_local(cl, "OID")
        cl_dtype = _attr_local(cl, "DataType")
        if not cl_dtype or cl_dtype not in VALID_ODM_DATATYPES:
            findings.append(
                ValidationFinding(
                    code="CDISC_CODELIST_INVALID_DATATYPE",
                    severity=Severity.ERROR,
                    message=f"CodeList '{cl_oid}' has invalid or missing DataType '{cl_dtype}'.",
                    oid=cl_oid,
                    xpath=f"//CodeList[@OID='{cl_oid}']/@DataType",
                )
            )

    for alias in _find_all_local(root, "Alias"):
        ctx = _attr_local(alias, "Context")
        name = _attr_local(alias, "Name")
        if ctx == "nci:ExtCodeID" and (not name or not _C_CODE_RE.match(name)):
            findings.append(
                ValidationFinding(
                    code="CDISC_INVALID_NCI_CCODE",
                    severity=Severity.ERROR if strict else Severity.WARNING,
                    message=f"Alias Context='nci:ExtCodeID' has invalid NCI C-code '{name}' (expected C<digits>).",
                    xpath="//Alias[@Context='nci:ExtCodeID']",
                )
            )

    return findings


def check_fda_trc(root: ET.Element) -> list[ValidationFinding]:
    """Enforce FDA Study Data Technical Rejection Criteria (TRC) on Define-XML 2.1."""
    findings: list[ValidationFinding] = []

    study = _find_child(root, "Study")
    if study is None or not _attr_local(study, "OID"):
        findings.append(
            ValidationFinding(
                code="FDA_TRC_STUDY_OID_MISSING",
                severity=Severity.ERROR,
                message="FDA TRC: <Study OID='...'> is mandatory and must be non-empty.",
                xpath="/ODM/Study/@OID",
            )
        )
        return findings

    mdv = _find_child(study, "MetaDataVersion")
    if mdv is None or not _attr_local(mdv, "OID"):
        findings.append(
            ValidationFinding(
                code="FDA_TRC_MDV_OID_MISSING",
                severity=Severity.ERROR,
                message="FDA TRC: <MetaDataVersion OID='...'> is mandatory and must be non-empty.",
                xpath="/ODM/Study/MetaDataVersion/@OID",
            )
        )
        return findings

    groups = _find_all_local(mdv, "ItemGroupDef")
    purposes = {(_attr_local(g, "Purpose") or "").lower() for g in groups}
    domain_names = {(_attr_local(g, "Domain") or _attr_local(g, "Name") or "").upper() for g in groups}

    if "tabulation" in purposes:
        if "TS" not in domain_names:
            findings.append(
                ValidationFinding(
                    code="FDA_TRC_TS_DOMAIN_REQUIRED",
                    severity=Severity.ERROR,
                    message="FDA TRC (Rule 1734): SDTM Tabulation study must define Trial Summary (TS) domain.",
                    xpath="/ODM/Study/MetaDataVersion/ItemGroupDef",
                )
            )
        if "DM" not in domain_names:
            findings.append(
                ValidationFinding(
                    code="FDA_TRC_DM_DOMAIN_REQUIRED",
                    severity=Severity.ERROR,
                    message="FDA TRC: SDTM Tabulation study must define Demographics (DM) domain.",
                    xpath="/ODM/Study/MetaDataVersion/ItemGroupDef",
                )
            )

    if "analysis" in purposes and "ADSL" not in domain_names:
        findings.append(
            ValidationFinding(
                code="FDA_TRC_ADSL_REQUIRED",
                severity=Severity.ERROR,
                message="FDA TRC: ADaM Analysis study must define Subject-Level Analysis Dataset (ADSL).",
                xpath="/ODM/Study/MetaDataVersion/ItemGroupDef",
            )
        )

    for leaf in _find_all_local(mdv, "leaf"):
        href = _attr_local(leaf, "href")
        if not href:
            findings.append(
                ValidationFinding(
                    code="FDA_TRC_LEAF_HREF_MISSING",
                    severity=Severity.ERROR,
                    message="FDA TRC: def:leaf/@xlink:href must be non-empty.",
                    xpath="//def:leaf/@xlink:href",
                )
            )
            continue

        if href.startswith("/") or _LEAF_PATH_TRAVERSAL_RE.search(href):
            findings.append(
                ValidationFinding(
                    code="FDA_TRC_LEAF_UNSAFE_PATH",
                    severity=Severity.ERROR,
                    message=f"FDA TRC: def:leaf/@xlink:href '{href}' must be a relative path without '..'.",
                    xpath="//def:leaf/@xlink:href",
                )
            )

        lower_href = href.lower()
        if not lower_href.endswith(VALID_DATASET_EXTENSIONS):
            findings.append(
                ValidationFinding(
                    code="FDA_TRC_LEAF_INVALID_EXT",
                    severity=Severity.ERROR,
                    message=f"FDA TRC: dataset leaf '{href}' must end with .xpt or .json.",
                    xpath="//def:leaf/@xlink:href",
                )
            )
        elif href != lower_href and lower_href.endswith(".xpt"):
            findings.append(
                ValidationFinding(
                    code="FDA_TRC_LEAF_UPPERCASE_EXT",
                    severity=Severity.WARNING,
                    message=f"FDA eCTD prefers lowercase dataset filenames: '{href}'.",
                    xpath="//def:leaf/@xlink:href",
                )
            )

    return findings


def summarize_define_xml(root: ET.Element) -> StudySummary:
    """Extract StudySummary from a parsed Define-XML 2.1 ODM root element."""
    odm_version = _attr_local(root, "ODMVersion")
    study = _find_child(root, "Study")
    study_oid = _attr_local(study, "OID") if study is not None else None

    gv = _find_child(study, "GlobalVariables") if study is not None else None
    study_name = _child_text(gv, "StudyName") if gv is not None else None

    mdv = _find_child(study, "MetaDataVersion") if study is not None else None
    mdv_oid = _attr_local(mdv, "OID") if mdv is not None else None
    define_version = _attr_local(mdv, "DefineVersion") if mdv is not None else None

    standards: list[str] = []
    for std in _find_all_local(root, "Standard"):
        s_name = _attr_local(std, "Name") or "UNKNOWN"
        s_ver = _attr_local(std, "Version") or ""
        standards.append(f"{s_name} {s_ver}".strip())

    groups = _find_all_local(root, "ItemGroupDef")
    domains = sorted({(_attr_local(g, "Domain") or _attr_local(g, "Name") or "UNKNOWN") for g in groups})
    purposes = sorted({p for g in groups if (p := _attr_local(g, "Purpose")) is not None})

    return StudySummary(
        study_oid=study_oid,
        study_name=study_name,
        metadata_version_oid=mdv_oid,
        define_version=define_version,
        odm_version=odm_version,
        standards=standards,
        domains=domains,
        purposes=purposes,
        item_group_count=len(groups),
        item_def_count=len(_find_all_local(root, "ItemDef")),
        codelist_count=len(_find_all_local(root, "CodeList")),
        method_def_count=len(_find_all_local(root, "MethodDef")),
        where_clause_count=len(_find_all_local(root, "WhereClauseDef")),
    )


def validate_define_xml(xml_data: str | bytes, *, strict: bool = False) -> ValidationReport:
    """Validate a CDISC Define-XML 2.1 document against schema, OID, CT, and FDA TRC rules."""
    xml_bytes = _to_xml_bytes(xml_data)
    root, findings = _parse_xml_safe(xml_bytes)
    if root is None:
        return ValidationReport(valid=False, summary=None, findings=findings)

    if _local_name(root.tag) != "ODM":
        findings.append(
            ValidationFinding(
                code="CDISC_INVALID_ROOT",
                severity=Severity.ERROR,
                message=f"Root element must be 'ODM', got '{_local_name(root.tag)}'.",
                xpath="/",
            )
        )
        return ValidationReport(valid=False, summary=None, findings=findings)

    summary = summarize_define_xml(root)

    if summary.odm_version != "1.3.2":
        findings.append(
            ValidationFinding(
                code="CDISC_UNEXPECTED_ODM_VERSION",
                severity=Severity.ERROR if strict else Severity.WARNING,
                message=f"Define-XML 2.1 expects ODMVersion='1.3.2', got '{summary.odm_version}'.",
                xpath="/ODM/@ODMVersion",
            )
        )

    if not summary.define_version or not summary.define_version.startswith("2.1"):
        findings.append(
            ValidationFinding(
                code="CDISC_INVALID_DEFINE_VERSION",
                severity=Severity.ERROR,
                message=f"def:DefineVersion must be '2.1.x', got '{summary.define_version}'.",
                xpath="/ODM/Study/MetaDataVersion/@def:DefineVersion",
            )
        )

    findings.extend(check_oid_crossrefs(root))
    findings.extend(check_controlled_terminology(root, strict=strict))
    findings.extend(check_fda_trc(root))

    has_errors = any(f.severity == Severity.ERROR for f in findings)
    return ValidationReport(valid=not has_errors, summary=summary, findings=findings)


def parse_and_check_oid_crossrefs(xml_data: str | bytes) -> ValidationReport:
    """Parse XML and run only OID cross-reference checks."""
    xml_bytes = _to_xml_bytes(xml_data)
    root, findings = _parse_xml_safe(xml_bytes)
    if root is None:
        return ValidationReport(valid=False, summary=None, findings=findings)
    summary = summarize_define_xml(root)
    findings.extend(check_oid_crossrefs(root))
    return ValidationReport(
        valid=not any(f.severity == Severity.ERROR for f in findings),
        summary=summary,
        findings=findings,
    )


def parse_and_check_fda_trc(xml_data: str | bytes) -> ValidationReport:
    """Parse XML and run only FDA Technical Rejection Criteria checks."""
    xml_bytes = _to_xml_bytes(xml_data)
    root, findings = _parse_xml_safe(xml_bytes)
    if root is None:
        return ValidationReport(valid=False, summary=None, findings=findings)
    summary = summarize_define_xml(root)
    findings.extend(check_fda_trc(root))
    return ValidationReport(
        valid=not any(f.severity == Severity.ERROR for f in findings),
        summary=summary,
        findings=findings,
    )


def parse_and_check_ct(xml_data: str | bytes, *, strict: bool = False) -> ValidationReport:
    """Parse XML and run only Controlled Terminology and DataType checks."""
    xml_bytes = _to_xml_bytes(xml_data)
    root, findings = _parse_xml_safe(xml_bytes)
    if root is None:
        return ValidationReport(valid=False, summary=None, findings=findings)
    summary = summarize_define_xml(root)
    findings.extend(check_controlled_terminology(root, strict=strict))
    return ValidationReport(
        valid=not any(f.severity == Severity.ERROR for f in findings),
        summary=summary,
        findings=findings,
    )
