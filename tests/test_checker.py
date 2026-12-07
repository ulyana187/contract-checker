import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from checker import (
    ContractDocument,
    ContractFileError,
    check_contract,
    load_contract,
)
from report import build_report
from rules import load_rules

MINI_CONTRACT = """\
## 1. Subject of the Agreement

1.1. The Provider shall deliver software.

## 2. Fees and Payment

2.1. Invoices are issued monthly.
"""

MINI_TM_AND_DEADLINE = """\
## 1. Services

1.1. Services are provided on a Time & Material basis.

## 2. Deadlines

2.1. The Provider guarantees completion of the entire project within three months.
"""

MINI_NO_TERMINATION = """\
## 1. Services

1.1. The Provider shall deliver software.
"""


class LoadContractTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)

    def path(self, name, data):
        path = os.path.join(self.tmpdir.name, name)
        mode = "wb" if isinstance(data, bytes) else "w"
        with open(path, mode, **({} if mode == "wb" else {"encoding": "utf-8"})) as fh:
            fh.write(data)
        return path

    def test_file_not_found(self):
        with self.assertRaises(ContractFileError):
            load_contract(os.path.join(self.tmpdir.name, "missing.txt"))

    def test_empty_file_rejected(self):
        with self.assertRaises(ContractFileError) as ctx:
            load_contract(self.path("empty.txt", ""))
        self.assertIn("empty", str(ctx.exception).lower())

    def test_binary_file_rejected(self):
        with self.assertRaises(ContractFileError):
            load_contract(self.path("blob.bin", b"PK\x00\x03binary"))

    def test_file_not_modified(self):
        path = self.path("contract.txt", MINI_TM_AND_DEADLINE)
        with open(path, "rb") as fh:
            before = fh.read()
        text = load_contract(path)
        check_contract(text, load_rules(), source_name=path)
        with open(path, "rb") as fh:
            after = fh.read()
        self.assertEqual(before, after)


class ParsingTests(unittest.TestCase):
    def test_sections_and_clauses_parsed(self):
        doc = ContractDocument(MINI_TM_AND_DEADLINE)
        self.assertEqual([s["title"] for s in doc.sections], ["Services", "Deadlines"])
        self.assertIn("1.1", doc.sections[0]["clauses"])

    def test_locate_maps_position_to_clause(self):
        doc = ContractDocument(MINI_TM_AND_DEADLINE)
        match = doc.search(r"guarantees completion")
        self.assertEqual(doc.locate(match.start()), "Clause 2.1")


class RuleTests(unittest.TestCase):
    def test_tnm_vs_deadline_conflict_detected(self):
        _, findings = check_contract(MINI_TM_AND_DEADLINE, load_rules())
        self.assertTrue(any(f.rule_id == "CON-001" and f.risk == "High" for f in findings))

    def test_missing_section_detected(self):
        _, findings = check_contract(MINI_NO_TERMINATION, load_rules())
        missing = [f for f in findings if f.issue_type == "Missing section"]
        self.assertTrue(any("Termination" in f.explanation for f in missing))

    def test_clean_contract_has_no_contradictions(self):
        _, findings = check_contract(MINI_CONTRACT, load_rules())
        self.assertFalse(any(f.issue_type == "Contradiction" for f in findings))

    def test_findings_sorted_by_risk(self):
        _, findings = check_contract(MINI_TM_AND_DEADLINE, load_rules())
        order = {"High": 3, "Medium": 2, "Low": 1, "Info": 0}
        risks = [order[f.risk] for f in findings]
        self.assertEqual(risks, sorted(risks, reverse=True))

    def test_uncertain_findings_marked_for_manual_review(self):
        _, findings = check_contract(MINI_CONTRACT, load_rules())
        for f in findings:
            if f.issue_type not in ("Contradiction", "Inconsistency"):
                self.assertTrue(
                    f.requires_manual_review,
                    f"{f.rule_id} must be marked as requiring manual review",
                )


class ReportTests(unittest.TestCase):
    def test_report_contains_required_fields(self):
        doc, findings = check_contract(MINI_TM_AND_DEADLINE, load_rules())
        report = build_report(doc, findings, source_path="mini.txt")
        for marker in (
            "# Contract Pre-Check Report",
            "Clause / section",
            "Fragment",
            "Problem type",
            "Risk level",
            "Requires manual review",
            "Disclaimer",
        ):
            self.assertIn(marker, report)


if __name__ == "__main__":
    unittest.main()
