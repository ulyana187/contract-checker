"""Rule registry for the contract pre-check.

Every rule is a function that takes a ContractDocument and returns a list
of Finding objects (possibly empty).

To add a new rule, write:

    @register_rule("CON-0XX")
    def my_new_rule(doc):
        hit = doc.search(...)
        if not hit:
            return []
        return [finding_from_match(doc, hit, rule_id="CON-0XX", ...)]

The rule is picked up automatically by load_rules().
"""
from __future__ import annotations

import re

from checker import Finding, finding_from_match

RULES = []


def register_rule(rule_id: str):
    """Decorator that adds a rule function to the global registry."""

    def decorator(func):
        func.rule_id = rule_id
        RULES.append(func)
        return func

    return decorator


def load_rules():
    """Return a fresh copy of the registered rules."""
    return list(RULES)


# --------------------------------------------------------------------------
# Missing-section rules (generated from the table below).
# --------------------------------------------------------------------------

REQUIRED_SECTIONS = [
    ("SEC-001", "Payment", r"\bpayment\b|\bfees\b|\binvoices?\b", "Medium"),
    ("SEC-002", "Timesheets", r"timesheets?", "Low"),
    ("SEC-003", "NDA / Confidentiality", r"confidential|\bnda\b", "High"),
    ("SEC-004", "Intellectual Property", r"intellectual property", "High"),
    ("SEC-005", "Termination", r"terminat(?:e|ion)", "Medium"),
    ("SEC-006", "Non-Solicitation", r"non[- ]solicit", "Low"),
    ("SEC-007", "Liability", r"\bliability\b|\bliable\b", "High"),
    ("SEC-008", "Governing Law", r"governing law", "Medium"),
]


def _register_missing_section_rules():
    for rule_id, name, pattern, risk in REQUIRED_SECTIONS:

        def _rule(doc, _rule_id=rule_id, _name=name, _pattern=pattern, _risk=risk):
            if re.search(_pattern, doc.text, re.IGNORECASE):
                return []
            return [
                Finding(
                    clause="—",
                    snippet="(no matching text found in the document)",
                    issue_type="Missing section",
                    risk=_risk,
                    explanation=(
                        f'No mention of "{_name}" was found in the document. '
                        "The section may be placed in an appendix or use other "
                        "wording, so its absence must be verified. "
                        "Requires manual review."
                    ),
                    rule_id=_rule_id,
                )
            ]

        _rule.rule_id = rule_id
        RULES.append(_rule)


# --------------------------------------------------------------------------
# Contradiction / consistency rules.
# --------------------------------------------------------------------------


@register_rule("CON-001")
def rule_tnm_vs_fixed_deadline(doc):
    """Time & Material billing vs a guaranteed completion deadline."""
    tm = doc.search(r"time\s*(?:&|and)\s*material")
    guarantee = doc.search(
        r"guarantees?\s+(?:the\s+)?(?:entire\s+)?(?:project\s+)?completion"
    )
    if not (tm and guarantee):
        return []
    return [
        finding_from_match(
            doc,
            guarantee,
            rule_id="CON-001",
            issue_type="Contradiction",
            risk="High",
            requires_manual_review=False,
            explanation=(
                "The contract combines Time & Material billing (the Client pays "
                "for all hours worked) with a guaranteed completion of the whole "
                "project within a fixed period regardless of the hours required. "
                "The two models are economically incompatible: if the fixed "
                "deadline is missed, it is unclear whether the extra hours are "
                "still billable."
            ),
        )
    ]


@register_rule("CON-002")
def rule_deemed_approval_vs_rejection(doc):
    """Deemed timesheet approval vs an unlimited right to reject later."""
    approval = doc.search(r"(?:considered|deemed)\s+approved")
    rejection = doc.search(
        r"reject\s+(?:any\s+)?timesheets?\b[^.]*\b(?:at any time|after payment)"
    )
    if not (approval and rejection):
        return []
    return [
        finding_from_match(
            doc,
            rejection,
            rule_id="CON-002",
            issue_type="Contradiction",
            risk="High",
            requires_manual_review=False,
            explanation=(
                "Timesheets are deemed approved if the Client stays silent for a "
                "fixed period, yet the Client may simultaneously reject any "
                "timesheet at any time, even after payment. The deemed-approval "
                "mechanism is effectively cancelled by the unlimited rejection "
                "right."
            ),
        )
    ]


@register_rule("CON-003")
def rule_ip_assignment_vs_reuse(doc):
    """Exclusive IP ownership of the Client vs provider reuse rights."""
    assignment = doc.search(r"exclusive property of the client|assigned to the client")
    reuse = doc.search(r"reuse\s+(?:any\s+)?(?:code|components|materials)")
    if not (assignment and reuse):
        return []
    return [
        finding_from_match(
            doc,
            reuse,
            rule_id="CON-003",
            issue_type="Potential contradiction",
            risk="High",
            explanation=(
                "All deliverables become the exclusive property of the Client, "
                "but the Service Provider simultaneously reserves the right to "
                "reuse the same code in other projects without restrictions. "
                "Exclusive ownership and unrestricted reuse are difficult to "
                "reconcile; whether a licence-back or carve-out is intended "
                "requires manual review."
            ),
        )
    ]


@register_rule("CON-004")
def rule_ip_vs_payment(doc):
    """IP transferred regardless of payment status."""
    transfer = doc.search(
        r"intellectual property rights[^.]*regardless of whether|"
        r"regardless of whether[^.]*invoice[^.]*paid"
    )
    payment = doc.search(r"shall pay|\binvoices?\b")
    if not (transfer and payment):
        return []
    return [
        finding_from_match(
            doc,
            transfer,
            rule_id="CON-004",
            issue_type="Commercial imbalance",
            risk="Medium",
            explanation=(
                "Intellectual property rights are transferred regardless of "
                "whether the corresponding invoices have been paid. This removes "
                "a common commercial safeguard for the Service Provider; whether "
                "this is intended requires manual review."
            ),
        )
    ]


@register_rule("CON-005")
def rule_liability_broad_vs_cap(doc):
    """Broad liability wording next to a monetary cap."""
    broad = doc.search(r"liable\s+for\s+all\s+(?:direct\s+and\s+indirect|indirect)")
    cap = doc.search(
        r"liability[^.]{0,80}shall not exceed|shall not exceed[^.]{0,80}liability"
    )
    if not (broad and cap):
        return []
    return [
        finding_from_match(
            doc,
            broad,
            rule_id="CON-005",
            issue_type="Tension between clauses",
            risk="Medium",
            explanation=(
                "The Service Provider is made liable for all direct and indirect "
                "damages, while another clause caps the total liability. The "
                "interaction between the broad wording, the cap and any "
                "carve-outs from the cap requires manual review."
            ),
        )
    ]


@register_rule("CON-006")
def rule_governing_law_vs_forum(doc):
    """Governing law and dispute forum point to different countries."""
    law = doc.search(r"governed by the laws of\s+([A-Za-z]+)")
    forum = doc.search(r"courts of\s+([A-Za-z]+)")
    if not (law and forum):
        return []
    if law.group(1).lower() == forum.group(1).lower():
        return []
    return [
        finding_from_match(
            doc,
            forum,
            rule_id="CON-006",
            issue_type="Inconsistency",
            risk="Medium",
            requires_manual_review=False,
            explanation=(
                f"The contract is governed by the laws of {law.group(1)} but "
                f"disputes are assigned to the courts of {forum.group(1)}. This "
                "combination is possible yet unusual; verify that the choice of "
                "forum is intended and enforceable."
            ),
        )
    ]


@register_rule("CON-007")
def rule_nda_signed_late(doc):
    """NDA signing deferred while cooperation has already started."""
    late_nda = doc.search(
        r"nda[^.]{0,120}(?:will be|shall be)\s+signed\s+after|"
        r"(?:will be|shall be)\s+signed\s+after[^.]{0,80}cooperation"
    )
    confidentiality = doc.search(r"keep confidential|confidentiality obligations")
    if not (late_nda and confidentiality):
        return []
    return [
        finding_from_match(
            doc,
            late_nda,
            rule_id="CON-007",
            issue_type="Protection gap",
            risk="Medium",
            explanation=(
                "Confidentiality obligations apply from the start of the "
                "cooperation, but the separate NDA is only to be signed after "
                "the first month. Whether the interim protection is sufficient "
                "requires manual review."
            ),
        )
    ]


@register_rule("CON-008")
def rule_immediate_termination_for_deadline(doc):
    """Immediate termination as a remedy for any missed deadline."""
    trigger = doc.search(
        r"terminate\s+(?:this\s+agreement\s+)?immediately[^.]{0,120}deadline|"
        r"immediately\s+if[^.]{0,80}fails?\s+to\s+meet\s+any[^.]{0,40}deadline"
    )
    if not trigger:
        return []
    return [
        finding_from_match(
            doc,
            trigger,
            rule_id="CON-008",
            issue_type="Disproportionate remedy",
            risk="Medium",
            explanation=(
                "The Client may terminate immediately if the Service Provider "
                "fails to meet any project deadline, however minor, and without "
                "a cure period. Proportionality of this remedy and its "
                "interaction with the ordinary notice period require manual "
                "review."
            ),
        )
    ]


@register_rule("CON-009")
def rule_auto_renewal(doc):
    """Automatic renewal extends obligations beyond the estimated duration."""
    renewal = doc.search(r"automatically renew|auto[- ]renew|automatic renewal")
    if not renewal:
        return []
    return [
        finding_from_match(
            doc,
            renewal,
            rule_id="CON-009",
            issue_type="Auto-renewal",
            risk="Low",
            explanation=(
                "The Agreement renews automatically unless notice of "
                "non-renewal is given within a limited window. Combined with the "
                "estimated project duration this may extend obligations beyond "
                "what the Parties expect. Requires manual review."
            ),
        )
    ]


@register_rule("CON-010")
def rule_broad_non_solicit(doc):
    """Non-solicitation covering employees not involved in the project."""
    non_solicit = doc.search(r"non[- ]solicit|solicit any (?:employee|contractor)")
    broad = doc.search(r"regardless of whether[^.]{0,80}involved")
    if not (non_solicit and broad):
        return []
    return [
        finding_from_match(
            doc,
            broad,
            rule_id="CON-010",
            issue_type="Overly broad restriction",
            risk="Medium",
            explanation=(
                "The non-solicitation restriction extends to every employee or "
                "contractor of the Service Provider, including persons not "
                "involved in the Client's project, and survives termination for "
                "a long period. Its breadth and enforceability require manual "
                "review."
            ),
        )
    ]


@register_rule("CON-011")
def rule_payment_vs_suspension(doc):
    """Long payment terms vs a quick right to suspend services."""
    terms = doc.search(r"pay[^.]{0,80}within\s+(\d{1,3})\s+calendar days")
    suspend = doc.search(
        r"suspend[^.]{0,120}?after[^.]{0,40}?(\d{1,3})\s+business days"
    )
    if not (terms and suspend):
        return []
    return [
        finding_from_match(
            doc,
            suspend,
            rule_id="CON-011",
            issue_type="Asymmetric timelines",
            risk="Low",
            explanation=(
                f"Payment is due within {terms.group(1)} calendar days while "
                f"services may be suspended after only {suspend.group(1)} "
                "business days' notice. The asymmetry may be intended but "
                "requires manual review."
            ),
        )
    ]


@register_rule("CON-012")
def rule_expenses_borne_by_provider(doc):
    """All additional expenses (including licences) pushed to the provider."""
    expenses = doc.search(
        r"(?:expenses|costs)[^.]{0,160}?paid by the service provider"
    )
    if not expenses:
        return []
    return [
        finding_from_match(
            doc,
            expenses,
            rule_id="CON-012",
            issue_type="Commercial imbalance",
            risk="Low",
            explanation=(
                "All additional expenses, including third-party services and "
                "software licences, are borne by the Service Provider while the "
                "Client pays for all hours worked. Verify that this allocation "
                "of costs is intended. Requires manual review."
            ),
        )
    ]


_register_missing_section_rules()
