"""Each PHREEQC keyword lives in one module.

Each model with the name of the keyword has one
class also with the name of the keyword.
"""

from phreeqpy.input.keywords.advection import Advection as Advection
from phreeqpy.input.keywords.equilibrium_phases import (
    EquilibriumPhases as EquilibriumPhases,
)
