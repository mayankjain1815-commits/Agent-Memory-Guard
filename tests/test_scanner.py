import json
from pathlib import Path

from agent_memory_guard.cli import _build_parser, cmd_scan
from agent_memory_guard.scanner import MemorySecurityScanner, Severity

_VULNERABLE_SOURCE = (
    "import pickle\n"
    "def load(data):\n"
    "    return pickle.loads(data)\n"
)


def test_default_include_pattern_scans_python_files(tmp_path: Path):
    target = tmp_path / "agent.py"
    target.write_text(
        "import pickle\n"
        "def load(data):\n"
        "    return pickle.loads(data)\n",
        encoding="utf-8",
    )

    result = MemorySecurityScanner(min_severity=Severity.LOW).scan_directory(tmp_path)

    assert result.files_scanned == 1
    assert any(f.rule_id == "AMG004" for f in result.findings)


def test_scan_directory_accepts_single_file_path(tmp_path: Path):
    target = tmp_path / "agent.py"
    target.write_text(_VULNERABLE_SOURCE, encoding="utf-8")

    result = MemorySecurityScanner(min_severity=Severity.LOW).scan_directory(target)

    assert result.files_scanned == 1
    assert any(f.rule_id == "AMG004" for f in result.findings)


def test_cli_scan_single_file_reports_findings(tmp_path: Path, capsys):
    target = tmp_path / "agent.py"
    target.write_text(_VULNERABLE_SOURCE, encoding="utf-8")

    args = _build_parser().parse_args(
        ["scan", str(target), "--format", "json", "--severity", "low", "--fail-on-findings"]
    )
    exit_code = cmd_scan(args)
    report = json.loads(capsys.readouterr().out)

    assert exit_code == 1
    assert report["summary"]["files_scanned"] == 1
    assert any(f["rule_id"] == "AMG004" for f in report["findings"])
