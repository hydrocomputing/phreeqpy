import os
import subprocess
import sys

import pytest

import phreeqpy
from phreeqpy.cli import main
from phreeqpy.config import config_path
from phreeqpy.iphreeqc.library import find_library


@pytest.fixture(autouse=True)
def linux(monkeypatch):
    monkeypatch.setattr("phreeqpy.cli.get_platform", lambda: "linux-64")


def write_config(text):
    config_path().parent.mkdir(exist_ok=True)
    config_path().write_text(text, encoding="utf-8")


def test_list(collection, capsys):
    assert main(["list"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert "linux-64" in lines[0]
    assert [line.split()[0] for line in lines[1:]] == ["3.7.3", "3.8.6", "3.10.0"]
    assert ["newest" in line for line in lines[1:]] == [False, False, True]


def test_list_without_libraries(collection, monkeypatch, capsys):
    monkeypatch.setattr("phreeqpy.cli.get_platform", lambda: "linux-armv7l")
    assert main(["list"]) == 0
    assert "no library for linux-armv7l" in capsys.readouterr().out


@pytest.mark.parametrize("name", ["home", "Müller's home"])
def test_download_prints_usable_settings(
    collection, tmp_path, monkeypatch, capsys, name
):
    home = tmp_path / name
    home.mkdir(exist_ok=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    assert main(["download", "3.8.6"]) == 0
    output = capsys.readouterr().out
    directory = home / ".phreeqpy" / "dlls" / "3.8.6" / "linux-64"
    path = directory / "libiphreeqc-3.8.6.so"
    assert output.splitlines()[0] == str(path)
    assert f"IPhreeqc(dll_path={str(path)!r})" in output
    assert "PHREEQPY_DLL_PATH" in output
    assert str(config_path()) in output

    write_config(output[output.index("[iphreeqc]") :])
    assert find_library() == (path, str(config_path()))


def test_download_does_not_change_settings(collection):
    text = "[iphreeqc]\ndatabase_path = 'x.dat'\n"
    write_config(text)
    assert main(["download"]) == 0
    assert config_path().read_text(encoding="utf-8") == text


@pytest.mark.parametrize(
    ("version", "limited"), [("3.7.3", True), ("3.8.6", False), ("3.10.0", False)]
)
def test_download_old_version_names_the_database_limit(
    collection, capsys, version, limited
):
    assert main(["download", version]) == 0
    assert ("wateq4f.dat" in capsys.readouterr().out) == limited


def test_info(capsys):
    assert main(["info"]) == 0
    output = capsys.readouterr().out
    for text in (
        phreeqpy.__version__,
        "linux-64",
        f"{config_path()} (does not exist)",
        str(find_library()[0]),
        "phreeqcrm",
        "phreeqc.dat",
        "included",
    ):
        assert text in output


def test_info_with_missing_library_shows_database(monkeypatch, capsys):
    monkeypatch.setenv("PHREEQPY_DLL_PATH", "missing.so")
    assert main(["info"]) == 1
    output = capsys.readouterr().out
    assert "missing.so" in output
    assert "PHREEQPY_DLL_PATH" in output
    assert "phreeqc.dat" in output


def test_info_with_broken_settings(capsys):
    write_config("[iphreeqc\n")
    assert main(["info"]) == 1
    output = capsys.readouterr().out
    assert "not a valid TOML file" in output
    assert "linux-64" in output


def test_info_does_not_use_the_network(monkeypatch):
    monkeypatch.setattr("phreeqpy.iphreeqc.collection.urlopen", None)
    assert main(["info"]) == 0


def test_errors_have_no_traceback(collection, capsys):
    assert main(["download", "9.9"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("phreeqpy: error: ")
    assert "9.9" in captured.err


def test_no_command(capsys):
    assert main([]) == 2
    assert "download" in capsys.readouterr().err


def test_python_m_phreeqpy():
    command = [sys.executable, "-m", "phreeqpy", "--version"]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    assert phreeqpy.__version__ in result.stdout


def test_output_that_the_console_cannot_show(home):
    code = f"""
import os
os.environ["PHREEQPY_DLL_PATH"] = {str(home / "日本.so")!r}
from phreeqpy.cli import main
raise SystemExit(main(["info"]))
"""
    result = subprocess.run(
        [sys.executable, "-X", "utf8=0", "-c", code],
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "ascii"},
    )
    assert result.returncode == 1
    assert b"Traceback" not in result.stderr
