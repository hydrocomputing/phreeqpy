# PhreeqPy: Python Tools for PHREEQC

PhreeqPy is a collection of Python tools to work with
[PHREEQC](https://www.usgs.gov/software/phreeqc-version-3).

It provides access to the
[IPhreeqc](https://www.usgs.gov/software/phreeqc-version-3)
interface without the need to run a COM server and therefore also works on
non-Windows systems.
IPhreeqc is described in more detail in this
[publication](http://www.sciencedirect.com/science/article/pii/S0098300411000653).
This
[publication at the conference MODFLOW and More 2011](http://igwmc.mines.edu/conference/schedule.html)
demonstrates with an example how PhreeqPy works.

Starting from version 0.6, PhreeqPy supports
[PhreeqcRM](https://water.usgs.gov/water-resources/software/PHREEQC/PhreeqcRM_AbstractAWR.pdf).
See `examples/phreeqcrm/advect.py` for a usage example for PhreeqcRM.

## Installation

Install PhreeqPy with the IPhreeqc interface from PyPI:

    pip install phreeqpy

PhreeqcRM needs two more packages and Python 3.11 or later:

    pip install phreeqpy phreeqcrm pandas

The example also needs `matplotlib`.

The conda package includes everything for IPhreeqc and PhreeqcRM:

    conda install -c hydrocomputing phreeqpy

or

    mamba install -c hydrocomputing phreeqpy

For pixi add this to your `pixi.toml`:

    [dependencies]
    phreeqpy = { version = "*", channel = "hydrocomputing" }

## Creating PHREEQC input

The package `phreeqpy.input` creates PHREEQC input from Python objects. It is
experimental and supports only the keywords `ADVECTION` and
`EQUILIBRIUM_PHASES`.

## Contributing

Contributions are welcome. See
[CONTRIBUTING.md](https://github.com/hydrocomputing/phreeqpy/blob/main/CONTRIBUTING.md).

## License

PhreeqPy uses the
[BSD-3-Clause license](https://github.com/hydrocomputing/phreeqpy/blob/main/LICENSE).
The included IPhreeqc libraries come with the
[notice of the USGS](https://github.com/hydrocomputing/phreeqpy/blob/main/NOTICE-PHREEQC).
