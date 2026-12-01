#!/usr/bin/env python
"""Set up this exercise's Python environment with uv, check it, and start TextTest, on Windows, macOS or Linux.

Run it from anywhere:

    python build_and_run.py                  # run the tests
    python build_and_run.py -t <test name>   # any further arguments go to TextTest, e.g. to run one test
    python build_and_run.py --mssql          # Windows only: test with SQL Server LocalDB instead of SQLite

It needs uv on PATH. TextTest runs through uvx, so nothing else needs installing first. The test rig runs
in this folder's uv environment (see "interpreter" in test/config.csync), which is where dbtext and the
program's own dependencies are installed. By default the databases are SQLite files, so no database
server is needed.

With --mssql, TextTest runs with "-v mssql", so the test rig uses SQL Server (see
test/environment.csync.mssql). That needs the Microsoft ODBC Driver for SQL Server, and either
SQL Server Express LocalDB or a SQL Server instance on this machine, such as SQL Server Express. The
test rig uses the instance named by the environment variable TUTORIAL_MSSQL_SERVER if it is set,
otherwise LocalDB if it is installed, otherwise a local instance called SQLEXPRESS if there is one.

This is the TextTest console: when a test fails it asks whether to view the differences or approve
them. The exit code is TextTest's: 0 when every test passed.
"""

import os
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

MSSQL_FLAG = "--mssql"
MSSQL_SERVER_VARIABLE = "TUTORIAL_MSSQL_SERVER"
MSSQL_HELP = f"""To use SQL Server, install these, then try again:
  - SQL Server Express LocalDB, or SQL Server Express: run the SQL Server Express installer from
    https://www.microsoft.com/sql-server/sql-server-downloads. For LocalDB, choose "Download Media" > "LocalDB".
  - Microsoft ODBC Driver for SQL Server, e.g.: winget install Microsoft.msodbcsql.18
To use another SQL Server instance, set {MSSQL_SERVER_VARIABLE} to its name, e.g. .\\SQLEXPRESS"""


def check_required_tools(tools: list[str]) -> None:
    missing = [tool for tool in tools if shutil.which(tool) is None]
    if missing:
        sys.exit(
            f"Not found on PATH: {', '.join(missing)}. Please install and try again."
            + ("\nTo install uv, see https://docs.astral.sh/uv/getting-started/installation/" if "uv" in missing else "")
        )


def has_local_sqlexpress() -> bool:
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Microsoft SQL Server\Instance Names\SQL") as key:
            winreg.QueryValueEx(key, "SQLEXPRESS")
            return True
    except OSError:
        return False


def choose_mssql_server() -> None:
    """Tell the test rig which SQL Server to use, through the environment that TextTest passes on to it"""
    if os.getenv(MSSQL_SERVER_VARIABLE):
        print(f"Using SQL Server instance {os.environ[MSSQL_SERVER_VARIABLE]} (from {MSSQL_SERVER_VARIABLE})")
    elif shutil.which("SqlLocalDB"):
        print("Using SQL Server LocalDB")
    elif has_local_sqlexpress():
        os.environ[MSSQL_SERVER_VARIABLE] = r".\SQLEXPRESS"
        print(r"Using SQL Server instance .\SQLEXPRESS")
    else:
        sys.exit("Neither SQL Server LocalDB nor a local SQLEXPRESS instance was found.\n" + MSSQL_HELP)


def run(command: list[str]) -> int:
    print("$", " ".join(command), flush=True)
    return subprocess.run(command, check=False, cwd=EXERCISE_DIR).returncode


def check_environment(modules: list[str]) -> bool:
    imports = "import " + ", ".join(modules)
    if run(["uv", "run", "--quiet", "python", "-c", imports]) != 0:
        print(f"The uv environment in {EXERCISE_DIR} can't do '{imports}'.", file=sys.stderr)
        return False
    return True


def check_mssql_driver() -> bool:
    check = "import sys, pyodbc; sys.exit(not any(d.startswith(('ODBC Driver', 'SQL Server')) for d in pyodbc.drivers()))"
    if run(["uv", "run", "--quiet", "python", "-c", check]) != 0:
        print("No ODBC driver for SQL Server found.\n" + MSSQL_HELP, file=sys.stderr)
        return False
    return True


def main() -> int:
    args = sys.argv[1:]
    use_mssql = MSSQL_FLAG in args
    tools, modules, texttest_args = REQUIRED_TOOLS, REQUIRED_MODULES, []
    if use_mssql:
        if sys.platform != "win32":
            sys.exit("SQL Server LocalDB only runs on Windows. Run without --mssql to use SQLite.")
        args.remove(MSSQL_FLAG)
        choose_mssql_server()
        modules, texttest_args = [*modules, "pyodbc"], ["-v", "mssql"]

    check_required_tools(tools)
    if run(["uv", "sync", "--quiet"]) != 0 or not check_environment(modules):
        return 1
    if use_mssql and not check_mssql_driver():
        return 1
    return run([*TEXTTEST, "-d", str(TEST_DIR), "-a", APP, "-con", *texttest_args, *args])


if __name__ == "__main__":
    sys.exit(main())
