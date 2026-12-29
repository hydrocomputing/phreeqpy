import hashlib
import io
import json
import os
import threading
import zipfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest

from phreeqpy.iphreeqc import collection as collection_module


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    """Keep the settings of the user who runs the tests out of the results."""
    path = tmp_path / "home"
    path.mkdir()
    monkeypatch.setenv("HOME", str(path))
    monkeypatch.setenv("USERPROFILE", str(path))
    # Set by `scripts/build_library.py` to test a new library
    if library := os.environ.get("PHREEQPY_TEST_LIBRARY"):
        monkeypatch.setenv("PHREEQPY_DLL_PATH", library)
    else:
        monkeypatch.delenv("PHREEQPY_DLL_PATH", raising=False)
    monkeypatch.delenv("PHREEQPY_DATABASE_PATH", raising=False)
    return path


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture
def serve(monkeypatch):
    """Return a function that starts a server and uses it as the collection."""
    servers = []

    def start(handler):
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        servers.append(server)
        threading.Thread(target=server.serve_forever, args=[0.01], daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}"
        monkeypatch.setattr(collection_module, "COLLECTION_URL", url)
        return url

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


class Collection:
    """A library collection in a directory."""

    def __init__(self, directory):
        self.directory = directory
        self.manifest = {}

    def add(self, platform, version, members=None, filename=None):
        """Add an archive. Each member contains its own name."""
        filename = filename or f"libiphreeqc-{version}.zip"
        members = members or [f"libiphreeqc-{version}.so"]
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            for name in members:
                archive.writestr(name, name)
        content = buffer.getvalue()
        path = self.directory / platform / filename
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(content)
        entry = {
            "version": version,
            "filename": filename,
            "sha256": hashlib.sha256(content).hexdigest(),
            "size": len(content),
        }
        self.manifest.setdefault(platform, []).append(entry)
        self.write()
        return entry

    def write(self):
        text = json.dumps(self.manifest)
        (self.directory / "manifest.json").write_text(text, encoding="utf-8")


@pytest.fixture
def collection(tmp_path, serve):
    """A collection with three versions for `linux-64`, served locally."""
    directory = tmp_path / "server"
    directory.mkdir()
    serve(partial(QuietHandler, directory=directory))
    result = Collection(directory)
    for version in ("3.10.0", "3.7.3", "3.8.6"):
        result.add("linux-64", version)
    return result
