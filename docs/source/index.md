# PhreeqPy: Python Tools for PHREEQC

PhreeqPy gives Python access to the geochemical simulation program
[PHREEQC](https://www.usgs.gov/software/phreeqc-version-3) of the USGS. It runs on
Linux, macOS, and Windows.

:::{note}
This documentation describes version 0.7.0, which is not released yet.
:::

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Installation
:link: installation
:link-type: doc

The packages `phreeqpy` and `phreeqpy-slim`
:::

:::{grid-item-card} IPhreeqc
:link: iphreeqc
:link-type: doc

Tutorial: run PHREEQC input and read the results
:::

:::{grid-item-card} PhreeqcRM
:link: phreeqcrm
:link-type: doc

Tutorial: reactions in many cells for transport models
:::

:::{grid-item-card} IPhreeqc library
:link: libraries
:link-type: doc

Use, download, or compile a certain version of PHREEQC
:::

:::{grid-item-card} Databases
:link: databases
:link-type: doc

Included databases and your own ones
:::

:::{grid-item-card} API
:link: api
:link-type: doc

All classes and functions
:::
::::

## Contact

Please report bugs and ideas as
[GitHub issues](https://github.com/hydrocomputing/phreeqpy/issues). For questions, there
is a [mailing list](https://groups.google.com/g/phreeqpy-users).

```{toctree}
:hidden:
:caption: Tutorials

iphreeqc
phreeqcrm
```

```{toctree}
:hidden:
:caption: Guides

installation
libraries
databases
command-line
input
```

```{toctree}
:hidden:
:caption: Reference

api
changelog
```
