# Installation

PhreeqPy needs Python 3.13 or later. There are two packages:

| Package | Also installs | Use it |
| --- | --- | --- |
| `phreeqpy` | `phreeqcrm`, `pandas`, and with pip on Windows `pywin32` | normally |
| `phreeqpy-slim` | nothing | if there is no `phreeqcrm` for your platform, or if you only want to work with your own IPhreeqc library |

Both contain the same code and databases. PhreeqPy-Slim has no IPhreeqc library and
does not support PhreeqcRM.

## PhreeqPy

With pip:

```shell
pip install phreeqpy
```

On macOS, this needs version 15 or later, because `phreeqcrm` from PyPI does. For older
versions, use the conda package.

With conda or mamba:

```shell
conda install -c hydrocomputing -c conda-forge phreeqpy
```

With [Pixi](https://pixi.sh), in the directory of your project:

```shell
pixi workspace channel add hydrocomputing
pixi add phreeqpy
```

:::{warning}
On macOS, do not mix the two sources. If `phreeqcrm` comes from PyPI and NumPy or
Matplotlib from conda-forge, Python can end with `OMP: Error #15`, because two
copies of the OpenMP library are loaded. Install either everything with pip or
everything with conda or Pixi.
:::

The [COM server](api.md#com-server) needs the package `pywin32`. The conda package of
PhreeqPy does not install it.

## PhreeqPy-Slim

```shell
pip install phreeqpy-slim
```

or

```shell
conda install -c hydrocomputing -c conda-forge phreeqpy-slim
```

Then [download or compile an IPhreeqc library](libraries.md).

## Switching between the packages

Install only one of the two packages, because both contain the same files. Uninstall
one before you install the other:

```shell
pip uninstall phreeqpy
pip install phreeqpy-slim
```

If both were installed, uninstall both and then install the one you want.

## Checking the installation

```shell
phreeqpy info
```

This shows the version and [which library and database are used](command-line.md).
