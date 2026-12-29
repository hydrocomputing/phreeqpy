from importlib.util import find_spec

import pytest

from phreeqpy.config import config_path
from phreeqpy.databases import DATABASES, find_database, get_database_path
from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc

PH_INPUT = "SOLUTION 1\nSELECTED_OUTPUT\n    -reset false\n    -pH\nEND"
# Additions to another database, which cannot be loaded alone.
ADDITIONS = {"Concrete_PHR.dat": "phreeqc.dat", "Concrete_PZ.dat": "pitzer.dat"}


def test_included_databases():
    assert len(DATABASES) == 19
    assert list(DATABASES) == sorted(DATABASES)
    assert all(get_database_path(name).is_file() for name in DATABASES)
    assert get_database_path().name == "phreeqc.dat"


@pytest.mark.parametrize("name", ["missing.dat", "../phreeqc.dat", "__init__.py", ""])
def test_unknown_database(name):
    with pytest.raises(ValueError, match=r"phreeqc\.dat.*wateq4f\.dat"):
        get_database_path(name)


def test_find_database_order(tmp_path, monkeypatch):
    assert find_database() == (get_database_path("phreeqc.dat"), "included")
    setting = tmp_path / "setting.dat"
    setting.touch()
    config_path().parent.mkdir()
    config_path().write_text(
        f"[iphreeqc]\ndatabase_path = '{setting}'\n", encoding="utf-8"
    )
    assert find_database() == (setting, str(config_path()))
    variable = tmp_path / "variable.dat"
    variable.touch()
    monkeypatch.setenv("PHREEQPY_DATABASE_PATH", str(variable))
    assert find_database() == (variable, "PHREEQPY_DATABASE_PATH")


@pytest.mark.parametrize("name", sorted(set(DATABASES) - set(ADDITIONS)))
def test_database_loads(name):
    phreeqc = IPhreeqc(find_spec("phreeqcrm._phreeqcrm").origin)
    phreeqc.load_database(get_database_path(name))
    phreeqc.run_string(PH_INPUT)
    assert phreeqc.get_selected_output_array() == [["pH"], [7.0]]


@pytest.mark.parametrize("name", ADDITIONS)
def test_concrete_databases(name):
    phreeqc = IPhreeqc(find_spec("phreeqcrm._phreeqcrm").origin)
    phreeqc.load_database(get_database_path(ADDITIONS[name]))
    phreeqc.run_string(get_database_path(name).read_text(encoding="latin-1"))
    phreeqc.run_string(PH_INPUT)
    assert phreeqc.get_selected_output_array() == [["pH"], [7.0]]
