"""Behavior without other packages, as in PhreeqPy-Slim."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

import phreeqpy

SOURCE = Path(phreeqpy.__file__).parents[1]


@pytest.fixture
def slim(tmp_path):
    """Return a function that runs Python with only `phreeqpy-slim` installed."""
    packages = tmp_path / "packages"
    metadata = packages / "phreeqpy_slim-9.9.dist-info" / "METADATA"
    metadata.parent.mkdir(parents=True)
    metadata.write_text("Metadata-Version: 2.4\nName: phreeqpy-slim\nVersion: 9.9\n")

    def run(*arguments):
        # Without site-packages because of `-S`
        path = os.pathsep.join([str(SOURCE), str(packages)])
        return subprocess.run(
            [sys.executable, "-S", *arguments],
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": path},
        )

    run.packages = packages
    return run


def last_line(result):
    assert result.returncode == 1
    return result.stderr.strip().splitlines()[-1]


def test_package_name():
    assert phreeqpy.PACKAGE == "phreeqpy"


def test_version_in_slim(slim):
    result = slim("-c", "import phreeqpy as p; print(p.PACKAGE, p.__version__)")
    assert result.stdout.split() == ["phreeqpy-slim", "9.9"]
    assert slim("-m", "phreeqpy", "--version").stdout.split() == [
        "phreeqpy-slim",
        "9.9",
    ]


def test_info_in_slim(slim):
    result = slim("-m", "phreeqpy", "info")
    assert result.returncode == 1
    assert "phreeqpy-slim" in result.stdout
    assert "phreeqpy download" in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("missing", ["phreeqcrm", "pandas"])
def test_phreeqcrm_without_dependencies(slim, missing):
    if missing == "pandas":
        (slim.packages / "phreeqcrm.py").touch()
    message = last_line(slim("-c", "import phreeqpy.phreeqcrm"))
    assert message.startswith("ModuleNotFoundError")
    assert f"`{missing}`" in message
    assert message.index("pip uninstall phreeqpy-slim") < message.index(
        "pip install phreeqpy`"
    )


def test_no_library_in_slim(slim):
    code = "from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc; IPhreeqc()"
    message = last_line(slim("-c", code))
    assert message.startswith("FileNotFoundError")
    for text in (
        "phreeqpy download",
        "dll_path",
        "PHREEQPY_DLL_PATH",
        "~/.phreeqpy/phreeqpy.toml",
    ):
        assert text in message
    assert message.index("pip uninstall phreeqpy-slim") < message.index(
        "pip install phreeqpy`"
    )


def test_com_without_pywin32(slim):
    code = "from phreeqpy.iphreeqc.phreeqc_com import IPhreeqc; IPhreeqc()"
    message = last_line(slim("-c", code))
    assert message.startswith("ModuleNotFoundError")
    assert "`pywin32`" in message
