# this_file: tests/test_cli.py
"""CLI tests for twat-os entry points."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from twat_os.__main__ import cmd_paths


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "twat_os", *args],
        check=False,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize("command", [(), ("paths",), ("info",), ("clipboard",), ("open",), ("version",)])
def test_help_exits_zero(command: tuple[str, ...]) -> None:
    result = _run(*command, "--help")
    assert result.returncode == 0, result.stderr
    assert "twat-os" in result.stdout


def test_version_subcommand():
    """twat-os version should print a semver string."""
    result = _run("version")
    assert result.returncode == 0, result.stderr
    out = result.stdout.strip()
    assert out, "Expected version string"
    parts = out.split(".")
    assert len(parts) >= 2, f"Unexpected version format: {out!r}"


@pytest.mark.parametrize("config", ["2024_01", "paths.toml"])
def test_paths_script_preserves_text_and_disables_creation(
    config: str,
    tmp_path: Path,
    sample_config_content: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    Path(config).write_text(sample_config_content.replace("/tmp/", "local/"))
    monkeypatch.setattr(sys, "argv", ["twat-os-paths", "--config", config, "--create=false"])
    cmd_paths()
    assert "test_cache" in capsys.readouterr().out
    assert not Path("local").exists()


@pytest.mark.parametrize("args", [("paths", "--create=False"), ("info",)])
def test_path_output(args: tuple[str, ...]) -> None:
    result = _run(*args)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip(), "Expected path output"
