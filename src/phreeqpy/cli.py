"""The command `phreeqpy`."""

import argparse
import io
import json
import platform
import sys
from collections.abc import Callable
from pathlib import Path

import phreeqpy
from phreeqpy.config import config_path
from phreeqpy.databases import find_database
from phreeqpy.iphreeqc.collection import (
    CollectionError,
    download_library,
    get_platform,
    list_libraries,
)
from phreeqpy.iphreeqc.library import find_library


def _toml_string(text: str) -> str:
    """Return a TOML string, if possible one with single backslashes."""
    return json.dumps(text, ensure_ascii=False) if "'" in text else f"'{text}'"


def _list() -> int:
    """Print the libraries for this platform."""
    name = get_platform()
    libraries = list_libraries(name)
    if not libraries:
        print(f"The library collection has no library for {name}.")
        return 0
    print(f"IPhreeqc libraries for {name}:")
    for library in libraries:
        newest = "  (newest)" if library is libraries[-1] else ""
        print(f"  {library.version:<8} {library.size / 1e6:5.1f} MB{newest}")
    return 0


def _download(version: str | None) -> int:
    """Download a library and print how to use it."""
    path = download_library(get_platform(), version)
    print(f"""{path}

Use this library in one of these ways:

* In Python: IPhreeqc(dll_path={str(path)!r})
* Set the environment variable PHREEQPY_DLL_PATH to this path.
* For all programs, write this into {config_path()}:

[iphreeqc]
dll_path = {_toml_string(str(path))}""")
    # The path ends with <version>/<platform>/<file name>.
    if tuple(int(part) for part in path.parts[-3].split(".")) < (3, 8):
        print("""
# This version cannot read some of the included databases, such as phreeqc.dat.
# wateq4f.dat works, or use the databases that belong to this version.""")
    return 0


def _print_found(label: str, find: Callable[[], tuple[Path, str]]) -> bool:
    """Print a path and where it was set, or why there is none."""
    try:
        path, source = find()
    except (OSError, ValueError) as err:
        print(f"{label:<10} none: {err}")
        return False
    print(f"{label:<10} {path} (from: {source})")
    return True


def _info() -> int:
    """Print which library and database would be used, and why."""
    try:
        path = config_path()
        settings = f"{path}{'' if path.is_file() else ' (does not exist)'}"
    except RuntimeError as err:
        settings = f"none: {err}"
    print(f"{'Package:':<10} {phreeqpy.PACKAGE} {phreeqpy.__version__}")
    print(f"{'Python:':<10} {platform.python_version()} ({sys.executable})")
    print(f"{'Platform:':<10} {get_platform()}")
    print(f"{'Settings:':<10} {settings}")
    found = [
        _print_found("Library:", find_library),
        _print_found("Database:", find_database),
    ]
    return 0 if all(found) else 1


def _create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="phreeqpy", description="Find and download IPhreeqc libraries."
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"{phreeqpy.PACKAGE} {phreeqpy.__version__}",
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    commands.add_parser("list", help="show the libraries that can be downloaded")
    download = commands.add_parser(
        "download", help="download a library, without changing any settings"
    )
    download.add_argument(
        "version", nargs="?", metavar="VERSION", help="default: the newest version"
    )
    commands.add_parser("info", help="show which library and database are used")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the command and return the exit code."""
    for stream in (sys.stdout, sys.stderr):
        # Paths can contain characters that a Windows console cannot show.
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors="backslashreplace")
    parser = _create_parser()
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == "list":
            return _list()
        if arguments.command == "download":
            return _download(arguments.version)
        if arguments.command == "info":
            return _info()
    except CollectionError as err:
        print(f"phreeqpy: error: {err}", file=sys.stderr)
        return 1
    parser.print_help(sys.stderr)
    return 2
