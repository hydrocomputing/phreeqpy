import sys
import tomllib
import zipfile
from itertools import pairwise
from pathlib import Path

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
    for table in (pixi, pixi["feature"]["py311"]):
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


def files_in(directory):
    return {
        path.relative_to(directory).as_posix()
        for path in directory.rglob("*")
        if path.is_file()
    }


def test_docs_are_part_of_the_release():
    assert release.has_docs(release.read_config())


def test_build_uses_only_files_in_git(tmp_path, monkeypatch):
    sources = []
    monkeypatch.setattr(release, "DIST", tmp_path)
    monkeypatch.setattr(
        release, "run", lambda *args: sources.append(files_in(Path(args[-1])))
    )
    release.build()
    assert sources == [set(release.git("ls-files").splitlines())] * 2


def test_build_checks_the_wheels(make_wheel, source_files, monkeypatch):
    wheel = make_wheel([*source_files, "phreeqpy/x.py"])
    monkeypatch.setattr(release, "DIST", wheel.parent)
    monkeypatch.setattr(release, "run", lambda *args: None)
    with pytest.raises(release.ReleaseError, match=r"phreeqpy/x\.py"):
        release.build()


def test_conda_upload_can_be_repeated(monkeypatch):
    commands = []

    def run(*args):
        commands.append(args)
        if "--target-dir" in args:
            source = Path(args[args.index("--path") + 1])
            assert files_in(source) == set(release.git("ls-files").splitlines())
            directory = Path(args[args.index("--target-dir") + 1])
            (directory / f"package-{len(commands)}.conda").touch()

    monkeypatch.setattr(release, "run", run)
    release.upload_conda()
    *_, upload = commands
    assert upload[:3] == ("pixi", "upload", "anaconda")
    assert "--skip-existing" in upload
    assert "--force" not in upload
    names = [Path(arg).name for arg in upload if arg.endswith(".conda")]
    assert names == ["package-1.conda", "package-2.conda"]


@pytest.fixture
def write_notes(tmp_path, monkeypatch):
    """Return a function that writes the changelog heading and the start page."""
    monkeypatch.setattr(release, "ROOT", tmp_path)

    def write(heading, page="# PhreeqPy\n"):
        source = tmp_path / "docs" / "source"
        source.mkdir(parents=True)
        (source / "index.md").write_text(page, encoding="utf-8")
        text = f"{heading}\n---\n\n* A change\n\nChanges in version 0.6.2\n---\n"
        (tmp_path / "CHANGELOG").write_text(text, encoding="utf-8")

    return write


def test_notes_of_a_release(write_notes):
    write_notes("Changes in version 0.7.0")
    release.check_notes("0.7.0")


def test_changelog_not_released_yet(write_notes):
    write_notes("Changes in version 0.7.0 (not released yet)")
    with pytest.raises(release.ReleaseError, match="CHANGELOG"):
        release.check_notes("0.7.0")


def test_changelog_without_version(write_notes):
    write_notes("Changes in version 0.6.2")
    with pytest.raises(release.ReleaseError, match=r"0\.7\.0"):
        release.check_notes("0.7.0")


def test_docs_not_released_yet(write_notes):
    page = "This describes version 0.7.0, which is not\nreleased yet.\n"
    write_notes("Changes in version 0.7.0", page)
    with pytest.raises(release.ReleaseError, match=r"index\.md"):
        release.check_notes("0.7.0")


def test_release_checks_the_notes(monkeypatch):
    checked = []
    monkeypatch.setattr(release, "check_clean", lambda: None)
    monkeypatch.setattr(release, "check_untagged", lambda tag: None)
    monkeypatch.setattr(release, "run", lambda *args: None)
    monkeypatch.setattr(release, "check_notes", checked.append)
    release.check_release("v0.7.0", docs=True)
    assert checked == ["0.7.0"]


@pytest.mark.parametrize("failing", ["upload-pypi", "upload-conda"])
def test_failed_upload_tells_how_to_continue(monkeypatch, failing):
    tasks = []

    def run_task(environment, task):
        tasks.append(task)
        if task == failing:
            raise release.ReleaseError(f"failed: {task}")

    for name in ("check_release", "test_packages", "check_clean", "git"):
        monkeypatch.setattr(release, name, lambda *args: None)
    monkeypatch.setattr(release, "run_task", run_task)
    with pytest.raises(release.ReleaseError) as info:
        release.release(release.read_config())
    message = str(info.value)
    assert tasks[-1] == failing
    assert f"failed: {failing}" in message
    assert "Do not start `release` again" in message
    steps = [
        "pixi run upload-pypi",
        "pixi run upload-conda",
        "git push origin v",
        "pixi run github-release",
    ]
    positions = [message.index(step) for step in steps]
    assert positions == sorted(positions)


CHANGELOG = """
Changes in version 0.8.0
------------------------

* First change with a long text that
  continues `here`
* Second change
  * Detail that also
    continues


Changes in version 0.7.1
------------------------

* Older change
"""

NOTES = """\
* First change with a long text that continues `here`
* Second change
  * Detail that also continues"""


@pytest.fixture
def changelog(tmp_path, monkeypatch):
    monkeypatch.setattr(release, "ROOT", tmp_path)
    (tmp_path / "CHANGELOG").write_text(CHANGELOG, encoding="utf-8")


def test_release_notes_have_no_wrapped_lines(changelog):
    # GitHub shows each line break in release notes.
    assert release.release_notes("0.8.0") == NOTES


def test_release_notes_of_the_last_section(changelog):
    assert release.release_notes("0.7.1") == "* Older change"


@pytest.mark.parametrize("version", ["0.8", "0.9.0"])
def test_no_release_notes(changelog, version):
    with pytest.raises(release.ReleaseError, match="CHANGELOG"):
        release.release_notes(version)


@pytest.fixture
def github(changelog, monkeypatch):
    """Return a function that publishes 0.8.0 and returns the commands for it."""

    def publish(existing):
        commands = []
        monkeypatch.setattr(release, "output", lambda *args: "\n".join(existing))
        monkeypatch.setattr(release, "run", lambda *args: commands.append(args))
        source = "https://github.com/hydrocomputing/phreeqpy"
        project = {"version": "0.8.0", "urls": {"Source": source}}
        release.github_release({"project": project})
        return commands

    return publish


def test_github_release(github):
    [command] = github(["v0.7.1", "v0.8.0rc1"])
    assert command[:4] == ("gh", "release", "create", "v0.8.0")
    # Without it, `gh` creates a missing tag.
    assert "--verify-tag" in command
    options = dict(pairwise(command))
    assert options["--repo"] == "https://github.com/hydrocomputing/phreeqpy"
    assert options["--title"] == "PhreeqPy 0.8.0"
    assert options["--notes"] == NOTES


def test_github_release_can_be_repeated(github, capsys):
    assert github(["v0.8.0", "v0.7.1"]) == []
    assert "v0.8.0 is already on GitHub" in capsys.readouterr().out


def test_output_of_a_failing_command():
    code = "import sys; sys.exit('not logged in')"
    with pytest.raises(release.ReleaseError, match="not logged in"):
        release.output(sys.executable, "-c", code)
