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

## PhreeqPy-Slim

The package `phreeqpy-slim` contains the same code and databases as `phreeqpy` but
installs no other package. Use it if there is no `phreeqcrm` for your platform, for
example on a 32-bit Raspberry Pi, or if you only want to work with your own IPhreeqc
library. It does not support PhreeqcRM.

    pip install phreeqpy-slim

Install only one of the two packages, because both contain the same files. To switch,
uninstall the other one first:

    pip uninstall phreeqpy
    pip install phreeqpy-slim

PhreeqPy-Slim needs an IPhreeqc library. See which ones are available for your
platform and download the newest one:

    phreeqpy list
    phreeqpy download

This prints the path of the library and how to use it. If there is none for your
platform, compile it from the
[source code of IPhreeqc](https://github.com/phreeqc-dev/iphreeqc/releases) and use
its path:

    phreeqc = IPhreeqc(dll_path="/path/to/libiphreeqc.so")

For some platforms, the newest library is IPhreeqc 3.7.3. It cannot read some of the
included databases, such as `phreeqc.dat`. Load `wateq4f.dat` instead:

    from phreeqpy.databases import get_database_path

    phreeqc.load_database(get_database_path("wateq4f.dat"))

The command `phreeqpy info` shows which library and database are used. Everything in
this section except the installation also works with `phreeqpy`.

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
