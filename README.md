# cdisc-definexml-trc-gate

Zero-dependency **FDA/PMDA CDISC Define-XML 2.1**, **SDTM/ADaM Study-Data OID Cross-Reference**, **Controlled Terminology**, and **FDA Technical Rejection Criteria (TRC)** Gate.

## Features

- **Define-XML 2.1 / ODM 1.3.2 & XXE Security Gate**: Blocks `<!DOCTYPE` / `<!ENTITY` payloads, verifies ODM `1.3.2` (`Snapshot`) and `def:DefineVersion` (`2.1.x`), `Study`, `MetaDataVersion`, and `def:Standards`.
- **OID Cross-Reference Integrity**: Verifies `ItemRef/@ItemOID -> ItemDef`, `CodeListRef/@CodeListOID -> CodeList`, `ItemRef/@MethodOID -> MethodDef`, `def:ValueListRef/@ValueListOID -> def:ValueListDef`, `def:WhereClauseRef/@WhereClauseOID -> def:WhereClauseDef`, `RangeCheck/@ItemOID -> ItemDef`, and detects duplicate OIDs.
- **Controlled Terminology & DataType Gate**: Validates ODM `DataType` values and `Alias[@Context="nci:ExtCodeID"]` NCI Thesaurus `C-code` format (`^C\d+$`).
- **FDA Technical Rejection Criteria (TRC) Gate**: Enforces `Study`/`MetaDataVersion` OID presence, Trial Summary (`TS`) domain for SDTM (`Tabulation`), `DM` (SDTM) / `ADSL` (ADaM) presence, and safe lowercase `.xpt` / `.json` `def:leaf/@xlink:href` dataset paths.
- **MCP 2026-07-28 Stdio Server**: Exposes 5 deterministic JSON-RPC 2.0 tools over stdio with a 4 MiB frame guard.

## Usage

Requires Python `>= 3.11` with zero third-party runtime dependencies.

```bash
cdisc-definexml-trc-gate validate define.xml --strict --json
cdisc-definexml-trc-gate trc-check define.xml --json
cdisc-definexml-trc-gate-mcp
```

## Licensing

- **Core**: Apache License, Version 2.0 ([LICENSE](LICENSE)).
- **Enterprise / Commercial**: Common Paper SLA v1.0 ([LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md)).
