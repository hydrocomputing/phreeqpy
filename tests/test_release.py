import tomllib
import zipfile

import pytest
import release

TEXT = (release.ROOT / "pyproject.toml").read_text(encoding="utf-8")


def test_slim_differs_only_in_name_and_dependencies():
    expected = tomllib.loads(TEXT)
    expected["project"]["name"] = "phreeqpy-slim"
    expected["project"]["description"] += " without dependencies"
    expected["project"]["dependencies"] = []
    expected["tool"]["uv"] = {"build-backend": {"module-name": "phreeqpy"}}
    pixi = expected["tool"]["pixi"]
    for table in (pixi, pixi["feature"]["py313"]):
        dependencies = table["pypi-dependencies"]
        dependencies["phreeqpy-slim"] = dependencies.pop("phreeqpy")
    assert tomllib.loads(release.slim_pyproject(TEXT)) == expected


@pytest.mark.parametrize(
    "part",
    [
        'name = "phreeqpy"\n',
        "description = ",
        "dependencies = [\n",
        'build-backend = "uv_build"\n',
        "phreeqpy = { path",
    ],
)
def test_unexpected_pyproject(part):
    assert part in TEXT
    with pytest.raises(release.ReleaseError, match="pyproject"):
        release.slim_pyproject(TEXT.replace(part, "other = "))


def test_slim_source_contains_only_files_in_git(tmp_path):
    source = release.slim_source(tmp_path / "source")
    files = {
        path.relative_to(source).as_posix()
        for path in source.rglob("*")
        if path.is_file()
    }
    assert files == set(release.git("ls-files").splitlines())
    text = (source / "pyproject.toml").read_text(encoding="utf-8")
    assert tomllib.loads(text)["project"]["name"] == "phreeqpy-slim"


@pytest.fixture
def make_wheel(tmp_path):
    """Return a function that creates a wheel with these files."""

    def make(names):
        path = tmp_path / "phreeqpy-0-py3-none-any.whl"
        with zipfile.ZipFile(path, "w") as archive:
            for name in [*names, "phreeqpy-0.dist-info/METADATA"]:
                archive.writestr(name, "")
        return path

    return make


@pytest.fixture
def source_files():
    names = release.git("ls-files", "src").splitlines()
    return [name.removeprefix("src/") for name in names]


def test_wheel_with_the_files_in_git(make_wheel, source_files):
    release.check_wheel(make_wheel(source_files))


def test_wheel_with_additional_file(make_wheel, source_files):
    with pytest.raises(release.ReleaseError, match=r"phreeqpy/x\.py"):
        release.check_wheel(make_wheel([*source_files, "phreeqpy/x.py"]))


def test_wheel_with_missing_file(make_wheel, source_files):
    source_files.remove("phreeqpy/cli.py")
    with pytest.raises(release.ReleaseError, match=r"phreeqpy/cli\.py"):
        release.check_wheel(make_wheel(source_files))
