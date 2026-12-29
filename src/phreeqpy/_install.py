"""Advice for users who miss a package."""

from phreeqpy import PACKAGE


def get_install_advice(missing: str) -> str:
    """Return how to install a missing package that `phreeqpy` requires."""
    if PACKAGE == "phreeqpy-slim":
        # Both packages contain the same files, so only one can be installed.
        return (
            f"`{missing}` is not part of PhreeqPy-Slim. Replace it by PhreeqPy: "
            "first `pip uninstall phreeqpy-slim`, then `pip install phreeqpy`."
        )
    return f"The package `{missing}` is missing. Please install it."
