"""Check and run releases. Use it through the Pixi tasks."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

# How `pyproject.toml` of PhreeqPy-Slim differs: pattern, number of matches, new text
SLIM_CHANGES = [
    (r'^name = "phreeqpy"$', 1, 'name = "phreeqpy-slim"'),
    (r'^(description = "Python tools for PHREEQC)"$', 1, r'\1 without dependencies"'),
    (r"^dependencies = \[\n(    .*\n)+\]$", 1, "dependencies = []"),
    (
        r'^build-backend = "uv_build"$',
        1,
        'build-backend = "uv_build"\n\n'
        '[tool.uv.build-backend]\nmodule-name = "phreeqpy"',
    ),
    # In the default environment and the one for Python 3.11
    (r"^phreeqpy = \{ path", 2, "phreeqpy-slim = { path"),
]


class ReleaseError(Exception):
    """A release must not start or continue."""


def read_config() -> dict:
    """Return the content of `pyproject.toml`."""
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def run(*args: str) -> None:
    """Run a command and stop the release if it fails."""
    print(f"\n==> {' '.join(args)}", flush=True)
    if subprocess.run(args, cwd=ROOT).returncode:
        raise ReleaseError(f"failed: {' '.join(args)}")


def run_task(environment: str, task: str) -> None:
    """Run a Pixi task.

    A nested `pixi run` stays in the calling environment unless told otherwise.
    """
    run("pixi", "run", "--environment", environment, task)


def output(*args: str) -> str:
    """Return the output of a command."""
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise ReleaseError(result.stderr.strip())
    return result.stdout.strip()


def git(*args: str) -> str:
    """Return the output of a Git command."""
    return output("git", *args)


def check_clean() -> None:
    """Refuse uncommitted or untracked files."""
    if changes := git("status", "--porcelain"):
        raise ReleaseError(f"the working tree is not clean:\n{changes}")


def check_untagged(tag: str) -> None:
    """Refuse a version that was already released."""
    if git("tag", "--list", tag):
        raise ReleaseError(
            f"{tag} already exists. Bump the version, or repeat a failed upload "
            "of the unchanged source with the upload tasks."
        )


def check_tagged(tag: str) -> None:
    """Refuse a source that is not exactly the tagged one."""
    check_clean()
    if not git("tag", "--list", tag):
        raise ReleaseError(f"{tag} does not exist. Start with `pixi run release`.")
    if git("rev-parse", "HEAD") != git("rev-parse", f"{tag}^{{commit}}"):
        raise ReleaseError(f"the current commit is not {tag}. Check out the tag first.")


def check_notes(version: str) -> None:
    """Refuse a changelog or documentation that is not ready for this version."""
    expected = f"Changes in version {version}"
    lines = (ROOT / "CHANGELOG").read_text(encoding="utf-8").splitlines()
    heading = next((x for x in lines if x.startswith("Changes in version")), "")
    if heading != expected:
        raise ReleaseError(f"CHANGELOG starts with {heading!r}, not {expected!r}")
    for path in sorted((ROOT / "docs" / "source").glob("*.md")):
        text = " ".join(path.read_text(encoding="utf-8").split())
        if "not released yet" in text:
            raise ReleaseError(f"{path.name} still says 'not released yet'")


def release_notes(version: str) -> str:
    """Return the changes in this version from the changelog."""
    text = (ROOT / "CHANGELOG").read_text(encoding="utf-8")
    _, *sections = re.split(r"^Changes in version (.+)\n-+\n", text, flags=re.MULTILINE)
    notes = dict(zip(sections[::2], sections[1::2], strict=True)).get(version, "")
    if not notes.strip():
        raise ReleaseError(f"CHANGELOG has no changes for version {version}")
    # GitHub shows each line break, so join wrapped lines.
    return re.sub(r"\n +(?![-* ])", " ", notes.strip())


def check_release(tag: str, docs: bool) -> None:
    """Run all checks that must pass before a release."""
    check_clean()
    check_untagged(tag)
    check_notes(tag.removeprefix("v"))
    run("pixi", "lock", "--check")
    run_task("lint", "lint")
    run_task("test", "test")
    if docs:
        run_task("docs", "docs-build")


def slim_pyproject(text: str) -> str:
    """Return `pyproject.toml` of PhreeqPy-Slim, made from the one of PhreeqPy."""
    for pattern, expected, new in SLIM_CHANGES:
        text, count = re.subn(pattern, new, text, flags=re.MULTILINE)
        if count != expected:
            raise ReleaseError(
                f"pyproject.toml has {count} instead of {expected} lines like {pattern}"
            )
    return text


def git_source(directory: Path) -> Path:
    """Copy the files in Git to a directory, without ignored files."""
    for name in git("ls-files").splitlines():
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    return directory


def slim_source(directory: Path) -> Path:
    """Copy the files in Git to a directory and turn them into PhreeqPy-Slim."""
    path = git_source(directory) / "pyproject.toml"
    text = slim_pyproject(path.read_text(encoding="utf-8"))
    path.write_text(text, encoding="utf-8", newline="\n")
    return directory


@contextmanager
def temporary_sources() -> Iterator[tuple[Path, Path]]:
    """Provide the sources of PhreeqPy and PhreeqPy-Slim."""
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory).resolve()
        yield git_source(path / "phreeqpy"), slim_source(path / "phreeqpy-slim")


def build() -> None:
    """Build source archives, and wheels from them, of both packages."""
    with temporary_sources() as (source, slim):
        run("uv", "build", "--clear", "--out-dir", str(DIST), str(source))
        run("uv", "build", "--out-dir", str(DIST), str(slim))
    for wheel in DIST.glob("*.whl"):
        check_wheel(wheel)


def build_conda(*target: str) -> None:
    """Build both conda packages and put them into a channel or directory."""
    with temporary_sources() as sources:
        for source in sources:
            run("pixi", "publish", "--path", str(source), *target)


def upload_conda() -> None:
    """Build and upload both conda packages.

    `pixi publish` cannot skip files that already are on anaconda.org. Therefore,
    it could not be repeated if only one package was uploaded.
    """
    with tempfile.TemporaryDirectory() as directory:
        build_conda("--target-dir", directory)
        files = sorted(str(path) for path in Path(directory).rglob("*.conda"))
        if len(files) != 2:
            raise ReleaseError(f"expected two conda packages, found {files}")
        run(
            *("pixi", "upload", "anaconda", "--skip-existing"),
            *("--owner", "hydrocomputing", "--channel", "main", *files),
        )


def github_release(config: dict) -> None:
    """Publish the release on GitHub, unless it already is there."""
    version = config["project"]["version"]
    tag = f"v{version}"
    options = ["--repo", config["project"]["urls"]["Source"]]
    listing = ["--limit", "1000", "--json", "tagName", "--jq", ".[].tagName"]
    if tag in output("gh", "release", "list", *options, *listing).splitlines():
        print(f"{tag} is already on GitHub.")
        return
    # Without `--verify-tag`, `gh` creates a missing tag.
    options += ["--verify-tag", "--title", f"PhreeqPy {version}"]
    run("gh", "release", "create", tag, *options, "--notes", release_notes(version))


def check_wheel(wheel: Path) -> None:
    """Refuse a wheel that does not contain exactly the files in Git."""
    with zipfile.ZipFile(wheel) as archive:
        names = {n for n in archive.namelist() if not n.endswith("/")}
    found = {n for n in names if not n.split("/")[0].endswith(".dist-info")}
    files = git("ls-files", "src").splitlines()
    expected = {name.removeprefix("src/") for name in files}
    if found != expected:
        raise ReleaseError(
            f"{wheel.name} has additional files {sorted(found - expected)} "
            f"and lacks {sorted(expected - found)}"
        )


def package_checks(version: str) -> Iterator[tuple[str, list[str], list[str]]]:
    """Return name, additional packages and check command for each installation."""
    script = str(ROOT / "scripts" / "check_package.py")
    yield "phreeqpy", [], ["python", script, "phreeqpy", version]
    slim = ["python", script, "phreeqpy-slim", version]
    yield "phreeqpy-slim", [], slim
    yield "phreeqpy-slim", ["phreeqcrm"], [*slim, "--with-library"]


def test_wheels(version: str) -> None:
    """Install the built wheels into fresh environments and check them."""
    for name, additional, command in package_checks(version):
        package = name.replace("-", "_")
        wheels = list(DIST.glob(f"{package}-{version}-*.whl"))
        if len(wheels) != 1:
            raise ReleaseError(f"expected one wheel of {name}, found {len(wheels)}")
        options = [p for w in [str(wheels[0]), *additional] for p in ("--with", w)]
        run(
            *("uv", "run", "--isolated", "--no-project", "--python", sys.executable),
            *(*options, *command),
        )


def test_conda(version: str, channels: list[str | dict]) -> None:
    """Build the conda packages, install them into fresh environments and check them."""
    names = [c if isinstance(c, str) else c["channel"] for c in channels]
    with tempfile.TemporaryDirectory() as directory:
        channel = Path(directory).resolve().as_uri()
        build_conda("--target-channel", channel)
        options = [part for c in [channel, *names] for part in ("--channel", c)]
        for name, additional, command in package_checks(version):
            specs = [f"{name}=={version}", "python", *additional]
            run(
                *("pixi", "exec", "--force-reinstall", *options),
                *(part for spec in specs for part in ("--spec", spec)),
                *command,
            )


def test_packages(config: dict) -> None:
    """Build and test the wheels and the conda packages."""
    version = config["project"]["version"]
    build()
    test_wheels(version)
    test_conda(version, config["tool"]["pixi"]["workspace"]["channels"])


def has_docs(config: dict) -> bool:
    """Tell whether the project has documentation."""
    return "docs" in config["tool"]["pixi"]["environments"]


def release(config: dict) -> None:
    """Check, build, test, tag and upload a release."""
    version = config["project"]["version"]
    tag = f"v{version}"
    check_release(tag, has_docs(config))
    test_packages(config)
    # Building must not have changed the source that gets tagged.
    check_clean()
    git("tag", "--annotate", tag, "--message", f"Release {version}")
    try:
        run_task("build", "upload-pypi")
        run_task("build", "upload-conda")
    except ReleaseError as error:
        raise ReleaseError(
            f"{error}\n{tag} exists, but only locally. Do not start `release` again. "
            "Continue with these commands, which skip what is already uploaded:\n"
            "    pixi run upload-pypi\n"
            "    pixi run upload-conda\n"
            f"    git push origin {tag}\n"
            "    pixi run github-release"
        ) from error
    print(
        f"\nReleased {tag}. Publish the tag and the release on GitHub with:\n"
        f"    git push origin {tag}\n"
        "    pixi run github-release"
    )


def main() -> None:
    """Run the command given on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = ["build", "check", "github-release", "package-test", "release"]
    parser.add_argument("command", choices=[*commands, "tag-check", "upload-conda"])
    command = parser.parse_args().command
    config = read_config()
    tag = f"v{config['project']['version']}"
    try:
        if command == "build":
            build()
        elif command == "check":
            check_release(tag, has_docs(config))
        elif command == "github-release":
            github_release(config)
        elif command == "package-test":
            test_packages(config)
        elif command == "tag-check":
            check_tagged(tag)
        elif command == "upload-conda":
            upload_conda()
        else:
            release(config)
    except ReleaseError as error:
        sys.exit(f"Release stopped: {error}")


if __name__ == "__main__":
    main()
