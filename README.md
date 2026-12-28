# `cdisc-gate`

![Version](https://img.shields.io/badge/version-1.0.1-blue?style=flat-square)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg?style=flat-square)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg?style=flat-square)](https://www.python.org/downloads/)

**CDISC Define-XML 2.1 & FDA TRC Gate** — Stop FDA eCTD Technical Rejection Criteria (TRC) refusals before submission. Validates CDISC Define-XML 2.1, SDTM/ADaM OID cross-references, and Controlled Terminology offline.

## The Problem
FDA refuses clinical study submissions at the gateway when Define-XML 2.1 OIDs, ValueListDefs, or Controlled Terminology codelists drift from SDTM/ADaM datasets. Catching a single broken OID or missing Origin after eCTD packaging costs days of regulatory delay.

```text
  Define-XML 2.1 + SDTM/ADaM OIDs
                 |
                 v
  +-----------------------------+
  |    cdisc-gate CLI / MCP     |
  |  (Zero-dep Python >=3.11)   |
  +--------------+--------------+
                 v
   Deterministic Pre-Flight Pass/Fail
```

## Quickstart

Install editable or from source in Python 3.11+:

```bash
pip install -e .
cdisc-gate healthcheck --json
python examples/quickstart.py
```

Key capabilities:

- **Zero Runtime Python Dependencies:** Runs on Python `>=3.11` standard library.
- **Deterministic Validation:** Repeatable pass/fail outputs suited for CI/CD gates and pre-flight audits.
- **MCP Server (`cdisc-gate-mcp`):** Exposes deterministic validation tools over stdio MCP.

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md).

- `src/cdisc_gate/__init__.py`: Public Python API (17 exported symbols).
- `src/cdisc_gate/cli.py`: CLI entrypoint supporting `healthcheck` subcommands.
- `src/cdisc_gate/mcp_server.py`: Stdio MCP server entrypoint (`cdisc-gate-mcp`).
- `examples/quickstart.py`: Runnable end-to-end verification script.
- `tests/`: Unit, integration, property, and mutation/fuzz test suites.

## Competitive Comparison Matrix

| Dimension | `cdisc-gate` | `cdisc-rules-engine` (CORE) | `Pinnacle 21` | `EPAM sdtm_validator` |
| :--- | :---: | :---: | :---: | :---: |
| Primary Focus | Offline Define-XML 2.1 & FDA TRC gate | Full YAML conformance engine | Enterprise regulatory suite | SDTM validator UI |
| Runtime Dependencies | Zero (Python stdlib) | Python + YAML rule stack | Desktop / Cloud | External deps |
| Stdio MCP Server | Yes (`cdisc-gate-mcp`) | No | No | No |
| Onboarding Time | Minutes (local) | Hours (API setup) | Weeks–months | Hours |
| Offline Privacy | 100% local | API for rules/CT | Local / Cloud | Local |
## When NOT to Use

- **Not an eCTD Gateway Submitter:** Validates Define-XML 2.1 and TRC rules locally; it does not transmit packages to FDA ESG or PMDA.
- **Not a SAS/XPT Converter:** Inspects XML metadata and dataset cross-references rather than converting raw clinical data into XPT/Dataset-JSON.
- **Not a Regulatory Filing Sign-Off:** Passing local checks supports pre-flight QA; sponsors remain responsible for ICH/FDA compliance.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
