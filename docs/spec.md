# `cdisc-gate` Specification (v1.0.1)

## Overview

Stop FDA eCTD Technical Rejection Criteria (TRC) refusals before submission. Validates CDISC Define-XML 2.1, SDTM/ADaM OID cross-references, and Controlled Terminology offline.

## Problem Statement

FDA refuses clinical study submissions at the gateway when Define-XML 2.1 OIDs, ValueListDefs, or Controlled Terminology codelists drift from SDTM/ADaM datasets. Catching a single broken OID or missing Origin after eCTD packaging costs days of regulatory delay.

## Public Python API (`cdisc_gate`)

- `DEF_V21_NAMESPACE`
- `LicenseStatus`
- `ODM_NAMESPACE`
- `Severity`
- `StudySummary`
- `ValidationFinding`
- `ValidationReport`
- `__version__`
- `check_controlled_terminology`
- `check_fda_trc`
- `check_license`
- `check_oid_crossrefs`
- `parse_and_check_ct`
- `parse_and_check_fda_trc`
- `parse_and_check_oid_crossrefs`
- `summarize_define_xml`
- `validate_define_xml`

## CLI Interface

Primary entrypoint: `cdisc-gate`

Subcommands:

- `healthcheck`

Exit codes:
- `0`: Validation passed or informational command succeeded.
- `1`: Validation failed (errors detected) or invalid arguments.

## MCP Server

Run `cdisc-gate-mcp` for stdio Model Context Protocol integration.

## Security & Determinism

- Zero `#![forbid(unsafe_code)]` violations across Python and Rust sources.
- Zero hardcoded credentials or secret tokens.
- Offline-first deterministic validation by default.
