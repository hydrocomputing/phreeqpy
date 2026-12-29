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

PhreeqPy needs Python 3.13 or later. Install it with everything for IPhreeqc and
PhreeqcRM from PyPI:

    pip install phreeqpy

On macOS, this needs version 15 or later. The examples also need `matplotlib`.

Or install the conda package:

    conda install -c hydrocomputing phreeqpy

or

    mamba install -c hydrocomputing phreeqpy

For pixi add this to your `pixi.toml`:

    [dependencies]
    phreeqpy = { version = "*", channel = "hydrocomputing" }

## Using IPhreeqc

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

This uses the included database `phreeqc.dat` and prints `[['pH'], [7.0]]`.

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
The included databases come with the
[notice of the USGS](https://github.com/hydrocomputing/phreeqpy/blob/main/NOTICE-PHREEQC).
