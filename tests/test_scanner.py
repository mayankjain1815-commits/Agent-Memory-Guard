from pathlib import Path

from agent_memory_guard.scanner import MemorySecurityScanner, Severity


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
