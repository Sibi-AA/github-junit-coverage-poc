#!/usr/bin/env python3

import os
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation
from pathlib import Path

REPORT_PATH = Path("target/site/jacoco/jacoco.xml")


def get_coverage(root, coverage_type):
    counters = [
        counter
        for counter in root.findall("counter")
        if counter.get("type") == coverage_type
    ]

    if len(counters) != 1:
        raise ValueError(f"Missing or duplicate {coverage_type} counter")

    missed = int(counters[0].get("missed"))
    covered = int(counters[0].get("covered"))

    if missed < 0 or covered < 0:
        raise ValueError(f"Invalid {coverage_type} counter")

    total = missed + covered

    if total == 0:
        return None

    return Decimal(covered) * 100 / Decimal(total)


def main():
    try:
        threshold = Decimal(os.environ.get("MIN_JUNIT_COVERAGE", ""))

        if not threshold.is_finite() or not (0 <= threshold <= 100):
            raise ValueError("Threshold must be between 0 and 100")

        if not REPORT_PATH.is_file():
            raise FileNotFoundError(f"Report not found: {REPORT_PATH}")

        root = ET.parse(REPORT_PATH).getroot()

        line_coverage = get_coverage(root, "LINE")
        instruction_coverage = get_coverage(root, "INSTRUCTION")
        branch_coverage = get_coverage(root, "BRANCH")

        if line_coverage is None:
            raise ValueError("No measurable Java lines found")

        passed = line_coverage >= threshold

        def format_coverage(value):
            return f"{value:.2f}%" if value is not None else "N/A"

        result = "PASSED" if passed else "FAILED"

        summary = f"""## JUnit Coverage Report

| Metric | Coverage |
|---|---:|
| Line Coverage | {format_coverage(line_coverage)} |
| Instruction Coverage | {format_coverage(instruction_coverage)} |
| Branch Coverage | {format_coverage(branch_coverage)} |

**Required Line Coverage:** {threshold}%

**Result:** {"✅ PASSED" if passed else "❌ FAILED"}
"""

        print(summary)

        summary_path = os.environ.get("GITHUB_STEP_SUMMARY")

        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as file:
                file.write(summary)

        return 0 if passed else 1

    except (ValueError, InvalidOperation, OSError, ET.ParseError) as error:
        print(f"Coverage validation error: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())