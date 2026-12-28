# Architecture: cdisc-gate

This document specifies the internal architecture, offline CDISC Define-XML 2.1 and FDA Technical Rejection Criteria (TRC) validation pipeline, CLI and MCP interfaces, and AIAG-VDA FMEA for `cdisc-gate` (`v1.0.2`).

---

## 1. Architectural Overview

`cdisc-gate` is a **zero-runtime-dependency Python (`>=3.11`) offline clinical metadata validator** (`dependencies = []` in `pyproject.toml`). It validates CDISC Define-XML 2.1 files, SDTM/ADaM OID cross-references, `ValueListDef` integrity, Origin attributes, and Controlled Terminology codelists locally—eliminating FDA eCTD gateway refusals without calling external CDISC Library APIs or uploading study metadata to cloud services.

---

## 2. End-to-End Validation Pipeline

```text
  +----------------------------+     +----------------------------+
  | Define-XML 2.1 +           | --> | cli.py (cdisc-gate) /      |
  | SDTM / ADaM OID Metadata   |     | mcp_server.py              |
  +----------------------------+     +----------------------------+
                                                  |
                                                  v
                                     +----------------------------+
                                     | engine.py                  |
                                     |  - XML well-formedness     |
                                     |  - ItemGroupDef/ItemDef OID|
                                     |  - ValueListDef cross-refs |
                                     |  - Origin & CT codelists   |
                                     |  - FDA TRC pre-flight rules|
                                     +----------------------------+
                                                  |
                                                  v
                                     +----------------------------+
                                     | models.py + license_guard  |
                                     | Deterministic JSON Verdict |
                                     | + Audit Findings           |
                                     +----------------------------+
```

---

## 3. Core Module Responsibilities (`src/cdisc_gate/`)

| Module | Key Symbols / Responsibility |
| :--- | :--- |
| `src/cdisc_gate/engine.py` | Offline Define-XML 2.1 parser and validator checking OID cross-references, `ValueListDef` bindings, `Origin` attributes, Controlled Terminology codelists, and FDA eCTD TRC rules. |
| `src/cdisc_gate/models.py` | Typed dataclasses representing validation reports, rule severities, and OID findings. |
| `src/cdisc_gate/cli.py` | `cdisc-gate` CLI entrypoint (`healthcheck`, validation subcommands, `--json`). |
| `src/cdisc_gate/mcp_server.py` | `cdisc-gate-mcp` Stdio JSON-RPC 2.0 server exposing deterministic Define-XML 2.1 & TRC validation tools. |
| `src/cdisc_gate/license_guard.py` | Open-core / commercial license guard (`Apache-2.0` / `LICENSE-COMMERCIAL.md`). |

---

## 4. Core Validation & Privacy Invariants

1. **100% Offline Execution:** Zero calls to external CDISC Library APIs or FDA ESG gateways; clinical trial metadata stays inside the sponsor's local environment or CI runner.
2. **Zero Runtime Dependencies:** Built exclusively on Python `>=3.11` standard library (`dependencies = []`).
3. **Referential Integrity:** Every `ItemRef`, `ItemDef`, `CodeListRef`, and `ValueListRef` OID resolves deterministically without dangling references.
4. **Strict Typing & Quality:** `mypy --strict` and `ruff` checks (`S` security rules enabled) enforced via `pyproject.toml`.

---

## 5. AIAG-VDA Failure Mode & Effects Analysis (FMEA)

| Failure Mode | Potential Effect | Root Cause | Severity | Mitigation | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Dangling `ItemDef` / `CodeList` OID | FDA eCTD TRC rejection | Manual XML edit drift | Critical | Cross-reference check in `engine.py` | Unit + fixture tests |
| Missing `Origin` attribute | Regulatory validation error | Incomplete metadata spec | High | Mandatory `Origin` check | Integration tests |
| `ValueListDef` mismatch | Dataset/metadata drift | Wrong variable binding | High | `ValueListDef` integrity scan | XML fixture tests |
| Cloud data egress | Sponsor privacy breach | External SaaS validator | Critical | 100% offline stdlib execution | Network-free CI test |
| Malformed XML input | Unhandled parser crash | Broken Define-XML export | High | Safe stdlib XML error handling | Fuzz/edge tests |
| Unverified codelist value | CT conformance warning | Out-of-term value | Medium | Controlled Terminology check | Rule unit tests |

---

## 6. Exit Codes & CI Integration

| Exit Code | Meaning | Action |
| :--- | :--- | :--- |
| `0` | Define-XML 2.1 and TRC pre-flight checks passed | Proceed to Pinnacle 21 / CORE / eCTD packaging |
| `1` | One or more OID, Origin, ValueListDef, or CT defects found | Fix metadata findings before gateway submission |
| `2` | Invalid CLI flag or unreadable file path | Run `cdisc-gate --help` |

---

## 7. Related Documentation

- [README](../README.md) — overview, quickstart, and competitive matrix
- [Specification](spec.md) — rule specifications and schemas
- [Quickstart Example](../examples/quickstart.py) — runnable end-to-end verification script
- [Competitive Research](COMPETITIVE_RESEARCH.md) — comparison vs `cdisc-rules-engine` (CORE), Pinnacle 21, and EPAM `sdtm_validator`

## 8. Operational Constraints

- Offline metadata pre-flight gate only: does not transmit packages to FDA ESG or PMDA.
- Does not convert raw clinical data into SAS XPT or Dataset-JSON formats.
- Sponsors remain responsible for final regulatory ICH/FDA/PMDA submission sign-off.
- Dual-licensed under `Apache-2.0` / `LICENSE-COMMERCIAL.md` (see `license_guard.py`).

## 9. Verification Summary

- Run `pytest -v --strict-markers` and `mypy src/cdisc_gate` to verify all rules and strict types.
- Run `cdisc-gate healthcheck --json` and `python examples/quickstart.py` as quick smoke checks.

## 10. Public API Surface

- `src/cdisc_gate/__init__.py` exports 17 typed public symbols for embedding directly into clinical data CI pipelines.
- `cdisc-gate-mcp` exposes the same deterministic rules over Stdio JSON-RPC 2.0 for agent-assisted QA review.
- Zero outbound network calls during validation; safe for air-gapped clinical QA runners.
- Run `cdisc-gate --help` to inspect available CLI subcommands and JSON flags.
- Refer to `docs/spec.md` for full rule identifiers and exit code contracts.
