import importlib
import pkgutil
import tomllib
from pathlib import Path

import phreeqpy


def test_version_matches_pyproject():
    path = Path(__file__).parents[1] / "pyproject.toml"
    project = tomllib.loads(path.read_text(encoding="utf-8"))["project"]
    assert phreeqpy.__version__ == project["version"]


def test_all_modules_can_be_imported():
    names = [m.name for m in pkgutil.walk_packages(phreeqpy.__path__, "phreeqpy.")]
    assert "phreeqpy.iphreeqc.phreeqc_com" in names
    for name in names:
        importlib.import_module(name)


def test_public_names_of_input():
    from phreeqpy.input import phreeqpy_help
    from phreeqpy.input.keywords import Advection, EquilibriumPhases

    assert callable(phreeqpy_help)
    assert Advection.__name__ == "Advection"
    assert EquilibriumPhases.__name__ == "EquilibriumPhases"
