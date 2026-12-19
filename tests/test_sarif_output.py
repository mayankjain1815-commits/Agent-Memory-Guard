import json

from scanner.sarif_output import write_sarif


def test_write_sarif_uses_sarif_levels_and_valid_columns(tmp_path):
    out = tmp_path / "results.sarif"
    results = [
        {
            "rule_id": "AMG-002",
            "message": "Hardcoded secret or credential found in source code",
            "severity": "high",
            "file": "app.py",
            "line": 7,
            "column": 0,
        },
        {
            "rule_id": "AMG-003",
            "message": "Policy file referenced but policies/ directory not found",
            "severity": "medium",
            "file": "config.py",
            "line": 1,
            "column": 0,
        },
    ]

    write_sarif(results, str(out))

    sarif = json.loads(out.read_text())
    result_levels = [r["level"] for r in sarif["runs"][0]["results"]]
    rule_levels = [
        r["defaultConfiguration"]["level"]
        for r in sarif["runs"][0]["tool"]["driver"]["rules"]
    ]
    columns = [
        r["locations"][0]["physicalLocation"]["region"]["startColumn"]
        for r in sarif["runs"][0]["results"]
    ]

    assert result_levels == ["error", "warning"]
    assert rule_levels == ["error", "warning"]
    assert columns == [1, 1]
