"""Core parsing and orchestration logic for the rule-based contract checker.

Only the Python standard library is used. This module knows nothing about
specific legal rules -- those live in rules.py and are injected via
check_contract().
"""
from __future__ import annotations

import re
from bisect import bisect_right
from dataclasses import dataclass

MAX_SNIPPET_WIDTH = 180

# Section heading like "## 3. Fees and Payment" or "3. Fees and Payment".
HEADING_RE = re.compile(
    r"^[ \t]*(?:#{1,6}[ \t]*)?(\d{1,2})\.[ \t]+([A-Z][^\n]{2,80})[ \t]*$",
    re.MULTILINE,
)
# Numbered clause like "3.4. If payment is delayed, ...".
CLAUSE_RE = re.compile(
    r"^[ \t]*(\d{1,2}\.\d{1,2})\.?[ \t]+(\S.*?)[ \t]*$",
    re.MULTILINE,
)

RISK_ORDER = {"High": 3, "Medium": 2, "Low": 1, "Info": 0}


class ContractFileError(Exception):
    """Raised when a contract file cannot be read or is not usable."""


@dataclass
class Finding:
    """One checker observation to be shown in the report."""

    clause: str
    snippet: str
    issue_type: str
    risk: str
    explanation: str
    rule_id: str = ""
    requires_manual_review: bool = True


class ContractDocument:
    """Parsed contract text with lookup helpers used by the rules."""

    def __init__(self, text: str, source_name: str = "<memory>"):
        if not text or not text.strip():
            raise ContractFileError("Contract text is empty.")
        self.text = text
        self.source_name = source_name
        self.sections = self._parse_sections()
        # Anchors are (offset, label) pairs sorted by offset. They let us map
        # any character position back to "Clause 3.4" / "Section 3 (...)".
        self._anchors.sort(key=lambda a: a[0])
        self._anchor_starts = [a[0] for a in self._anchors]

    # ---------- parsing ----------

    def _parse_sections(self):
        self._anchors = []
        sections = []
        headings = list(HEADING_RE.finditer(self.text))
        for i, heading in enumerate(headings):
            end = headings[i + 1].start() if i + 1 < len(headings) else len(self.text)
            body = self.text[heading.end():end]
            title = heading.group(2).strip()
            clauses = {}
            for clause in CLAUSE_RE.finditer(body):
                clauses[clause.group(1)] = clause.group(2)
                self._anchors.append(
                    (heading.end() + clause.start(), f"Clause {clause.group(1)}")
                )
            self._anchors.append(
                (heading.start(), f"Section {heading.group(1)} ({title})")
            )
            sections.append(
                {
                    "number": heading.group(1),
                    "title": title,
                    "body": body,
                    "clauses": clauses,
                }
            )
        return sections

    # ---------- lookup helpers ----------

    def locate(self, pos: int) -> str:
        """Return the most specific label ("Clause 3.4") for a position."""
        idx = bisect_right(self._anchor_starts, pos) - 1
        if idx < 0:
            return "Preamble"
        return self._anchors[idx][1]

    def snippet(self, pos: int, width: int = MAX_SNIPPET_WIDTH) -> str:
        """Return the (trimmed) source line containing the given position."""
        line_start = self.text.rfind("\n", 0, pos) + 1
        line_end = self.text.find("\n", pos)
        if line_end == -1:
            line_end = len(self.text)
        line = " ".join(self.text[line_start:line_end].split())
        if len(line) > width:
            line = line[: width - 1].rstrip() + "…"
        return line

    def search(self, pattern: str, flags: int = re.IGNORECASE):
        return re.search(pattern, self.text, flags)

    def search_all(self, pattern: str, flags: int = re.IGNORECASE):
        return list(re.finditer(pattern, self.text, flags))


def finding_from_match(
    doc: ContractDocument,
    match,
    *,
    rule_id: str,
    issue_type: str,
    risk: str,
    explanation: str,
    requires_manual_review: bool = True,
) -> Finding:
    """Build a Finding located at the given regex match."""
    return Finding(
        clause=doc.locate(match.start()),
        snippet=doc.snippet(match.start()),
        issue_type=issue_type,
        risk=risk,
        explanation=explanation,
        rule_id=rule_id,
        requires_manual_review=requires_manual_review,
    )


def load_contract(path: str) -> str:
    """Read the contract from a TXT file. The file is never modified."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except FileNotFoundError:
        raise ContractFileError(f"File not found: {path}") from None
    except IsADirectoryError:
        raise ContractFileError(f"Path is a directory, not a file: {path}") from None
    except OSError as exc:
        raise ContractFileError(f"Cannot read file: {exc}") from None

    text = None
    # Try common encodings; latin-1 always succeeds, so it is the last resort.
    for encoding in ("utf-8", "utf-8-sig", "cp1252"):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        text = raw.decode("latin-1")

    if "\x00" in text:
        raise ContractFileError("File looks binary, not a text contract.")
    if not text.strip():
        raise ContractFileError("Contract file is empty.")
    return text


def check_contract(text: str, rules, source_name: str = "<memory>"):
    """Run every rule against the document, isolating failures of single rules."""
    doc = ContractDocument(text, source_name=source_name)
    findings = []
    for rule in rules:
        rule_id = getattr(rule, "rule_id", getattr(rule, "__name__", "unknown"))
        try:
            findings.extend(rule(doc) or [])
        except Exception as exc:
            # A broken rule must not abort the whole check; surface it instead.
            findings.append(
                Finding(
                    clause="—",
                    snippet="-",
                    issue_type="Checker error",
                    risk="Info",
                    explanation=f'Rule "{rule_id}" failed ({exc}). Requires manual review.',
                    rule_id=rule_id,
                )
            )
    findings.sort(key=lambda f: -RISK_ORDER.get(f.risk, 0))
    return doc, findings
