from pathlib import Path

import pytest

from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc, PhreeqcException

DATABASE = str(Path(__file__).resolve().parents[1] / "examples/iphreeqc/phreeqc.dat")
BAD_DATABASE = "SOLUTION_SPECIES\nfoo = bar\n"
PH_INPUT = "SOLUTION 1\nSELECTED_OUTPUT\n    -reset false\n    -pH\nEND"


@pytest.fixture
def phreeqc():
    return IPhreeqc()


def test_run_string(phreeqc):
    phreeqc.load_database(DATABASE)
    phreeqc.run_string(PH_INPUT)
    assert phreeqc.get_selected_output_array() == [["pH"], [7.0]]


def test_add_error_and_warning_are_counted_separately(phreeqc):
    phreeqc.add_error("first")
    phreeqc.add_error("second")
    phreeqc.add_warning("only")
    assert phreeqc.phc_error_count == 2
    assert phreeqc.phc_warning_count == 1


def test_add_error_reaches_phreeqc(phreeqc):
    phreeqc.add_error("my message")
    assert "my message" in phreeqc.get_error_string()


def test_load_database_accepts_path(phreeqc):
    phreeqc.load_database(Path(DATABASE))
    phreeqc.run_string(PH_INPUT)
    assert phreeqc.get_selected_output_array() == [["pH"], [7.0]]


# On Windows, the ANSI code page of most systems lacks the Japanese characters.
@pytest.mark.parametrize("name", ["Müller", "日本"])
def test_load_database_from_non_ascii_path(phreeqc, tmp_path, name):
    path = tmp_path / name / "phreeqc.dat"
    path.parent.mkdir()
    path.write_bytes(Path(DATABASE).read_bytes())
    phreeqc.load_database(str(path))
    phreeqc.run_string(PH_INPUT)
    assert phreeqc.get_selected_output_array() == [["pH"], [7.0]]


def test_load_missing_database(phreeqc):
    with pytest.raises(FileNotFoundError, match=r"missing.dat"):
        phreeqc.load_database("missing.dat")


def test_load_missing_database_from_non_ascii_path(phreeqc, tmp_path):
    with pytest.raises(FileNotFoundError):
        phreeqc.load_database(tmp_path / "日本.dat")


def test_load_bad_database(phreeqc, tmp_path):
    path = tmp_path / "bad.dat"
    path.write_text(BAD_DATABASE)
    with pytest.raises(PhreeqcException, match="foo = bar"):
        phreeqc.load_database(str(path))
    assert phreeqc.phc_database_error_count > 0


def test_load_bad_database_string(phreeqc):
    with pytest.raises(PhreeqcException, match="foo = bar"):
        phreeqc.load_database_string(BAD_DATABASE)


def test_load_good_database_after_bad_one(phreeqc):
    with pytest.raises(PhreeqcException):
        phreeqc.load_database_string(BAD_DATABASE)
    phreeqc.load_database(DATABASE)
    phreeqc.run_string(PH_INPUT)
    assert phreeqc.get_selected_output_array() == [["pH"], [7.0]]


def test_run_without_database_raises_exception(phreeqc):
    with pytest.raises(Exception, match="No database is loaded"):
        phreeqc.run_string(PH_INPUT)


def test_load_bad_database_that_is_not_utf8(phreeqc, tmp_path):
    path = tmp_path / "latin1.dat"
    path.write_bytes("SOLUTION_SPECIES\nfoo = bär\n".encode("latin-1"))
    with pytest.raises(PhreeqcException, match="foo = b"):
        phreeqc.load_database(str(path))


def test_error_message_of_run_string(phreeqc):
    phreeqc.load_database(DATABASE)
    with pytest.raises(PhreeqcException, match=r"^An error occurred\.\n"):
        phreeqc.run_string("SOLUTION 1\n    pH abc\nEND")
