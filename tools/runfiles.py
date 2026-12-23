"""Locate Bazel runfiles."""

from __future__ import annotations

from pathlib import Path

from python.runfiles import runfiles


def locate(location: str) -> Path:
    """Locate a runfile from its `$(rlocationpath)`."""
    locator = runfiles.Runfiles.Create()
    if locator is None:
        raise RuntimeError("Bazel runfiles are unavailable")
    path = locator.Rlocation(location)
    if path is None:
        raise FileNotFoundError(location)
    return Path(path)
