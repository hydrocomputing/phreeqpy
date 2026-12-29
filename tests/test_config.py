from pathlib import Path

import pytest

from phreeqpy.config import config_path, find_path

VARIABLE = "PHREEQPY_DLL_PATH"


def find(argument=None):
    return find_path(argument, VARIABLE, "dll_path")


def write_config(text):
    config_path().parent.mkdir()
    config_path().write_text(text, encoding="utf-8")


def make_file(path):
    path.touch()
    return path


def test_nothing_set():
    assert find() is None


def test_file_without_the_setting():
    write_config("[iphreeqc]\ndatabase_path = 'other.dat'\n")
    assert find() is None


def test_order(tmp_path, monkeypatch):
    argument, variable, setting = (make_file(tmp_path / name) for name in "abc")
    write_config(f"[iphreeqc]\ndll_path = '{setting}'\n")
    monkeypatch.setenv(VARIABLE, str(variable))
    assert find(argument) == (argument, "argument")
    assert find(str(argument)) == (argument, "argument")
    assert find() == (variable, VARIABLE)
    monkeypatch.delenv(VARIABLE)
    assert find() == (setting, str(config_path()))


def test_empty_variable_is_not_set(monkeypatch):
    monkeypatch.setenv(VARIABLE, "")
    assert find() is None


def test_home_is_expanded(home, monkeypatch):
    path = make_file(home / "lib.so")
    write_config("[iphreeqc]\ndll_path = '~/lib.so'\n")
    assert find() == (path, str(config_path()))
    monkeypatch.setenv(VARIABLE, "~/lib.so")
    assert find() == (path, VARIABLE)


def test_relative_path_becomes_absolute(tmp_path, monkeypatch):
    make_file(tmp_path / "lib.so")
    monkeypatch.chdir(tmp_path)
    path, _ = find("lib.so")
    assert path.is_absolute()
    assert path == Path.cwd() / "lib.so"


def test_missing_path(tmp_path, monkeypatch):
    write_config("[iphreeqc]\ndll_path = 'missing_setting'\n")
    with pytest.raises(FileNotFoundError) as info:
        find()
    assert "missing_setting" in str(info.value)
    assert str(config_path()) in str(info.value)

    config_path().write_text(f"[iphreeqc]\ndll_path = '{make_file(tmp_path / 'c')}'\n")
    monkeypatch.setenv(VARIABLE, "missing_variable")
    with pytest.raises(FileNotFoundError, match=f"missing_variable.*{VARIABLE}"):
        find()

    monkeypatch.setenv(VARIABLE, str(make_file(tmp_path / "b")))
    with pytest.raises(FileNotFoundError, match=r"missing_argument.*argument"):
        find("missing_argument")


def test_unknown_home_directory(monkeypatch):
    monkeypatch.setenv(VARIABLE, "~no_such_user/lib.so")
    with pytest.raises(FileNotFoundError, match=f"~no_such_user.*{VARIABLE}"):
        find()


def test_directory_is_not_a_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        find(tmp_path)


@pytest.mark.parametrize(
    "text",
    [
        "[iphreeqc\n",
        "[iphreeqc]\ndll_path = 5\n",
        "iphreeqc = 5\n",
        '[iphreeqc]\ndll_path = "C:\\Users\\me\\IPhreeqc.dll"\n',
    ],
)
def test_invalid_file(text):
    write_config(text)
    with pytest.raises(ValueError) as info:
        find()
    assert str(config_path()) in str(info.value)


def test_file_with_byte_order_mark(tmp_path):
    path = make_file(tmp_path / "lib.so")
    write_config(f"\ufeff[iphreeqc]\ndll_path = '{path}'\n")
    assert find() == (path, str(config_path()))
