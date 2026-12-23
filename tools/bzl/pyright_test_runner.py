"""Run basedpyright type-checking on a Bazel package within a Bazel test."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tools import runfiles

if TYPE_CHECKING:
    from collections.abc import Iterable


def _write_config(
    pyproject: Path,
    import_paths: Iterable[str],
    sources: Iterable[str],
    directory: Path,
) -> Path:
    """Write a config that checks sources, extends pyproject, and imports from import_paths."""
    site_packages = directory / "venv" / "lib" / "site-packages"
    site_packages.mkdir(parents=True)
    _ = (site_packages / "import_paths.pth").write_text(
        "".join(f"{path}\n" for path in import_paths),
        encoding="utf-8",
        newline="\n",
    )
    config = directory / "pyrightconfig.json"
    extra_paths = [str(pyproject.parent)]
    _ = config.write_text(
        json.dumps(
            {
                "extends": str(pyproject),
                "include": [str(Path(source).absolute()) for source in sources],
                "extraPaths": extra_paths,
                "venvPath": str(directory),
                "venv": "venv",
            }
        ),
        encoding="utf-8",
        newline="\n",
    )
    return config


def main() -> None:
    """Run basedpyright on the given arguments."""
    sources = runfiles.locate(sys.argv[3]).read_text(encoding="utf-8").splitlines()
    config = _write_config(
        runfiles.locate(sys.argv[2]),
        sys.path[1:],
        sources,
        Path(os.environ["TEST_TMPDIR"]),
    )
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    command = [
        str(runfiles.locate(sys.argv[1])),
        "--project",
        str(config),
        "--pythonversion",
        version,
        *sys.argv[4:],
    ]
    sys.exit(subprocess.run(command, check=False).returncode)  # noqa: S603


if __name__ == "__main__":
    main()
