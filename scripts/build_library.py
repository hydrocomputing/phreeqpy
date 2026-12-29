# /// script
# requires-python = ">=3.13"
# dependencies = ["cmake>=4.2", "ninja"]
# ///
"""Build the IPhreeqc library of a version for the platform this runs on.

Usage: uv run scripts/build_library.py VERSION
"""

import argparse
import hashlib
import io
import os
import platform
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "build" / "libraries"

SOURCE_URL = "https://github.com/phreeqc-dev/iphreeqc/releases/download"
# Version: name of the release and SHA-256 sum of its source archive
SOURCES = {
    "3.8.6": (
        "3.8.6-17100",
        "f5babcc9fb0c252e0c432786bbe9c265f02ca32791b096106f360cf1df1d9d94",
    ),
    "3.9.0": (
        "3.9.0-17591",
        "d1878aa8dad2bbba0971fbbeb630be140bbfd908d572b91115427a5f91c1f809",
    ),
}

CMAKE_OPTIONS = [
    "-DCMAKE_BUILD_TYPE=Release",
    "-DBUILD_SHARED_LIBS=ON",
    "-DBUILD_TESTING=OFF",
    "-DIPHREEQC_ENABLE_MODULE=OFF",
]


class BuildError(Exception):
    """A library cannot be built or does not work."""


def run(*args: str | Path, **variables: str) -> None:
    """Run a command with additional environment variables.

    Raises `BuildError` if it fails.
    """
    command = " ".join(str(arg) for arg in args)
    print(f"\n==> {command}", flush=True)
    if subprocess.run(args, cwd=ROOT, env=os.environ | variables).returncode:
        raise BuildError(f"failed: {command}")


def download_source(version: str) -> bytes:
    """Return the source archive of a version after checking its SHA-256 sum."""
    if version not in SOURCES:
        known = ", ".join(SOURCES)
        raise BuildError(f"unknown version {version}, known versions: {known}")
    release, expected = SOURCES[version]
    url = f"{SOURCE_URL}/v{version}/iphreeqc-{release}.tar.gz"
    try:
        with urlopen(url, timeout=60) as response:
            content = response.read()
    except OSError as err:
        raise BuildError(f"cannot download {url}: {err}") from err
    digest = hashlib.sha256(content).hexdigest()
    if digest != expected:
        raise BuildError(f"{url} has the SHA-256 sum {digest}, expected {expected}")
    return content


def library_name(version: str) -> str:
    """Return the file name of a library in the library collection."""
    if sys.platform == "win32":
        return f"IPhreeqc-{version}.dll"
    suffix = "dylib" if sys.platform == "darwin" else "so"
    return f"libiphreeqc-{version}.{suffix}"


def build(version: str, directory: Path) -> Path:
    """Compile a version in a directory and return the path of the library."""
    with tarfile.open(fileobj=io.BytesIO(download_source(version))) as archive:
        archive.extractall(directory, filter="data")
    source = directory / f"iphreeqc-{SOURCES[version][0]}"
    target = directory / "build"
    if sys.platform == "win32":
        # The default generator finds Visual Studio. The library must not need the
        # Visual C++ runtime, which is not part of Windows.
        options = ["-DIPHREEQC_STATIC_RUNTIME=ON"]
        library = target / "Release" / "IPhreeqc.dll"
    elif sys.platform == "darwin":
        options = [
            *("-G", "Ninja", "-DCMAKE_OSX_DEPLOYMENT_TARGET=11.0"),
            # Python for Intel processors also runs on ARM. The tests use this Python.
            f"-DCMAKE_OSX_ARCHITECTURES={platform.machine()}",
        ]
        library = target / "libIPhreeqc.dylib"
    else:
        # Without debug symbols, which would make it many times larger
        options = ["-G", "Ninja", "-DCMAKE_SHARED_LINKER_FLAGS=-s"]
        library = target / "libIPhreeqc.so"
    run("cmake", "-S", source, "-B", target, *CMAKE_OPTIONS, *options)
    run(
        *("cmake", "--build", target, "--config", "Release"),
        *("--target", "IPhreeqc", "--parallel"),
    )
    return library.resolve(strict=True)


def make_archive(library: Path, version: str) -> Path:
    """Put a library into a zip file for the library collection."""
    name = library_name(version)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = (OUTPUT / name).with_suffix(".zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(library, name)
    return path


def test_archive(path: Path, version: str) -> None:
    """Run the tests of PhreeqPy with the library in a zip file.

    Raises `BuildError` if they fail. Without passed tests, the zip file is deleted.
    """
    try:
        with tempfile.TemporaryDirectory() as name:
            directory = Path(name).resolve()
            with zipfile.ZipFile(path) as archive:
                library = archive.extract(library_name(version), directory)
            environment = directory / "environment"
            run("uv", "venv", "--python", sys.executable, environment)
            windows = sys.platform == "win32"
            python = environment / ("Scripts/python.exe" if windows else "bin/python")
            install = ("uv", "pip", "install", "--python", python)
            run(*install, "pytest")
            # Without `phreeqcrm`, the tests cannot use its library by mistake.
            run(*install, "--no-deps", "--refresh-package", "phreeqpy", ROOT)
            names = ("built_library", "iphreeqc", "databases")
            run(
                *(python, "-m", "pytest", "-p", "no:cacheprovider"),
                *(f"tests/test_{name}.py" for name in names),
                PHREEQPY_TEST_LIBRARY=library,
                PHREEQPY_TEST_VERSION=version,
            )
    except BaseException:
        path.unlink()
        raise


def main() -> None:
    """Build and test the version given on the command line."""
    parser = argparse.ArgumentParser(description="Build an IPhreeqc library.")
    parser.add_argument("version", help=f"one of {', '.join(SOURCES)}")
    version = parser.parse_args().version
    try:
        # On Windows, processes of the compiler can still use the directory.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
            path = make_archive(build(version, Path(directory).resolve()), version)
        test_archive(path, version)
    except BuildError as err:
        sys.exit(f"Error: {err}")
    print(f"\nBuilt {path} for {platform.machine()}")


if __name__ == "__main__":
    main()
