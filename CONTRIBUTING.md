# Contributing to PhreeqPy

Contributions are welcome. This includes bug reports, documentation, examples,
and code.

## Issues

Please report bugs and suggest ideas as
[GitHub issues](https://github.com/hydrocomputing/phreeqpy/issues). For a bug,
include your operating system, the versions of Python and PhreeqPy, and a short
script that shows the problem.

Please discuss larger changes in an issue before you start to work on them.

## Pull requests

1. Fork the repository and create a branch from `main`.
2. Make your change. Every fix and every new feature needs a test in `tests`.
3. Run the tests and `pixi run lint`.
4. Describe changes that users will notice at the top of `CHANGELOG`.
5. Open a pull request against `main`.

## Running the tests

The only prerequisite is [Pixi](https://pixi.sh). The commands are the same on
Linux and Windows (64-bit Intel or AMD) and on macOS 15 or later (Apple silicon).
Run this once in the root directory of the repository to check the code before
each commit:

```shell
pixi run setup
```

Run the tests with Python 3.14 and with 3.11, the oldest supported version:

```shell
pixi run test
pixi run -e test-py311 test
```

Check the code with [Ruff](https://docs.astral.sh/ruff/), and fix and format it:

```shell
pixi run lint
pixi run format
```

GitHub runs the same checks for every pull request.

## Building the documentation

The documentation is in `docs/source`. The tutorials are notebooks, which run at each
build. A warning or a failing cell stops the build:

```shell
pixi run docs-build
```

Then open `docs/_build/html/index.html`. Please save notebooks without outputs.

## Building IPhreeqc libraries

`phreeqpy download` offers libraries that are built with
`scripts/build_library.py`. It downloads the source of IPhreeqc, compiles it for your
computer, and runs tests with the new library. You need a C++ compiler:

```shell
pixi run -e build uv run scripts/build_library.py 3.9.0
```

The zip file is in `build/libraries`. Maintainers build the libraries for all
platforms on GitHub and download them into one directory per platform:

```shell
gh workflow run libraries.yml -f version=3.9.0
gh run list --workflow libraries.yml
gh run download <run> --dir <directory>
```

To add a version, add its source archive to `SOURCES` in the script and the version
to `options` in `.github/workflows/libraries.yml`.

## Versions

Released versions are tagged `v<version>`, for example `v0.6.2`. The version
number is the same as on [PyPI](https://pypi.org/project/phreeqpy/).

## Releasing

Maintainers release from an up-to-date `main` without uncommitted or untracked files.
The version is in `pyproject.toml`, and `CHANGELOG` has to start with it. PhreeqPy and
PhreeqPy-Slim are always released together. `uv` needs a PyPI token for both in
`UV_PUBLISH_TOKEN`, and Pixi needs a login for anaconda.org. Log in to GitHub once with
`pixi run -e build gh auth login`.

```shell
pixi run release-check
pixi run release
git push origin v<version>
pixi run github-release
```

`release-check` changes nothing. `release` repeats the checks, builds and tests the
packages, creates the tag, and uploads to PyPI and to the conda channel
`hydrocomputing`. `github-release` publishes the release on GitHub with the changes from
`CHANGELOG`. You can edit the text there afterwards.

If `release` stops before it creates the tag, fix the cause and start it again. If an
upload fails, continue with these commands. They skip what is already uploaded:

```shell
pixi run upload-pypi
pixi run upload-conda
```

An uploaded version cannot be replaced. Correct a mistake with a new version.

## License

PhreeqPy uses the [BSD-3-Clause license](LICENSE). By contributing, you agree
that your contribution is distributed under this license.
