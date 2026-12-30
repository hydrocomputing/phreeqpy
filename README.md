# PhreeqPy: Python Tools for PHREEQC

PhreeqPy gives Python access to the geochemical simulation program
[PHREEQC](https://www.usgs.gov/software/phreeqc-version-3) of the USGS:

* IPhreeqc runs PHREEQC input and returns the results, without files.
* PhreeqcRM calculates the reactions in many cells for transport models.

It runs on Linux, macOS, and Windows.

**[Documentation](https://phreeqpy.readthedocs.io/)** with tutorials for both

## Installation

PhreeqPy needs Python 3.11 or later. PHREEQC and its databases are included, and there is
nothing to configure. Install it from PyPI:

    pip install phreeqpy

or as a conda package:

    conda install -c conda-forge phreeqpy

or with [Pixi](https://pixi.sh), in the directory of your project:

    pixi add phreeqpy

## Example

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

## Special needs

You can also use
[other databases](https://phreeqpy.readthedocs.io/page/databases.html),
[another version of PHREEQC](https://phreeqpy.readthedocs.io/page/libraries.html), or
[PhreeqPy-Slim](https://phreeqpy.readthedocs.io/page/slim.html), a package without
dependencies for your own IPhreeqc library. All of this is optional.

## Publications

* Charlton S.R., Parkhurst D.L. (2011)
  [Modules based on the geochemical model PHREEQC for use in scripting and programming languages](https://doi.org/10.1016/j.cageo.2011.02.005),
  Computers & Geosciences, 37(10), 1653-1663. It describes IPhreeqc.
* Müller M., Parkhurst D.L., Charlton S.R. (2011)
  [Programming PHREEQC Calculations with C++ and Python - A Comparative Study](https://www.phreeqpy.com/Mueller_etal_MODFLOWandMORE2011_Proceedings.pdf),
  MODFLOW and More 2011, Proceedings, 632-636. It uses PhreeqPy for a transport model.

## Contributing

Contributions are welcome. See
[CONTRIBUTING.md](https://github.com/hydrocomputing/phreeqpy/blob/main/CONTRIBUTING.md).

## License

PhreeqPy uses the
[BSD-3-Clause license](https://github.com/hydrocomputing/phreeqpy/blob/main/LICENSE).
The included databases come with the
[notice of the USGS](https://github.com/hydrocomputing/phreeqpy/blob/main/NOTICE-PHREEQC).
