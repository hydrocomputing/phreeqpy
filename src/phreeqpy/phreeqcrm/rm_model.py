"""
PhreeqcRM from Python.

Based on `phreeqcrm`
"""

import os
from typing import ClassVar

import numpy as np
import pandas as pd
import phreeqcrm


class BMIPhreeqcRM(phreeqcrm.BMIPhreeqcRM):
    """The class `BMIPhreeqcRM` of the package `phreeqcrm` with a short `repr`."""

    def __repr__(self):
        return f"{self.__class__.__name__}()"


class RMVariable:
    """A variable of PhreeqcRM."""

    def __init__(
        self,
        rm_inst,
        name,
        is_input=False,
        is_output=False,
        is_read_only=False,
        is_pointable=False,
        is_in_only=False,
    ):
        self._rm_inst = rm_inst
        self.name = name
        self.is_input = is_input
        self.is_output = is_output
        self.is_read_only = is_read_only
        self.is_pointable = is_pointable
        self._is_in_only = is_in_only
        self._value = []

    @property
    def unit(self):
        """Unit of the value, such as `mol/L`."""
        return self._rm_inst.get_var_units(self.name)

    @property
    def value(self):
        """Current value, either a scalar or a 1d NumPy array.

        It is `None` for variables that can only be set.
        """
        if self._is_in_only:
            return None
        if self.is_pointable:
            self._value = self._rm_inst.get_value_ptr(self.name)
        else:
            self._value = self._rm_inst.get_value(self.name, self._value)
        if isinstance(self._value, list):
            self._value = np.array(self._value)
        if len(self._value) == 1:
            return self._value[0]
        return self._value

    def __repr__(self):
        return f"{self.__class__.__name__}({self._rm_inst, self.name})"

    def _repr_html_(self):
        df = pd.DataFrame(
            {
                "": [
                    self.name,
                    _make_value_repr(obj=self, names=["value"])[0],
                    self.unit,
                    self.is_input,
                    self.is_output,
                    self.is_read_only,
                    self.is_pointable,
                ]
            },
            index=[
                "name",
                "value",
                "unit",
                "is_input",
                "is_output",
                "is_read_only",
                "is_pointable",
            ],
        )
        df.index.name = self.__class__.__name__
        return df._repr_html_()


class RMVariables:
    """All variables of PhreeqcRM.

    `rm_variables["Porosity"]` and `rm_variables.Porosity` return the same
    `RMVariable`. The attribute `names` contains all names.
    """

    def __init__(self, rm_inst):
        self._rm_inst = rm_inst
        self._input_var_names = set(self._rm_inst.get_input_var_names())
        self._output_var_names = set(self._rm_inst.get_output_var_names())
        self._readonly_var_names = set(self._rm_inst.get_readonly_var_names())
        self._pointable_var_names = set(self._rm_inst.get_pointable_var_names())
        self._in_only_names = self._input_var_names - self._output_var_names
        self.names = (
            self._input_var_names
            | self._output_var_names
            | self._readonly_var_names
            | self._pointable_var_names
        )
        self._variables = {}

    def __getattr__(self, name):
        try:
            return self[name]
        except NameError as err:
            raise AttributeError(err.args[0]) from err

    def __getitem__(self, name):
        if name not in self.names:
            msg = "\n".join(
                [
                    f"variable name {name} not available",
                    "see `self.names` for available names",
                ]
            )
            raise NameError(msg)
        variable = RMVariable(
            self._rm_inst,
            name,
            is_input=name in self._input_var_names,
            is_output=name in self._output_var_names,
            is_read_only=name in self._readonly_var_names,
            is_pointable=name in self._pointable_var_names,
            is_in_only=name in self._in_only_names,
        )
        return self._variables.setdefault(name, variable)

    def _repr_html_(self):
        names = sorted(self.names)
        objects = [getattr(self, name) for name in names]
        df = pd.DataFrame(
            {
                "unit": [obj.unit for obj in objects],
                "value": _make_value_repr(obj=self, names=names),
                "is_input": [obj.is_input for obj in objects],
                "is_output": [obj.is_output for obj in objects],
                "is_read_only": [obj.is_read_only for obj in objects],
                "is_pointable": [obj.is_pointable for obj in objects],
            }
        )
        df.index = names
        df.index.name = "Name"
        return df._repr_html_()

    def __repr__(self):
        return f"{self.__class__.__name__}({self._rm_inst})"


class Concentrations:
    """Concentrations of all components in all cells.

    `concentrations["Cl"]` is the array with the values of all cells for one
    component, and `values_2d` the array for all components, one row for each.
    Changing these arrays has no effect on the reactions until
    `PhreeqcRMModel.write_conc_back()` is called.
    """

    def __init__(self, model):
        self._model = model
        self.names = self._model.component_names
        self.values_1d = self._model.rm_variables["Concentrations"].value
        self.values_2d = self.values_1d.reshape(
            len(self._model.component_names), self._model.number_of_cells
        )
        self._indices = {name: index for index, name in enumerate(self.names)}

    def __getitem__(self, name):
        return self.values_2d[self._indices[name]]

    def __setitem__(self, name, values):
        assert self[name].shape == values.shape
        self.values_2d[self._indices[name]] = values

    def to_dataframe(self):
        """Return a data frame with one column for each component."""
        return pd.DataFrame(data=self.values_2d.T, columns=self._model.component_names)

    def _repr_html_(self):
        return self.to_dataframe()._repr_html_()


class PhreeqcRMModel:
    """A reaction model for many cells, calculated with PhreeqcRM.

    `yaml_file_name` is a file with the settings of the model, as written by
    `phreeqcrm.YAMLPhreeqcRM`. If `auto_update` is true, this already runs a first
    time step.

    The attribute `rm` offers all methods of PhreeqcRM.
    """

    _exclude_from_molalities: ClassVar[list] = ["Charge"]

    def __init__(self, yaml_file_name, auto_update=True):
        self.yaml_file_name = yaml_file_name
        self.rm = BMIPhreeqcRM()
        self.rm.initialize(os.fspath(yaml_file_name))
        self.rm_variables = RMVariables(self.rm)
        self.component_names = self.rm.GetComponents()
        assert len(self.component_names) == self.rm.get_value_ptr("ComponentCount")[0]
        self._molality_names = [
            name
            for name in self.component_names
            if name not in self._exclude_from_molalities
        ]
        self.number_of_cells = self.rm.get_value_ptr("GridCellCount")[0]
        self.concentrations = Concentrations(self)
        if auto_update:
            self.update()

    def __repr__(self):
        return f"{self.__class__.__name__}({self.yaml_file_name!r})"

    @property
    def _rm(self):
        # The former name of `rm`, still used by rtmf6
        return self.rm

    @property
    def molalities(self):
        """Molalities of all components in all cells as a data frame.

        The same conditions as for `get_molality()` apply.
        """
        return pd.DataFrame(
            {name: self.get_molality(name) for name in self._molality_names}
        )

    def get_molality(self, component_name):
        """Return the total molality of one component in all cells.

        Call `update()` at least once before, and do not switch off `AddOutputVars`
        or `SolutionTotalMolalities` in the YAML file. Otherwise, PhreeqcRM ends the
        Python process.
        """
        if component_name not in self._molality_names:
            msg = "\n".join(
                [
                    f'no such component "{component_name}"',
                    "allowed components are:",
                    ", ".join(self._molality_names),
                ]
            )
            raise NameError(msg)
        return self.rm.get_value(
            f"solution_total_molality_{component_name}",
            np.empty(self.number_of_cells),
        )

    def update(self):
        """Run the reactions for one time step.

        This replaces changed concentrations, unless `write_conc_back()` was called
        before.
        """
        self.rm.update()

    def write_conc_back(self):
        """Use the changed `concentrations` in the next `update()`."""
        self.rm.set_value("Concentrations", self.concentrations.values_1d)

    def get_initial_concentrations(self, solution_number):
        """
        Return the concentrations of a solution from the PHREEQC input.

        The result is a dictionary with the names of the components as keys.
        Raises `ValueError` if the solution is not defined.
        """
        init_concs = self.rm.InitialPhreeqc2Concentrations([solution_number])
        # For an unknown solution, PhreeqcRM returns NaN, but for a negative number
        # the concentrations of another solution.
        if solution_number < 0 or np.isnan(init_concs).any():
            msg = f"solution {solution_number} is not defined"
            raise ValueError(msg)
        return {
            name: float(value)
            for name, value in zip(self.component_names, init_concs, strict=False)
        }


def _make_value_repr(obj, names):
    values = []
    for name in names:
        try:
            value = getattr(obj, name).value
        except AttributeError:
            value = getattr(obj, name)
        if value is None or len(value.shape) == 0:
            values.append(value)
        else:
            values.append(f"{value.shape}, {value.dtype}")
    return values
