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
3. Run the tests.
4. Describe changes that users will notice at the top of `CHANGELOG`.
5. Open a pull request against `main`.

## Running the tests

The only prerequisite is [Pixi](https://pixi.sh). Run this in the root directory
of the repository on Linux or macOS:

```shell
pixi exec --spec uv uv run --isolated --no-project --python 3.14 \
    --with pytest --with-editable . pytest tests
```

On Windows, write the command on one line without the backslash. PhreeqPy 0.6
supports Python 3.9 and later. Please also run the tests with `--python 3.9`.

## Versions

Released versions are tagged `v<version>`, for example `v0.6.2`. The version
number is the same as on [PyPI](https://pypi.org/project/phreeqpy/).

## License

PhreeqPy uses the [BSD-3-Clause license](LICENSE). By contributing, you agree
that your contribution is distributed under this license.
