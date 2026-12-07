#!/usr/bin/env python3
"""CLI entry point for the rule-based contract pre-check.

Usage:
    python run_checker.py contract.txt            # report to stdout
    python run_checker.py contract.txt -o out.md  # report to a file

Exit codes: 0 = no High-risk findings, 1 = High-risk findings present,
2 = usage or file error.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from checker import ContractFileError, check_contract, load_contract
from report import build_report
from rules import load_rules

EXIT_OK = 0
EXIT_HIGH_RISK = 1
EXIT_ERROR = 2


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Rule-based pre-check of IT service contracts. "
            "This is NOT a legal opinion."
        )
    )
    parser.add_argument("contract", help="path to the contract TXT file")
    parser.add_argument(
        "-o", "--output", help="write the Markdown report to this file"
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        text = load_contract(args.contract)
    except ContractFileError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_ERROR

    doc, findings = check_contract(text, load_rules(), source_name=args.contract)
    report = build_report(doc, findings, source_path=args.contract)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as fh:
                fh.write(report)
        except OSError as exc:
            print(f"Error: cannot write report: {exc}", file=sys.stderr)
            return EXIT_ERROR
        print(f"Report written to {args.output}")
    else:
        print(report)

    if any(f.risk == "High" for f in findings):
        return EXIT_HIGH_RISK
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
