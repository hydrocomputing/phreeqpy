import hashlib
import io

import build_library
import pytest

from phreeqpy.iphreeqc import collection


def test_unknown_version():
    with pytest.raises(build_library.BuildError, match=r"3\.8\.6.*3\.9\.0"):
        build_library.download_source("3.0.0")


def test_source_is_checked(monkeypatch):
    monkeypatch.setattr(build_library, "urlopen", lambda *a, **k: io.BytesIO(b"x"))
    with pytest.raises(build_library.BuildError, match="SHA-256"):
        build_library.download_source("3.9.0")
    digest = hashlib.sha256(b"x").hexdigest()
    monkeypatch.setitem(build_library.SOURCES, "3.9.0", ("3.9.0-17591", digest))
    assert build_library.download_source("3.9.0") == b"x"


@pytest.mark.parametrize(
    "error", [build_library.BuildError, FileNotFoundError, KeyboardInterrupt]
)
def test_untested_archive_is_deleted(tmp_path, monkeypatch, error):
    def run(*args, **variables):
        raise error

    monkeypatch.setattr(build_library, "OUTPUT", tmp_path / "libraries")
    monkeypatch.setattr(build_library, "run", run)
    compiled = tmp_path / "compiled"
    compiled.write_bytes(b"library")
    path = build_library.make_archive(compiled, "3.9.0")
    with pytest.raises(error):
        build_library.test_archive(path, "3.9.0")
    assert not path.exists()


@pytest.mark.parametrize(
    ("system", "name"),
    [
        ("win32", "IPhreeqc-3.9.0.dll"),
        ("darwin", "libiphreeqc-3.9.0.dylib"),
        ("linux", "libiphreeqc-3.9.0.so"),
    ],
)
def test_phreeqpy_can_read_the_archive(tmp_path, monkeypatch, system, name):
    monkeypatch.setattr(build_library, "OUTPUT", tmp_path / "libraries")
    compiled = tmp_path / "compiled"
    compiled.write_bytes(b"library")
    with monkeypatch.context() as patch:
        patch.setattr(build_library.sys, "platform", system)
        path = build_library.make_archive(compiled, "3.9.0")
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    library = collection.Library("3.9.0", path.name, digest, len(content))
    assert collection._unpack(library, content) == (name, b"library")
