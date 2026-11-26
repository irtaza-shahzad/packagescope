"""Phase 6 JSON schemas mirror the scan and comparison data contracts."""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "reports"


@pytest.mark.parametrize("kind", ("report", "comparison"))
def test_fixture_reports_validate_and_missing_required_field_fails(kind: str) -> None:
    """T-P6-01"""
    schema = json.loads((ROOT / "schemas" / f"{kind}.schema.json").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)
    fixtures = sorted(FIXTURES.glob(f"*.{kind}.json"))
    assert fixtures
    for path in fixtures:
        report = json.loads(path.read_text(encoding="utf-8"))
        validator.validate(report)
        missing = dict(report)
        del missing["verdict" if kind == "report" else "comparison_status"]
        with pytest.raises(jsonschema.ValidationError):
            validator.validate(missing)


def test_incomplete_report_cannot_validate_as_no_violations() -> None:
    """T-P6-01: schema keeps the central no-false-clean invariant."""
    schema = json.loads((ROOT / "schemas" / "report.schema.json").read_text(encoding="utf-8"))
    report = json.loads(
        (FIXTURES / "S4-datefmt-demo-1.3.0.report.json").read_text(encoding="utf-8")
    )
    report["verdict"] = "NO_VIOLATIONS_OBSERVED"
    report["exit_code"] = 0
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(report, schema)
