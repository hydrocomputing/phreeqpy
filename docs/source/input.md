# Creating PHREEQC input

:::{warning}
The package `phreeqpy.input` is experimental and can change in any version. It supports
only the keywords `ADVECTION` and `EQUILIBRIUM_PHASES`. For everything else, write the
input as a string.
:::

The package creates PHREEQC input from Python objects. It checks names and types when you
set a value. Convert the object to a string to get the input:

```python
from phreeqpy.input import keywords

advection = keywords.Advection()
advection.cells = 5
advection.shifts = 30
advection.punch_cells = "3-5"
print(advection)
```

```text
ADVECTION
    -cells 5
    -shifts 30
    -punch_cells 3-5
```

Each identifier, such as `cells`, can be set only once. Create a new object to change it.

Keywords with data lines have the method `add_data_line()`:

```python
phases = keywords.EquilibriumPhases()
phases.number = "1-5"
phases.add_data_line(phase_name="Calcite", saturation_index=0.0, amount=1.0)
phases.add_data_line(phase_name="CO2(g)", saturation_index=-3.5, amount=10.0)
print(phases)
```

```text
EQUILIBRIUM_PHASES 1-5
    Calcite 0.0 1.0
    CO2(g) -3.5 10.0
```

Write numbers such as the saturation index with a decimal point. Integers are not
accepted there.
