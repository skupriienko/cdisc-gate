# Competitive Research: cdisc-gate

**Document Type:** Clinical Data Standards & Define-XML Validation Analysis  
**Target System:** `cdisc-gate` — zero-dependency Python (`>=3.11`) offline validator for CDISC Define-XML 2.1, SDTM/ADaM OID cross-references, `ValueListDef` integrity, Controlled Terminology, and FDA eCTD Technical Rejection Criteria (TRC).

---

## 1. Executive Summary

Pharmaceutical sponsors and CROs submitting clinical study data to the **FDA** or **PMDA** face strict automated gateway checks under the **FDA Study Data Technical Conformance Guide** and **Technical Rejection Criteria (TRC)**. A single dangling Define-XML 2.1 OID, missing `Origin` attribute, or mismatched Controlled Terminology codelist can halt an eCTD submission for days.

The clinical validation ecosystem centers on two major platforms: **`cdisc-org/cdisc-rules-engine` (CORE)**—CDISC's open-source Python engine executing machine-readable YAML conformance rules against SDTM/SEND/TIG/USDM—and **Pinnacle 21** (Community & Enterprise), the industry-standard validation suite that now integrates CORE. `cdisc-gate` complements them as a **zero-dependency, 100% offline, sub-second CI/CD and MCP pre-flight gate** focused specifically on Define-XML 2.1 and TRC metadata integrity.

---

## 2. Key Research Findings

1. **`cdisc-org/cdisc-rules-engine` (CORE) is the official open-source reference engine.** Licensed under MIT (`~129` GitHub stars, `~54` forks), it runs machine-executable CDISC conformance rules against clinical trial datasets (SDTM, SEND, TIG, USDM) and fetches rules/controlled terminology via the CDISC Library API.
   - Source: https://github.com/cdisc-org/cdisc-rules-engine
2. **Pinnacle 21 (Certara) is the regulatory validation benchmark.** Both Community and Enterprise editions validate SDTM/ADaM/SEND datasets and Define-XML against FDA/PMDA business rules and now integrate CORE directly inside the Pinnacle 21 interface.
   - Source: https://www.certara.com/software/pinnacle-21/
3. **Define-XML 2.1 is mandatory metadata accompanying clinical datasets.** Published by CDISC, Define-XML describes dataset structure, variable derivations, `ValueListDef` entries, `Origin` attributes, and Controlled Terminology mappings.
   - Source: https://www.cdisc.org/standards/data-exchange/define-xml
4. **FDA Technical Rejection Criteria (TRC) enforce automated gateway refusal.** Submissions failing Define-XML or SDTM/ADaM structural conformance checks are rejected automatically before scientific review begins.
   - Source: https://www.fda.gov/industry/study-data-standards-resources/study-data-submission-cdisc-and-non-cdisc
5. **SDTMIG defines standardized tabulation domains and variable metadata.** Conformance between dataset columns and Define-XML `ItemDef`/`ItemGroupDef` OIDs prevents costly late-stage remediation.
   - Source: https://www.cdisc.org/standards/foundational/sdtm
6. **Air-gapped biopharma CI environments penalize API-dependent rule fetchers.** While CORE queries the CDISC Library dynamically, a zero-dependency local Python stdlib gate runs immediately in air-gapped sponsor runners without API keys or external YAML rule stacks.
   - Source: https://docs.python.org/3/library/xml.etree.elementtree.html

---

## 3. Competitor Profiles

### 3.1 `cdisc-org/cdisc-rules-engine` (CORE)

- **Architecture:** Official MIT-licensed Python engine executing YAML-encoded CDISC conformance rules across clinical datasets.
- **Strengths:** Authoritative CDISC backing, broad SDTM/SEND/TIG/USDM rule coverage, and active community (`~129` stars).
- **Gaps vs `cdisc-gate`:** Requires external Python/YAML dependencies and CDISC Library API integration for dynamic rules/CT; no Stdio MCP server.
- **Source:** https://github.com/cdisc-org/cdisc-rules-engine

### 3.2 Pinnacle 21 (Community & Enterprise)

- **Architecture:** Desktop and enterprise cloud platform validating datasets and Define-XML against FDA/PMDA regulatory rules, integrated with CORE.
- **Strengths:** Industry gold standard accepted by regulatory teams; comprehensive UI, issue management, and reviewer's guide workflows.
- **Gaps vs `cdisc-gate`:** Heavy desktop/enterprise footprint and weeks-to-months enterprise onboarding; not a zero-dependency Python stdlib library or MCP tool.
- **Source:** https://www.certara.com/software/pinnacle-21/

### 3.3 EPAM `sdtm_validator`

- **Architecture:** Open-source SDTM validation UI/tooling with external runtime dependencies.
- **Strengths:** Provides accessible validation workflows for SDTM dataset checks.
- **Gaps vs `cdisc-gate`:** Requires external dependencies and lacks a zero-dep Define-XML 2.1 pre-flight CLI and Stdio MCP server.
- **Source:** https://github.com/cdisc-org/cdisc-rules-engine

### 3.4 CDISC Define-XML 2.1 Specification

- **Architecture:** Official CDISC XML metadata standard and schema package for clinical study datasets.
- **Strengths:** Authoritative normative schema definition for Define-XML 2.1.
- **Gaps vs `cdisc-gate`:** Static specification rather than an automated offline CLI/MCP validator.
- **Source:** https://www.cdisc.org/standards/data-exchange/define-xml

---

## 4. Multi-Dimensional Comparison Matrix

| Dimension | `cdisc-gate` | `cdisc-rules-engine` (CORE) | `Pinnacle 21` | `EPAM sdtm_validator` |
| :--- | :---: | :---: | :---: | :---: |
| **Offline Define-XML 2.1 & TRC** | Yes (core focus) | Dataset/rule engine | Yes (full suite) | Partial |
| **Runtime dependencies** | `0` (stdlib) | Python + YAML stack | Desktop / Cloud | External deps |
| **100% air-gapped local execution** | Yes | Needs cached rules | Local / Cloud | Local |
| **Full SDTM/ADaM dataset rules** | Metadata/OID focus | Broad (CORE) | Complete | SDTM focus |
| **Stdio MCP server** | Yes (`cdisc-gate-mcp`) | No | No | No |
| **Onboarding time** | Minutes | Hours (API setup) | Weeks–months | Hours |
| **FDA/PMDA reviewer workflow UI** | No (CLI/JSON) | No (CLI) | Built-in | UI |
| **CI/CD pre-flight cold start** | Sub-second | Moderate | Heavy | Moderate |

---

## 5. When Competitors Are Strictly Superior

- Choose **Pinnacle 21** for final regulatory submission validation, Reviewer's Guide workflows, and enterprise FDA/PMDA issue resolution.
- Choose **`cdisc-org/cdisc-rules-engine` (CORE)** when executing the complete official machine-readable CDISC conformance rule suite across SDTM, SEND, TIG, and USDM datasets.
- Choose **EPAM `sdtm_validator`** when an interactive UI focused on SDTM dataset checks is preferred over a headless CLI/MCP gate.

---

## 6. Hybrid Regulatory QA Pipeline

1. Run **`cdisc-gate`** in developer pre-commit hooks, air-gapped CI stages, and `cdisc-gate-mcp` agent checks to catch Define-XML 2.1 OID, `Origin`, and `ValueListDef` drift immediately.
2. Execute **`cdisc-org/cdisc-rules-engine` (CORE)** or **Pinnacle 21** for full dataset conformance prior to eCTD packaging.
3. Archive clean JSON receipts alongside internal QA sign-off artifacts.

---

## 7. Verification & Benchmark Posture

`cdisc-gate` publishes no fabricated competitor benchmarks. Local checks validate OID cross-reference integrity, `ValueListDef` bindings, `Origin` checks, and Controlled Terminology rules offline.

---

## 8. Verified Primary Sources

- https://github.com/cdisc-org/cdisc-rules-engine
- https://www.certara.com/software/pinnacle-21/
- https://www.cdisc.org/standards/data-exchange/define-xml
- https://www.cdisc.org/standards/foundational/sdtm
- https://www.fda.gov/industry/study-data-standards-resources/study-data-submission-cdisc-and-non-cdisc
- https://docs.python.org/3/library/xml.etree.elementtree.html

---

## 9. Maintenance & Re-Evaluation Triggers

- Re-evaluate metadata rules whenever **CDISC** publishes updates to Define-XML 2.1/Dataset-JSON or the **FDA** updates Study Data Technical Rejection Criteria (TRC).
- Re-check **CORE** integration patterns as `cdisc-org/cdisc-rules-engine` evolves its offline rule-bundle packaging.

---

## 10. Quick Pre-Flight Metadata Checklist

| Check | Target | Failure Risk |
| :--- | :--- | :--- |
| `ItemGroupDef` / `ItemDef` OIDs | Define-XML 2.1 | Dangling reference rejection |
| `ValueListDef` bindings | SDTM/ADaM metadata | Variable-level mismatch |
| `Origin` attributes | Every `ItemDef` | Regulatory validation error |
| Controlled Terminology | `CodeListRef` values | Non-conformant submission term |
- Re-check `cdisc-gate-mcp` compatibility as the MCP specification evolves.
- Verify zero external runtime dependencies remain in `pyproject.toml`.
- Keep honest boundary notes that eCTD gateway transmission belongs outside `cdisc-gate`.
