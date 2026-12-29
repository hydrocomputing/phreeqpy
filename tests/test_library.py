import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

import pytest

from phreeqpy.config import config_path
from phreeqpy.iphreeqc.library import find_library
from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc, PhreeqcException

PH_INPUT = "SOLUTION 1\nSELECTED_OUTPUT\n    -reset false\n    -pH\nEND"
NEW_PROCESS = f"""
import sys
from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc
phreeqc = IPhreeqc(auto_load_database=True)
phreeqc.run_string({PH_INPUT!r})
assert phreeqc.get_selected_output_array() == [["pH"], [7.0]]
assert "phreeqcrm" not in sys.modules
"""


# `phreeqcrm` does not promise to export the IPhreeqc functions, see ADR 0001.
# All tests that create an `IPhreeqc` check this.
def test_default_library():
    path, source = find_library()
    assert path.is_file()
    assert path.parent == Path(find_spec("phreeqcrm").origin).parent
    assert source == "phreeqcrm"


def test_custom_library(tmp_path, monkeypatch):
    setting, variable, argument = (tmp_path / name for name in "abc")
    for path in (setting, variable, argument):
        path.touch()
    config_path().parent.mkdir()
    config_path().write_text(f"[iphreeqc]\ndll_path = '{setting}'\n", encoding="utf-8")
    assert find_library() == (setting, str(config_path()))
    monkeypatch.setenv("PHREEQPY_DLL_PATH", str(variable))
    assert find_library() == (variable, "PHREEQPY_DLL_PATH")
    assert find_library(argument) == (argument, "argument")


def test_custom_library_is_loaded(monkeypatch):
    library, _ = find_library()
    monkeypatch.setattr("phreeqpy.iphreeqc.library.find_spec", lambda name: None)
    phreeqc = IPhreeqc(library)
    phreeqc.add_error("my message")
    assert "my message" in phreeqc.get_error_string()


def test_missing_custom_library_is_an_error():
    with pytest.raises(FileNotFoundError, match=r"missing\.so"):
        IPhreeqc("missing.so")


def test_no_library(monkeypatch):
    monkeypatch.setattr("phreeqpy.iphreeqc.library.find_spec", lambda name: None)
    with pytest.raises(FileNotFoundError) as info:
        IPhreeqc()
    for text in (
        "`phreeqcrm`",
        "phreeqpy download",
        "dll_path",
        "PHREEQPY_DLL_PATH",
        "~/.phreeqpy/phreeqpy.toml",
    ):
        assert text in str(info.value)


def test_no_home_directory(monkeypatch):
    def home():
        raise RuntimeError("Could not determine home directory.")

    monkeypatch.setattr(Path, "home", home)
    assert find_library()[1] == "phreeqcrm"
    monkeypatch.setattr("phreeqpy.iphreeqc.library.find_spec", lambda name: None)
    with pytest.raises(FileNotFoundError, match="phreeqpy download"):
        find_library()


def test_default_library_without_importing_phreeqcrm():
    subprocess.run([sys.executable, "-c", NEW_PROCESS], check=True)


def test_auto_load_database():
    phreeqc = IPhreeqc(auto_load_database=True)
    phreeqc.run_string(PH_INPUT)
    assert phreeqc.get_selected_output_array() == [["pH"], [7.0]]


def test_auto_load_chosen_database(tmp_path, monkeypatch):
    monkeypatch.setenv("PHREEQPY_DATABASE_PATH", str(tmp_path / "missing.dat"))
    IPhreeqc()
    with pytest.raises(FileNotFoundError, match=r"missing\.dat"):
        IPhreeqc(auto_load_database=True)


def test_auto_load_error_names_database(tmp_path, monkeypatch):
    database = tmp_path / "bad.dat"
    database.write_text("SOLUTION_SPECIES\nH2O = nonsense +\n")
    monkeypatch.setenv("PHREEQPY_DATABASE_PATH", str(database))
    with pytest.raises(PhreeqcException) as info:
        IPhreeqc(auto_load_database=True)
    note = " ".join(info.value.__notes__)
    for text in (
        str(database),
        "PHREEQPY_DATABASE_PATH",
        str(find_library()[0]),
        "3.7.3",
    ):
        assert text in note
