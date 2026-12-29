"""
Paths from arguments, environment variables, and the settings file.

The settings file `~/.phreeqpy/phreeqpy.toml` is optional and only read here::

    [iphreeqc]
    dll_path = '/path/to/libiphreeqc.so'
    database_path = '/path/to/phreeqc.dat'
"""

import os
import tomllib
from pathlib import Path


def config_path() -> Path:
    """Return the path of the settings file, which does not have to exist."""
    return Path.home() / ".phreeqpy" / "phreeqpy.toml"


def _read_setting(name: str) -> str | None:
    """Return a value from the section `[iphreeqc]` of the settings file."""
    try:
        path = config_path()
    except RuntimeError:
        # There is no home directory, for example in some containers.
        return None
    if not path.is_file():
        return None
    try:
        # Some Windows editors write a byte order mark.
        config = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as err:
        raise ValueError(
            f"{path} is not a valid TOML file: {err}. "
            "Write paths with backslashes in single quotes."
        ) from err
    section = config.get("iphreeqc", {})
    if not isinstance(section, dict):
        raise ValueError(f"iphreeqc in {path} must be a section: [iphreeqc]")
    value = section.get(name)
    if value is not None and not isinstance(value, str):
        raise ValueError(f"{name} in {path} must be a string, got {value!r}")
    return value


def find_path(
    argument: str | os.PathLike | None, variable: str, setting: str
) -> tuple[Path, str] | None:
    """Return the first path that is set, and where it was set.

    The order is: the argument, the environment variable, the settings file.
    Raises `FileNotFoundError` if this path is not an existing file, instead of
    trying the next one. Returns `None` if nothing is set.
    """
    if argument:
        value, source = argument, "argument"
    elif value := os.environ.get(variable):
        source = variable
    elif (value := _read_setting(setting)) is not None:
        source = str(config_path())
    else:
        return None
    try:
        path = Path(value).expanduser().absolute()
    except RuntimeError as err:
        raise FileNotFoundError(
            f"The home directory in {value} is unknown (set by: {source})"
        ) from err
    if not path.is_file():
        raise FileNotFoundError(f"{path} is not an existing file (set by: {source})")
    return path, source
