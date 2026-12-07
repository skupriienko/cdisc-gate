"""FDA/PMDA CDISC Define-XML 2.1, OID Cross-Reference, Controlled Terminology & FDA TRC Gate."""

from __future__ import annotations

from cdisc_definexml_trc_gate.engine import (
    DEF_V21_NAMESPACE,
    ODM_NAMESPACE,
    check_controlled_terminology,
    check_fda_trc,
    check_oid_crossrefs,
    parse_and_check_ct,
    parse_and_check_fda_trc,
    parse_and_check_oid_crossrefs,
    summarize_define_xml,
    validate_define_xml,
)
from cdisc_definexml_trc_gate.license_guard import LicenseStatus, check_license
from cdisc_definexml_trc_gate.models import (
    Severity,
    StudySummary,
    ValidationFinding,
    ValidationReport,
)

__version__ = "1.0.0"

__all__ = [
    "DEF_V21_NAMESPACE",
    "LicenseStatus",
    "ODM_NAMESPACE",
    "Severity",
    "StudySummary",
    "ValidationFinding",
    "ValidationReport",
    "__version__",
    "check_controlled_terminology",
    "check_fda_trc",
    "check_license",
    "check_oid_crossrefs",
    "parse_and_check_ct",
    "parse_and_check_fda_trc",
    "parse_and_check_oid_crossrefs",
    "summarize_define_xml",
    "validate_define_xml",
]
