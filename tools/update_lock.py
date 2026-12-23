"""Regenerate uv.lock from pyproject.toml."""

from __future__ import annotations

import os
import subprocess
import sys

from tools import runfiles


def main() -> None:
    """Run `uv lock` in the workspace."""
    uv = runfiles.locate(sys.argv[1])
    result = subprocess.run(  # noqa: S603
        [uv, "lock"],
        cwd=os.environ["BUILD_WORKSPACE_DIRECTORY"],
        check=False,
    )
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
