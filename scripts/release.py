"""Check and run releases. Use it through the Pixi tasks."""

import argparse
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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


def git(*args: str) -> str:
    """Return the output of a Git command."""
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise ReleaseError(result.stderr.strip())
    return result.stdout.strip()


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


def check_release(tag: str, docs: bool) -> None:
    """Run all checks that must pass before a release."""
    check_clean()
    check_untagged(tag)
    run("pixi", "lock", "--check")
    run_task("lint", "lint")
    run_task("test", "test")
    if docs:
        run_task("docs", "docs-build")


def import_code(name: str, version: str) -> str:
    """Return code that checks the version, runs IPhreeqc and imports all modules.

    It ignores the settings of the user, to test the default library.
    """
    package = name.replace("-", "_")
    return f"""
import importlib, os, pkgutil, {package}
assert {package}.__version__ == "{version}"
os.environ["HOME"] = os.environ["USERPROFILE"] = os.getcwd()
os.environ.pop("PHREEQPY_DLL_PATH", None)
os.environ.pop("PHREEQPY_DATABASE_PATH", None)
from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc
IPhreeqc(auto_load_database=True).run_string("SOLUTION 1\\nEND")
for module in pkgutil.walk_packages({package}.__path__, "{package}."):
    if not module.name.endswith(".__main__"):
        importlib.import_module(module.name)
"""


def test_wheel(name: str, version: str) -> None:
    """Install the built wheel into a fresh environment and import it."""
    package = name.replace("-", "_")
    wheels = list((ROOT / "dist").glob(f"{package}-{version}-*.whl"))
    if len(wheels) != 1:
        raise ReleaseError(f"expected one wheel for {version}, found {len(wheels)}")
    run(
        *("uv", "run", "--isolated", "--no-project", "--python", sys.executable),
        *("--with", str(wheels[0]), "python", "-c", import_code(name, version)),
    )


def test_conda(name: str, version: str, channels: list[str | dict]) -> None:
    """Build the conda package, install it into a fresh environment and import it."""
    names = [c if isinstance(c, str) else c["channel"] for c in channels]
    with tempfile.TemporaryDirectory() as directory:
        channel = Path(directory).resolve().as_uri()
        run("pixi", "publish", "--target-channel", channel)
        options = [part for c in [channel, *names] for part in ("--channel", c)]
        run(
            *("pixi", "exec", "--force-reinstall", *options),
            *("--spec", f"{name}=={version}", "--spec", "python"),
            *("python", "-c", import_code(name, version)),
        )


def test_packages(config: dict) -> None:
    """Build and test the wheel and, if there is one, the conda package."""
    name, version = config["project"]["name"], config["project"]["version"]
    pixi = config["tool"]["pixi"]
    run_task("build", "build-wheel")
    test_wheel(name, version)
    if "package" in pixi:
        test_conda(name, version, pixi["workspace"]["channels"])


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
    run_task("build", "upload-pypi")
    if "package" in config["tool"]["pixi"]:
        run_task("build", "upload-conda")
    print(f"\nReleased {tag}. Publish the tag with: git push origin {tag}")


def main() -> None:
    """Run the command given on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = ["check", "package-test", "release", "tag-check"]
    parser.add_argument("command", choices=commands)
    command = parser.parse_args().command
    config = read_config()
    tag = f"v{config['project']['version']}"
    try:
        if command == "check":
            check_release(tag, has_docs(config))
        elif command == "package-test":
            test_packages(config)
        elif command == "tag-check":
            check_tagged(tag)
        else:
            release(config)
    except ReleaseError as error:
        sys.exit(f"Release stopped: {error}")


if __name__ == "__main__":
    main()
