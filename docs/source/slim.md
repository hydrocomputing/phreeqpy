# PhreeqPy-Slim

The package `phreeqpy-slim` contains the same code and databases as `phreeqpy` but
installs no other package. It has no IPhreeqc library and does not support PhreeqcRM.

Use it only if

* there is no `phreeqcrm` for your platform, or
* you want to work only with your own IPhreeqc library.

## Installation

```shell
pip install phreeqpy-slim
```

or

```shell
conda install -c hydrocomputing -c conda-forge phreeqpy-slim
```

Then [download or compile an IPhreeqc library](libraries.md) and set its path. Unlike
`phreeqpy`, PhreeqPy-Slim does not work without this step.

## Switching between the packages

Install only one of the two packages, because both contain the same files. Uninstall
one before you install the other:

```shell
pip uninstall phreeqpy
pip install phreeqpy-slim
```

If both were installed, uninstall both and then install the one you want.
