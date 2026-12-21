#!/usr/bin/env python3
"""Fail if JaCoCo's overall LINE coverage is below the GitHub threshold."""
import os
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation
from pathlib import Path


def main():
    report = Path("target/site/jacoco/jacoco.xml")
    raw = os.environ.get("MIN_JUNIT_COVERAGE", "")
    try:
        minimum = Decimal(raw)
        if not minimum.is_finite() or not (Decimal(0) <= minimum <= Decimal(100)):
            raise ValueError("out of range")
    except (InvalidOperation, ValueError):
        print("ERROR: Set MIN_JUNIT_COVERAGE to a number between 0 and 100.")
        return 1
    if not report.is_file():
        print(f"ERROR: JaCoCo XML report not found: {report}")
        return 1
    try:
        root = ET.parse(report).getroot()
        counters = [c for c in root.findall("counter") if c.get("type") == "LINE"]
        if len(counters) != 1:
            raise ValueError("Expected one overall LINE counter")
        missed = int(counters[0].attrib["missed"])
        covered = int(counters[0].attrib["covered"])
        if missed < 0 or covered < 0 or missed + covered == 0:
            raise ValueError("Invalid or empty line coverage")
    except (ET.ParseError, OSError, KeyError, ValueError) as error:
        print(f"ERROR: Invalid coverage report: {error}")
        return 1
    actual = Decimal(100) * Decimal(covered) / Decimal(missed + covered)
    passed = actual >= minimum
    result = f"Core coverage: {actual:.2f}% | Required: {minimum}% | {'PASS' if passed else 'FAIL'}"
    print(result)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as output:
            output.write(f"### JUnit coverage check\n\n{result}\n")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
