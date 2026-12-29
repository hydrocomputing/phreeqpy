"""Find the IPhreeqc library to load."""

import os
from importlib.machinery import EXTENSION_SUFFIXES
from importlib.util import find_spec
from pathlib import Path

from phreeqpy.config import config_path, find_path


def _find_default_library() -> Path | None:
    """Return the compiled module of `phreeqcrm`, which exports the IPhreeqc functions.

    `phreeqcrm` itself is not imported, because this takes time and is not needed.
    """
    spec = find_spec("phreeqcrm")
    if spec is None or spec.origin is None:
        return None
    for suffix in EXTENSION_SUFFIXES:
        path = Path(spec.origin).parent / f"_phreeqcrm{suffix}"
        if path.is_file():
            return path
    return None


def find_library(dll_path: str | os.PathLike | None = None) -> tuple[Path, str]:
    """Return the IPhreeqc library to load, and where it was set.

    The order is: the argument `dll_path`, the environment variable
    `PHREEQPY_DLL_PATH`, `dll_path` in the settings file, the default library
    from `phreeqcrm`. Raises `FileNotFoundError` if there is no library.
    """
    if found := find_path(dll_path, "PHREEQPY_DLL_PATH", "dll_path"):
        return found
    if path := _find_default_library():
        return path, "phreeqcrm"
    raise FileNotFoundError(
        "There is no IPhreeqc library. Either install the default library with "
        "`pip install phreeqpy`, or set the path of your own library with the "
        "argument `dll_path`, the environment variable PHREEQPY_DLL_PATH, or "
        f"`dll_path` in the section [iphreeqc] of {config_path()}."
    )
