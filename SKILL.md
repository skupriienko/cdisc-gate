---
name: cdisc-gate
description: Zero-dependency FDA/PMDA CDISC Define-XML 2.1, SDTM/ADaM Study-Data OID Cross-Reference, Controlled Terminology & FDA Technical Rejection Criteria (TRC) Gate.
---

# Skill: FDA/PMDA CDISC Define-XML 2.1 & TRC Gate

Use `cdisc-gate` to validate CDISC Define-XML 2.1 (`ODM 1.3.2`) files, audit SDTM/ADaM OID cross-references, verify NCI Controlled Terminology `C-code` aliases, and enforce FDA Technical Rejection Criteria (TRC) before eCTD submission.

## CLI Commands

```bash
# 1. Full Define-XML 2.1 + OID + CT + FDA TRC validation
cdisc-gate validate define.xml --strict --json

# 2. Check OID referential integrity only
cdisc-gate oid-check define.xml --json

# 3. Check FDA Technical Rejection Criteria (TS, DM/ADSL, leaf hrefs)
cdisc-gate trc-check define.xml --json

# 4. Check Controlled Terminology C-codes and ODM DataTypes
cdisc-gate ct-check define.xml --json

# 5. Summarize study metadata, standards, and domains
cdisc-gate summarize define.xml --json

# 6. Start MCP 2026-07-28 stdio server
cdisc-gate-mcp
```
