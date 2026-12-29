# PhreeqPy: Python Tools for PHREEQC

PhreeqPy gives Python access to the geochemical simulation program
[PHREEQC](https://www.usgs.gov/software/phreeqc-version-3) of the USGS. It runs on
Linux, macOS, and Windows.

:::{note}
This documentation describes version 0.7.0, which is not released yet.
:::

## Quick start

Install PhreeqPy:

```shell
pip install phreeqpy
```

Run PHREEQC:

```python
from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc

phreeqc = IPhreeqc(auto_load_database=True)
phreeqc.run_string("""
SOLUTION 1
SELECTED_OUTPUT
    -reset false
    -pH
END
""")
print(phreeqc.get_selected_output_array())
```

```text
[['pH'], [7.0]]
```

That is all. PHREEQC and its databases are included, and **there is nothing to
configure**.

## Learn more

::::{grid} 1 2 2 2
:gutter: 3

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

:::{grid-item-card} Installation
:link: installation
:link-type: doc

With pip, conda, or Pixi
:::

:::{grid-item-card} API
:link: api
:link-type: doc

All classes and functions
:::
::::

## Special needs

Most users do not need these pages. They help you if you want to

* use [another database](databases.md), included or your own
* use [a certain version of PHREEQC](libraries.md), for example to reproduce older results
* set the library or the database [for all your programs](settings.md)
* install PhreeqPy [without any other package](slim.md)

## Contact

Please report bugs and ideas as
[GitHub issues](https://github.com/hydrocomputing/phreeqpy/issues). For questions, there
is a [mailing list](https://groups.google.com/g/phreeqpy-users).

```{toctree}
:hidden:
:caption: Getting started

installation
iphreeqc
phreeqcrm
```

```{toctree}
:hidden:
:caption: Special needs (optional)

databases
libraries
settings
slim
command-line
input
```

```{toctree}
:hidden:
:caption: Reference

api
changelog
```
