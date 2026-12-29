"""
PhreeqPy.

Collection of Python tools to work with
[PHREEQC](https://www.usgs.gov/software/phreeqc-version-3).
"""

from importlib.metadata import PackageNotFoundError, version

# The same code is in two packages. PhreeqPy-Slim does not install other packages.
try:
    PACKAGE = "phreeqpy"
    __version__ = version(PACKAGE)
except PackageNotFoundError:
    PACKAGE = "phreeqpy-slim"
    __version__ = version(PACKAGE)
