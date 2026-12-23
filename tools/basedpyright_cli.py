"""Run the bundled basedpyright CLI."""

from __future__ import annotations

import runpy


def main() -> None:
    """Execute basedpyright as a module."""
    _ = runpy.run_module("basedpyright", run_name="__main__")


if __name__ == "__main__":
    main()
