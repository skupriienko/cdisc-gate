# Commercial License & Community Grant (`LICENSE-COMMERCIAL.md`)

**Copyright (c) 2026 Serhii Kupriienko (`cdisc-definexml-trc-gate`). All rights reserved.**

This repository operates under an **Open-Core Dual-Contour Model** combining an open-source core (**`Apache-2.0`**, [`LICENSE`](LICENSE)) with a commercial **Common Paper Software License Agreement (Version 1.0)** Cover Page and RegTech Additional Conditions (`$189/mo` Enterprise tier).

---

## 1. Permanently Open-Source Core (`Apache-2.0`)

The following core components remain permanently free and open-source under the **Apache License, Version 2.0** ([`LICENSE`](LICENSE)), including for distribution via **PyPI** and open-source CI pipelines:

- Local CLI commands (`cdisc-definexml-trc-gate validate`, `oid-check`, `trc-check`, `ct-check`, `summarize`, `healthcheck`)
- Stateless CDISC Define-XML 2.1 / ODM 1.3.2 structural validator, OID cross-reference engine, Controlled Terminology C-code checker, and FDA TRC gate

---

## 2. Common Paper Software License Agreement (v1.0) — Cover Page & Commercial Tiers

For all commercial, enterprise, and Control Plane usage outside Section 1, this document serves as the **Cover Page** incorporating by reference the **Common Paper Software License Agreement Standard Terms Version 1.0** (`https://commonpaper.com/standards/software-license-agreement/1.0/`, the *"Standard Terms"*). In the event of any conflict, this Cover Page and the Additional Conditions in Section 3 prevail over the Standard Terms.

### 2.1 Community Seed Grant (`$0/mo`, `< 200` Employees — Free)
Licensor grants a **no-cost Community Seed License** for self-hosted internal use of `cdisc-definexml-trc-gate-mcp` (`CDISC_GATE_ENFORCE_LICENSE=0`) exclusively to:
1. Individual developers, open-source maintainers, and non-profit academic researchers; OR
2. Commercial organizations that, together with all corporate affiliates, employ **strictly fewer than 200 employees** (`< 200` total headcount) AND generate **less than $10M USD** in annual gross revenue, provided the deployment is for internal engineering/biometrics use only and is **not** resold as a hosted SaaS, CRO portal, or multi-tenant eCTD submission gateway.

### 2.2 Commercial Enterprise Subscription (`$189.00/mo` per Workspace / Gateway)
A paid commercial subscription (**`$189.00/month` per workspace/gateway**, with an active `cdisc_gate_live_...` key when `CDISC_GATE_ENFORCE_LICENSE=1`) is **mandatory** where ANY of the following applies:
1. **200+ Employee Threshold:** Customer (including parent, subsidiary, or affiliated entities) has **200 or more employees** (`>= 200`) or **`>= $10M USD`** annual gross revenue.
2. **Production eCTD Pre-Submission & Managed MCP Governance:** Production use of automated MCP server gating (`cdisc-definexml-trc-gate-mcp`) across clinical trial pipelines or NDA/BLA/MAA submissions.
3. **Commercial Multi-Tenant / Managed Hosting:** Offering `cdisc-definexml-trc-gate` validation or MCP tools to third parties as a hosted SaaS or CRO service.

### 2.3 General Cap Amount (Limitation of Liability)
To the maximum extent permitted by applicable law, Licensor's total cumulative liability arising out of or relating to this Agreement or the Software shall not exceed the **General Cap Amount**, equal to **100% of the subscription fees actually paid by Customer in the twelve (12) months immediately preceding the event giving rise to liability** (or **$100.00 USD** aggregate for `$0` Community Seed or evaluation use).

---

## 3. Additional Conditions (RegTech Non-Reliance & `"AS IS"` Disclaimer)

1. **Technical Pre-Flight Aid Only (No Regulatory or Clinical Advice):** `cdisc-definexml-trc-gate` is an automated technical linter and pre-flight validation utility. A passing report (`valid: true`) does **not** constitute regulatory, clinical, or legal advice, nor does it guarantee acceptance by the FDA, PMDA, or EMA.
2. **Warranty Disclaimer (`"AS IS"`):** THE SOFTWARE AND VALIDATION RULES ARE PROVIDED **`"AS IS"`** AND `"AS AVAILABLE"` WITHOUT WARRANTIES OF ANY KIND, EXPRESS OR IMPLIED.
3. **Exclusion of Regulatory Delays & Consequential Damages:** IN NO EVENT SHALL LICENSOR BE LIABLE FOR ANY **ECTD TECHNICAL REJECTIONS, SUBMISSION DELAYS, CLINICAL HOLD COSTS, LOST PROFITS, OR INDIRECT, INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES**, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.
