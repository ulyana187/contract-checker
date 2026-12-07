# Contract Pre-Check Report

- **Source file:** `sample_contract.txt`
- **Generated:** 2026-12-07 10:27 UTC
- **Engine:** rule-based preliminary checker (Python standard library only)

## Summary

| Risk level | Findings |
|---|---:|
| High | 3 |
| Medium | 6 |
| Low | 3 |
| Info | 0 |
| **Total** | **12** |

## Findings

### 1. [HIGH] CON-001 — Contradiction

- **Clause / section:** Clause 2.5
- **Fragment:** "2.5. The Service Provider guarantees completion of the entire project within three months, regardless of the actual number of hours required."
- **Problem type:** Contradiction
- **Risk level:** High
- **Requires manual review:** No
- **Explanation:** The contract combines Time & Material billing (the Client pays for all hours worked) with a guaranteed completion of the whole project within a fixed period regardless of the hours required. The two models are economically incompatible: if the fixed deadline is missed, it is unclear whether the extra hours are still billable.

### 2. [HIGH] CON-002 — Contradiction

- **Clause / section:** Clause 4.4
- **Fragment:** "4.4. The Client may reject any timesheet at any time, including after payment of the relevant invoice."
- **Problem type:** Contradiction
- **Risk level:** High
- **Requires manual review:** No
- **Explanation:** Timesheets are deemed approved if the Client stays silent for a fixed period, yet the Client may simultaneously reject any timesheet at any time, even after payment. The deemed-approval mechanism is effectively cancelled by the unlimited rejection right.

### 3. [HIGH] CON-003 — Potential contradiction

- **Clause / section:** Clause 6.2
- **Fragment:** "6.2. The Service Provider may reuse any code developed for the Client in other projects without restrictions."
- **Problem type:** Potential contradiction
- **Risk level:** High
- **Requires manual review:** Yes
- **Explanation:** All deliverables become the exclusive property of the Client, but the Service Provider simultaneously reserves the right to reuse the same code in other projects without restrictions. Exclusive ownership and unrestricted reuse are difficult to reconcile; whether a licence-back or carve-out is intended requires manual review.

### 4. [MEDIUM] CON-004 — Commercial imbalance

- **Clause / section:** Clause 6.3
- **Fragment:** "6.3. The Client shall receive all intellectual property rights regardless of whether the corresponding invoices have been paid."
- **Problem type:** Commercial imbalance
- **Risk level:** Medium
- **Requires manual review:** Yes
- **Explanation:** Intellectual property rights are transferred regardless of whether the corresponding invoices have been paid. This removes a common commercial safeguard for the Service Provider; whether this is intended requires manual review.

### 5. [MEDIUM] CON-005 — Tension between clauses

- **Clause / section:** Clause 9.1
- **Fragment:** "9.1. The Service Provider shall be liable for all direct and indirect damages arising from the provision of services."
- **Problem type:** Tension between clauses
- **Risk level:** Medium
- **Requires manual review:** Yes
- **Explanation:** The Service Provider is made liable for all direct and indirect damages, while another clause caps the total liability. The interaction between the broad wording, the cap and any carve-outs from the cap requires manual review.

### 6. [MEDIUM] CON-006 — Inconsistency

- **Clause / section:** Clause 10.2
- **Fragment:** "10.2. Any disputes arising out of this Agreement shall be resolved exclusively by the courts of Poland."
- **Problem type:** Inconsistency
- **Risk level:** Medium
- **Requires manual review:** No
- **Explanation:** The contract is governed by the laws of Estonia but disputes are assigned to the courts of Poland. This combination is possible yet unusual; verify that the choice of forum is intended and enforceable.

### 7. [MEDIUM] CON-007 — Protection gap

- **Clause / section:** Clause 5.3
- **Fragment:** "5.3. The Parties agree that a separate NDA will be signed after the first month of cooperation."
- **Problem type:** Protection gap
- **Risk level:** Medium
- **Requires manual review:** Yes
- **Explanation:** Confidentiality obligations apply from the start of the cooperation, but the separate NDA is only to be signed after the first month. Whether the interim protection is sufficient requires manual review.

### 8. [MEDIUM] CON-008 — Disproportionate remedy

- **Clause / section:** Clause 7.2
- **Fragment:** "7.2. The Client may terminate the Agreement immediately if the Service Provider fails to meet any project deadline."
- **Problem type:** Disproportionate remedy
- **Risk level:** Medium
- **Requires manual review:** Yes
- **Explanation:** The Client may terminate immediately if the Service Provider fails to meet any project deadline, however minor, and without a cure period. Proportionality of this remedy and its interaction with the ordinary notice period require manual review.

### 9. [MEDIUM] CON-010 — Overly broad restriction

- **Clause / section:** Clause 8.2
- **Fragment:** "8.2. This restriction applies regardless of whether the employee or contractor was involved in the Client's project."
- **Problem type:** Overly broad restriction
- **Risk level:** Medium
- **Requires manual review:** Yes
- **Explanation:** The non-solicitation restriction extends to every employee or contractor of the Service Provider, including persons not involved in the Client's project, and survives termination for a long period. Its breadth and enforceability require manual review.

### 10. [LOW] CON-009 — Auto-renewal

- **Clause / section:** Clause 7.4
- **Fragment:** "7.4. The Agreement shall automatically renew for successive one-month periods unless either Party gives notice of non-renewal at least 30 calendar days before the end of the curre…"
- **Problem type:** Auto-renewal
- **Risk level:** Low
- **Requires manual review:** Yes
- **Explanation:** The Agreement renews automatically unless notice of non-renewal is given within a limited window. Combined with the estimated project duration this may extend obligations beyond what the Parties expect. Requires manual review.

### 11. [LOW] CON-011 — Asymmetric timelines

- **Clause / section:** Clause 3.4
- **Fragment:** "3.4. If payment is delayed, the Service Provider may suspend the services after giving the Client 5 business days' written notice."
- **Problem type:** Asymmetric timelines
- **Risk level:** Low
- **Requires manual review:** Yes
- **Explanation:** Payment is due within 15 calendar days while services may be suspended after only 5 business days' notice. The asymmetry may be intended but requires manual review.

### 12. [LOW] CON-012 — Commercial imbalance

- **Clause / section:** Clause 3.5
- **Fragment:** "3.5. Any additional expenses, including third-party services and software licenses, shall be paid by the Service Provider."
- **Problem type:** Commercial imbalance
- **Risk level:** Low
- **Requires manual review:** Yes
- **Explanation:** All additional expenses, including third-party services and software licences, are borne by the Service Provider while the Client pays for all hours worked. Verify that this allocation of costs is intended. Requires manual review.

## Disclaimer

This report was produced by an automated rule-based pre-check. It is **not** legal advice and not a substitute for review by a qualified lawyer. Findings describe textual observations only; items marked "Requires manual review" could not be reliably determined automatically.
