"""Work with PhreeqcRM."""

from importlib.util import find_spec

from phreeqpy._install import get_install_advice

for _name in ("phreeqcrm", "pandas"):
    if find_spec(_name) is None:
        raise ModuleNotFoundError(get_install_advice(_name), name=_name)
