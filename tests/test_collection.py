import sys
from http.server import BaseHTTPRequestHandler

import pytest

from phreeqpy.iphreeqc.collection import (
    CollectionError,
    download_library,
    get_platform,
    list_libraries,
)


@pytest.fixture
def dlls(home):
    return home / ".phreeqpy" / "dlls"


def files(directory):
    return [path for path in directory.rglob("*") if path.is_file()]


@pytest.mark.parametrize(
    ("system", "machine", "bits", "expected"),
    [
        ("linux", "x86_64", 64, "linux-64"),
        ("linux", "x86_64", 32, "linux-32"),
        ("linux", "i686", 32, "linux-32"),
        ("linux", "aarch64", 64, "linux-aarch64"),
        ("linux", "aarch64", 32, "linux-armv7l"),
        ("linux", "armv6l", 32, "linux-armv6l"),
        ("linux", "riscv64", 64, "linux-riscv64"),
        ("darwin", "arm64", 64, "osx-arm64"),
        ("darwin", "x86_64", 64, "osx-64"),
    ],
)
def test_get_platform(monkeypatch, system, machine, bits, expected):
    monkeypatch.setattr("platform.machine", lambda: machine)
    monkeypatch.setattr(sys, "platform", system)
    monkeypatch.setattr(sys, "maxsize", 2 ** (bits - 1) - 1)
    result = get_platform()
    monkeypatch.undo()
    assert result == expected


@pytest.mark.parametrize(
    ("build", "expected"),
    [("win-amd64", "win-64"), ("win32", "win-32"), ("win-arm64", "win-arm64")],
)
def test_windows_platform_is_that_of_python(monkeypatch, build, expected):
    # Python for Intel processors also runs on Windows for ARM.
    monkeypatch.setattr("platform.machine", lambda: "ARM64")
    monkeypatch.setattr("sysconfig.get_platform", lambda: build)
    monkeypatch.setattr(sys, "platform", "win32")
    result = get_platform()
    monkeypatch.undo()
    assert result == expected


def test_list_is_sorted_by_version(collection):
    libraries = list_libraries("linux-64")
    assert [library.version for library in libraries] == ["3.7.3", "3.8.6", "3.10.0"]
    entry = collection.manifest["linux-64"][-1]
    assert libraries[1].filename == entry["filename"]
    assert libraries[1].size == entry["size"]


def test_list_unknown_platform(collection):
    assert list_libraries("win-32") == []


def test_download_newest(collection, dlls):
    path = download_library("linux-64")
    assert path == dlls / "3.10.0" / "linux-64" / "libiphreeqc-3.10.0.so"
    assert path.read_text() == "libiphreeqc-3.10.0.so"
    assert files(dlls) == [path]


def test_download_version(collection, dlls):
    path = download_library("linux-64", "3.7.3")
    assert path == dlls / "3.7.3" / "linux-64" / "libiphreeqc-3.7.3.so"
    assert files(dlls) == [path]


def test_platforms_can_share_a_home_directory(collection):
    collection.add("osx-64", "3.7.3", members=["libiphreeqc-3.7.3.dylib"])
    first = download_library("linux-64", "3.7.3")
    second = download_library("osx-64", "3.7.3")
    assert first.read_text() == "libiphreeqc-3.7.3.so"
    assert second.read_text() == "libiphreeqc-3.7.3.dylib"


def test_download_unknown_version(collection):
    with pytest.raises(CollectionError, match=r"9\.9.*3\.7\.3, 3\.8\.6, 3\.10\.0"):
        download_library("linux-64", "9.9")


def test_download_for_platform_without_library(collection):
    with pytest.raises(CollectionError, match=r"linux-armv7l.*compile"):
        download_library("linux-armv7l")


def test_wrong_checksum(collection, home):
    collection.manifest["linux-64"][0]["sha256"] = "0" * 64
    collection.write()
    with pytest.raises(CollectionError, match="SHA-256"):
        download_library("linux-64")
    assert files(home) == []


def test_existing_library_is_kept(collection):
    path = download_library("linux-64", "3.8.6")
    path.write_text("changed")
    # The archive is not needed anymore.
    (collection.directory / "linux-64" / "libiphreeqc-3.8.6.zip").unlink()
    assert download_library("linux-64", "3.8.6") == path
    assert path.read_text() == "changed"


@pytest.mark.parametrize(
    "entry",
    [
        {"version": "../../x"},
        {"version": "3.8.6/../../x"},
        {"filename": "../x.zip"},
        {"filename": "..\\x.zip"},
        {"filename": "C:x.zip"},
        {"filename": ".."},
        {"members": ["../x.so"]},
        {"members": ["/x.so"]},
        {"members": ["..\\x.so"]},
        {"members": ["a.so", "b.so"]},
        {"members": ["directory/x.so"]},
        {"members": ["x.txt"]},
    ],
)
def test_unsafe_names(collection, tmp_path, entry):
    new = collection.add("win-64", "3.8.6", members=entry.get("members"))
    new.update({k: v for k, v in entry.items() if k != "members"})
    collection.write()
    before = files(tmp_path)
    with pytest.raises(CollectionError):
        download_library("win-64")
    assert files(tmp_path) == before


@pytest.mark.parametrize(
    "manifest",
    [
        [],
        {"linux-64": 5},
        {"linux-64": [{}]},
        {"linux-64": [{"version": 3, "filename": "x.zip", "sha256": "0", "size": 1}]},
        {"linux-64": [{"version": "3", "filename": "x.zip", "sha256": 5, "size": 1}]},
        {"linux-64": [{"version": "3", "filename": "x.zip", "sha256": "", "size": 1}]},
        {
            "linux-64": [
                {
                    "version": "3",
                    "filename": "x.zip",
                    "sha256": "0" * 64,
                    "size": "1 MB",
                }
            ]
        },
    ],
)
def test_unexpected_manifest(collection, manifest):
    collection.manifest = manifest
    collection.write()
    with pytest.raises(CollectionError, match=r"manifest\.json"):
        list_libraries("linux-64")


def answer(status, content, length=None):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(status)
            self.send_header("Content-Length", str(length or len(content)))
            self.end_headers()
            self.wfile.write(content)

        def log_message(self, *args):
            pass

    return Handler


@pytest.mark.parametrize(
    "handler",
    [
        answer(404, b"missing"),
        answer(200, b"<html>Please log in</html>"),
        answer(200, b"\xff\xfe\xfa"),
        answer(200, b"{}", length=1000),
    ],
    ids=["404", "html", "binary", "short"],
)
def test_server_problems(serve, handler):
    url = serve(handler)
    with pytest.raises(CollectionError, match=url):
        list_libraries("linux-64")


def test_no_server(monkeypatch):
    # Nothing listens on port 1.
    url = "http://127.0.0.1:1"
    monkeypatch.setattr("phreeqpy.iphreeqc.collection.COLLECTION_URL", url)
    with pytest.raises(CollectionError, match=url):
        list_libraries("linux-64")


def test_interrupted_write_leaves_no_file(collection, home, monkeypatch):
    def replace(self, target):
        raise OSError("disk full")

    monkeypatch.setattr("pathlib.Path.replace", replace)
    with pytest.raises(CollectionError, match="disk full"):
        download_library("linux-64")
    assert files(home) == []
