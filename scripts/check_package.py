"""Check an installed package. `release.py` runs this in fresh environments."""

import argparse
import importlib
import os
import pkgutil
import shutil
import subprocess
import sysconfig
import tempfile
from collections.abc import Callable
from importlib.metadata import distributions
from pathlib import Path

import phreeqpy
from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc

ROOT = Path(__file__).resolve().parents[1]


def check_files() -> None:
    """Check that exactly the files in Git are installed."""
    package = Path(phreeqpy.__file__).parent
    installed = {
        path.relative_to(package.parent).as_posix()
        for path in package.rglob("*")
        if path.is_file() and path.suffix != ".pyc"
    }
    command = ["git", "ls-files", "src"]
    result = subprocess.run(
        command, cwd=ROOT, capture_output=True, text=True, check=True
    )
    expected = {name.removeprefix("src/") for name in result.stdout.splitlines()}
    assert installed == expected, installed ^ expected


def check_command(exit_code: int) -> None:
    """Check that the installed command works and returns this exit code."""
    command = shutil.which("phreeqpy", path=sysconfig.get_path("scripts"))
    assert command, "the command phreeqpy is not installed"
    result = subprocess.run([command, "info"], capture_output=True, text=True)
    assert result.returncode == exit_code, result
    assert f"{phreeqpy.PACKAGE} {phreeqpy.__version__}" in result.stdout, result


def check_error(function: Callable[..., object], *args: str) -> None:
    """Check that the error message tells how to replace PhreeqPy-Slim."""
    try:
        function(*args)
    except (FileNotFoundError, ModuleNotFoundError) as err:
        assert "pip uninstall phreeqpy-slim" in str(err), err
    else:
        raise AssertionError(f"{function} {args} must fail")


def check_modules(with_phreeqcrm: bool) -> None:
    """Import all modules."""
    names = [m.name for m in pkgutil.walk_packages(phreeqpy.__path__, "phreeqpy.")]
    assert "phreeqpy.iphreeqc.phreeqc_dll" in names
    for name in names:
        if name == "phreeqpy.phreeqcrm" and not with_phreeqcrm:
            check_error(importlib.import_module, name)
        else:
            importlib.import_module(name)


def main() -> None:
    """Run all checks."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=["phreeqpy", "phreeqpy-slim"])
    parser.add_argument("version")
    parser.add_argument("--with-library", action="store_true")
    arguments = parser.parse_args()
    slim = arguments.name == "phreeqpy-slim"
    has_library = arguments.with_library or not slim

    assert arguments.name == phreeqpy.PACKAGE
    assert arguments.version == phreeqpy.__version__
    check_files()
    if not has_library:
        installed = {distribution.name for distribution in distributions()}
        assert installed - {"pip", "setuptools", "wheel"} == {"phreeqpy-slim"}

    # Ignore the settings of the user, to test the default library.
    os.environ.pop("PHREEQPY_DLL_PATH", None)
    os.environ.pop("PHREEQPY_DATABASE_PATH", None)
    with tempfile.TemporaryDirectory() as home:
        os.environ["HOME"] = os.environ["USERPROFILE"] = home
        check_command(0 if has_library else 1)
        if has_library:
            IPhreeqc(auto_load_database=True).run_string("SOLUTION 1\nEND")
        else:
            check_error(IPhreeqc)
        check_modules(with_phreeqcrm=not slim)
    print(f"{arguments.name} {arguments.version} works")


if __name__ == "__main__":
    main()
