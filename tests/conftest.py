import pytest


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    """Keep the settings of the user who runs the tests out of the results."""
    path = tmp_path / "home"
    path.mkdir()
    monkeypatch.setenv("HOME", str(path))
    monkeypatch.setenv("USERPROFILE", str(path))
    monkeypatch.delenv("PHREEQPY_DLL_PATH", raising=False)
    monkeypatch.delenv("PHREEQPY_DATABASE_PATH", raising=False)
    return path
