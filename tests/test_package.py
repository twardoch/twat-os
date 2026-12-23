# this_file: tests/test_package.py
"""Test suite for twat_os."""

import sys
from unittest.mock import patch

import pytest

import twat_os


def test_version() -> None:
    """Verify package exposes version."""
    assert twat_os.__version__


def test_public_exports_import() -> None:
    """Every public export listed in __all__ is importable from twat_os."""
    for name in twat_os.__all__:
        assert getattr(twat_os, name) is not None


@pytest.mark.parametrize("option", ["--unknown", "-p=demo", "--create=yes", "--help"])
def test_main_checks_options_before_dispatch(option: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["twat.os", "paths", "--config", "paths.toml", option])
    with patch("twat_os.paths.PathManager", side_effect=AssertionError("paths ran")):
        if option == "--help":
            twat_os.main()
        else:
            with pytest.raises(SystemExit) as exc:
                twat_os.main()
            assert exc.value.code == 2
