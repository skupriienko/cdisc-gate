"""Data models for CDISC Define-XML 2.1, OID cross-reference, CT, and FDA TRC Gate."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


class Severity(StrEnum):
    """Validation finding severity."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True, slots=True)
class ValidationFinding:
    """Single deterministic validation finding."""

    code: str
    severity: Severity
    message: str
    oid: str | None = None
    xpath: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize finding to a JSON-compatible dictionary."""
        return {
            "code": self.code,
            "severity": self.severity.value,
            "message": self.message,
            "oid": self.oid,
            "xpath": self.xpath,
        }


@dataclass(frozen=True, slots=True)
class StudySummary:
    """Extracted CDISC Define-XML 2.1 study summary."""

    study_oid: str | None
    study_name: str | None
    metadata_version_oid: str | None
    define_version: str | None
    odm_version: str | None
    standards: list[str]
    domains: list[str]
    purposes: list[str]
    item_group_count: int
    item_def_count: int
    codelist_count: int
    method_def_count: int
    where_clause_count: int

    def to_dict(self) -> dict[str, Any]:
        """Serialize study summary."""
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ValidationReport:
    """Complete CDISC Define-XML 2.1 & FDA TRC validation report."""

    valid: bool
    summary: StudySummary | None
    findings: list[ValidationFinding] = field(default_factory=list)

    @property
    def error_count(self) -> int:
        """Return count of error-level findings."""
        return sum(1 for f in self.findings if f.severity == Severity.ERROR)

    @property
    def warning_count(self) -> int:
        """Return count of warning-level findings."""
        return sum(1 for f in self.findings if f.severity == Severity.WARNING)

    def to_dict(self) -> dict[str, Any]:
        """Serialize report to a JSON-compatible dictionary."""
        return {
            "valid": self.valid,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "summary": self.summary.to_dict() if self.summary else None,
            "findings": [f.to_dict() for f in self.findings],
        }
