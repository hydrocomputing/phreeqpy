# Installation

PhreeqPy needs Python 3.13 or later. Choose one of these ways. PHREEQC and its databases
are included, and there is nothing to configure afterwards.

With pip:

```shell
pip install phreeqpy
```

With conda or mamba:

```shell
conda install -c hydrocomputing -c conda-forge phreeqpy
```

With [Pixi](https://pixi.sh), in the directory of your project:

```shell
pixi workspace channel prepend hydrocomputing
pixi add phreeqpy
```

The channel `hydrocomputing` has to come first, because conda-forge has an old version of
PhreeqPy.

Continue with the [tutorial for IPhreeqc](iphreeqc.ipynb).

## Notes for macOS

With pip, you need macOS 15 or later, because `phreeqcrm` from PyPI does. For older
versions, use the conda package.

:::{warning}
Do not mix the two sources. If `phreeqcrm` comes from PyPI and NumPy or Matplotlib from
conda-forge, Python can end with `OMP: Error #15`, because two copies of the OpenMP
library are loaded. Install either everything with pip or everything with conda or Pixi.
:::

## Notes for Windows

Only the [COM server](api.md#com-server) needs the package `pywin32`. pip installs it
together with PhreeqPy, but conda does not.

## If `phreeqcrm` is not available

PhreeqPy gets PHREEQC from the package `phreeqcrm`. If the installation fails because
there is no `phreeqcrm` for your platform, use [PhreeqPy-Slim](slim.md).
