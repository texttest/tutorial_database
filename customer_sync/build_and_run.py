#!/usr/bin/env python
"""Set up this exercise's Python environment with uv, check it, and start TextTest, on Windows, macOS or Linux.

Run it from anywhere:

    python build_and_run.py                  # run the tests
    python build_and_run.py -t <test name>   # any further arguments go to TextTest, e.g. to run one test

It needs uv on PATH. TextTest runs through uvx, so nothing else needs installing first. The test rig runs
in this folder's uv environment (see "interpreter" in test/config.csync), which is where dbtext and the
program's own dependencies are installed. The databases are SQLite files, so no database server is needed.

This is the TextTest console: when a test fails it asks whether to view the differences or approve
them. The exit code is TextTest's: 0 when every test passed.
"""

import shutil
import subprocess
import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
TEST_DIR = EXERCISE_DIR / "test"
APP = "csync"
REQUIRED_TOOLS = ["uv"]
# The test rig must be able to import these
REQUIRED_MODULES = ["dbtext", "dataclasses_json"]
TEXTTEST = ["uvx", "--from", "texttest", "texttestc"]


def check_required_tools() -> None:
    missing = [tool for tool in REQUIRED_TOOLS if shutil.which(tool) is None]
    if missing:
        sys.exit(
            f"Not found on PATH: {', '.join(missing)}. Please install and try again."
            + ("\nTo install uv, see https://docs.astral.sh/uv/getting-started/installation/" if "uv" in missing else "")
        )


def run(command: list[str]) -> int:
    print("$", " ".join(command), flush=True)
    return subprocess.run(command, check=False, cwd=EXERCISE_DIR).returncode


def check_environment() -> bool:
    imports = "import " + ", ".join(REQUIRED_MODULES)
    if run(["uv", "run", "--quiet", "python", "-c", imports]) != 0:
        print(f"The uv environment in {EXERCISE_DIR} can't do '{imports}'.", file=sys.stderr)
        return False
    return True


def main() -> int:
    check_required_tools()
    if run(["uv", "sync", "--quiet"]) != 0 or not check_environment():
        return 1
    return run([*TEXTTEST, "-d", str(TEST_DIR), "-a", APP, "-con", *sys.argv[1:]])


if __name__ == "__main__":
    sys.exit(main())
