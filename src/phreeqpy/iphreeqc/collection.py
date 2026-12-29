"""Download IPhreeqc libraries from the library collection."""

import hashlib
import io
import json
import platform
import re
import sys
import sysconfig
import tempfile
import zipfile
from dataclasses import dataclass
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen

from phreeqpy.config import config_path

COLLECTION_URL = "https://data.hydrocomputing.com/download/phreeqpy/dlls"

_WINDOWS = {"win-amd64": "win-64", "win32": "win-32"}
_MACHINES = {"x86_64": "64", "i386": "32", "i686": "32"}
# 32-bit Python on a 64-bit system needs a 32-bit library.
_MACHINES_32_BIT = {"64": "32", "aarch64": "armv7l", "arm64": "armv7l"}

_VERSION = re.compile(r"\d+(\.\d+)*")
_SHA256 = re.compile(r"[0-9a-fA-F]{64}")
# No separators, drives or leading dots, so that a name cannot leave its directory
_ARCHIVE_NAME = re.compile(r"\w[\w.+-]*\.zip")
_LIBRARY_SUFFIXES = (".dll", ".dylib", ".so")
_LIBRARY_NAME = re.compile(r"\w[\w.+-]*\.(dll|dylib|so)")


class CollectionError(Exception):
    """A library cannot be listed or downloaded."""


@dataclass(frozen=True)
class Library:
    """A library in the collection."""

    version: str
    filename: str
    sha256: str
    size: int

    def __post_init__(self) -> None:
        """Refuse invalid values, such as names that lead to another directory."""
        if not _VERSION.fullmatch(self.version):
            raise ValueError(f"invalid version {self.version!r}")
        if not _ARCHIVE_NAME.fullmatch(self.filename):
            raise ValueError(f"invalid file name {self.filename!r}")
        if not _SHA256.fullmatch(self.sha256):
            raise ValueError(f"invalid SHA-256 sum {self.sha256!r}")
        if not isinstance(self.size, int):
            raise ValueError(f"invalid size {self.size!r}")


def get_platform() -> str:
    """Return the platform of the running Python, such as `linux-64`."""
    if sys.platform == "win32":
        # `platform.machine()` describes the processor, but Python for Intel
        # processors also runs on Windows for ARM.
        name = sysconfig.get_platform()
        return _WINDOWS.get(name, name)
    system = "osx" if sys.platform == "darwin" else sys.platform
    machine = platform.machine().lower()
    machine = _MACHINES.get(machine, machine)
    if sys.maxsize < 2**32:
        machine = _MACHINES_32_BIT.get(machine, machine)
    return f"{system}-{machine}"


def _version_key(library: Library) -> tuple[int, ...]:
    return tuple(int(part) for part in library.version.split("."))


def _fetch(path: str) -> bytes:
    """Return the content of a file in the collection."""
    url = f"{COLLECTION_URL}/{path}"
    try:
        with urlopen(Request(url, headers={"User-Agent": "phreeqpy"}), timeout=30) as f:
            return f.read()
    except (OSError, HTTPException) as err:
        raise CollectionError(f"Cannot download {url}: {err}") from err


def list_libraries(platform: str) -> list[Library]:
    """Return the libraries for a platform, oldest version first."""
    content = _fetch("manifest.json")
    try:
        entries = json.loads(content).get(platform, [])
        libraries = [
            Library(e["version"], e["filename"], e["sha256"], e["size"])
            for e in entries
        ]
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise CollectionError(
            f"{COLLECTION_URL}/manifest.json has unexpected content: {err!r}"
        ) from err
    return sorted(libraries, key=_version_key)


def _choose(platform: str, version: str | None) -> Library:
    """Return the library with this version, or the newest one."""
    libraries = list_libraries(platform)
    if not libraries:
        raise CollectionError(
            f"The library collection has no library for {platform}. "
            "You can compile one yourself from the source code of IPhreeqc."
        )
    if version is None:
        return libraries[-1]
    for library in libraries:
        if library.version == version:
            return library
    available = ", ".join(library.version for library in libraries)
    raise CollectionError(
        f"There is no version {version} for {platform}. Available: {available}"
    )


def _unpack(library: Library, content: bytes) -> tuple[str, bytes]:
    """Return name and content of the only file in an archive."""
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            names = archive.namelist()
            if len(names) != 1 or not _LIBRARY_NAME.fullmatch(names[0]):
                raise CollectionError(
                    f"{library.filename} must contain one library, found: {names}"
                )
            return names[0], archive.read(names[0])
    except zipfile.BadZipFile as err:
        raise CollectionError(f"{library.filename} is damaged: {err}") from err


def _save(path: Path, content: bytes) -> None:
    """Write a file so that it is either complete or does not exist."""
    temporary = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write(content)
        temporary.chmod(0o755)
        temporary.replace(path)
    except OSError as err:
        if temporary:
            temporary.unlink(missing_ok=True)
        raise CollectionError(f"Cannot save {path}: {err}") from err


def download_library(platform: str, version: str | None = None) -> Path:
    """Download a library, by default the newest one, and return its path.

    The library is saved in `~/.phreeqpy/dlls/<version>/<platform>`. An existing one
    is kept.
    Raises `CollectionError` if this is not possible.
    """
    library = _choose(platform, version)
    try:
        directory = config_path().parent / "dlls" / library.version / platform
    except RuntimeError as err:
        raise CollectionError(str(err)) from err
    stem = library.filename.removesuffix(".zip")
    for suffix in _LIBRARY_SUFFIXES:
        if (path := directory / f"{stem}{suffix}").is_file():
            return path
    content = _fetch(f"{platform}/{library.filename}")
    if hashlib.sha256(content).hexdigest() != library.sha256.lower():
        raise CollectionError(
            f"The SHA-256 sum of {library.filename} is wrong. Nothing was saved."
        )
    name, content = _unpack(library, content)
    _save(directory / name, content)
    return directory / name
