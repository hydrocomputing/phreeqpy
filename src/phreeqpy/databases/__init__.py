"""
Databases of IPhreeqc 3.9.0 from the USGS, unchanged.

Some of them, such as `phreeqc.dat`, cannot be read by older versions. With a custom
library of version 3.7.3, use the databases of that version.

See `NOTICE-PHREEQC` for the terms of use.
"""

from pathlib import Path

from phreeqpy.config import find_path

_DIRECTORY = Path(__file__).parent

#: Names of all included databases
DATABASES: tuple[str, ...] = tuple(sorted(p.name for p in _DIRECTORY.glob("*.dat")))


def get_database_path(name: str = "phreeqc.dat") -> Path:
    """Return the path of an included database.

    `Concrete_PHR.dat` and `Concrete_PZ.dat` are additions to `phreeqc.dat` and
    `pitzer.dat`. Load the other database first and then run the addition::

        phreeqc.load_database(get_database_path("pitzer.dat"))
        addition = get_database_path("Concrete_PZ.dat")
        phreeqc.run_string(addition.read_text(encoding="latin-1"))
    """
    if name not in DATABASES:
        raise ValueError(
            f"There is no included database {name!r}. Available: {', '.join(DATABASES)}"
        )
    return _DIRECTORY / name


def find_database() -> tuple[Path, str]:
    """Return the database to load automatically, and where it was set."""
    found = find_path(None, "PHREEQPY_DATABASE_PATH", "database_path")
    return found or (get_database_path(), "included")
