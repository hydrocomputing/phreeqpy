import shutil
from pathlib import Path

import numpy as np
import pytest

from phreeqpy.iphreeqc.phreeqc_dll import IPhreeqc
from phreeqpy.phreeqcrm.rm_model import BMIPhreeqcRM, PhreeqcRMModel

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/phreeqcrm"
COMPONENTS = ("H", "O", "Charge", "Ca", "Cl", "K", "N", "Na")
ADVECTION = """
ADVECTION
    -cells 40
    -shifts 100
    -punch_cells 40
    -punch_frequency 1
SELECTED_OUTPUT
    -reset false
    -totals Na Cl K Ca
END
"""


@pytest.fixture
def model(tmp_path, monkeypatch):
    """The advection example, in a directory of its own."""
    for name in ("ex11-advect.yaml", "advect.pqi", "phreeqc.dat"):
        shutil.copy(EXAMPLE / name, tmp_path)
    # The YAML file names the other files without a directory.
    monkeypatch.chdir(tmp_path)
    return PhreeqcRMModel("ex11-advect.yaml")


def test_rm(model):
    assert isinstance(model.rm, BMIPhreeqcRM)
    assert model.rm.GetGridCellCount() == 40


def test_private_rm_for_rtmf6(model):
    assert model._rm is model.rm


def test_model(model):
    assert model.component_names == COMPONENTS
    assert model.number_of_cells == 40
    assert repr(model) == "PhreeqcRMModel('ex11-advect.yaml')"


def test_missing_yaml_file():
    with pytest.raises(RuntimeError, match=r"missing\.yaml"):
        PhreeqcRMModel("missing.yaml")


def test_no_yaml_file():
    with pytest.raises(TypeError):
        PhreeqcRMModel(None)


def test_molalities(model):
    molalities = model.molalities
    assert tuple(molalities.columns) == ("H", "O", "Ca", "Cl", "K", "N", "Na")
    assert len(molalities) == 40
    for name, value in {"Na": 0.001, "K": 0.0002, "N": 0.0012}.items():
        assert molalities[name].to_numpy() == pytest.approx(value)


def test_molality_is_a_copy(model):
    before = model.get_molality("Cl")
    model.concentrations["Cl"][:] = 0.5
    model.write_conc_back()
    model.update()
    assert model.get_molality("Cl") == pytest.approx(0.5, rel=0.1)
    assert before == pytest.approx(0)


@pytest.mark.parametrize("name", ["Xx", "Charge"])
def test_unknown_molality(model, name):
    with pytest.raises(NameError, match="no such component"):
        model.get_molality(name)


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        (0, {"Ca": 5.98214e-4, "Cl": 1.196429e-3, "Na": 0}),
        (1, {"Ca": 0, "Cl": 0, "Na": 9.96999e-4}),
    ],
)
def test_initial_concentrations(model, number, expected):
    concentrations = model.get_initial_concentrations(number)
    assert tuple(concentrations) == COMPONENTS
    for name, value in expected.items():
        assert concentrations[name] == pytest.approx(value, rel=1e-4)


@pytest.mark.parametrize("number", [99, -1])
def test_undefined_solution(model, number):
    with pytest.raises(ValueError, match=f"solution {number} is not defined"):
        model.get_initial_concentrations(number)


def test_path_as_yaml_file(model):
    path = Path("ex11-advect.yaml")
    other = PhreeqcRMModel(path)
    assert other.number_of_cells == 40
    assert other.yaml_file_name == path


def test_concentrations_are_live(model):
    # rtmf6 writes into the array.
    model.concentrations["Cl"][:] = 0.5
    pointer = model.rm.get_value_ptr("Concentrations")
    assert np.shares_memory(model.concentrations.values_1d, pointer)
    assert pointer.reshape(8, 40)[COMPONENTS.index("Cl")] == pytest.approx(0.5)


def test_write_conc_back(model):
    sodium = model.concentrations["Na"].copy()
    model.concentrations["Cl"] = np.full(40, 0.5)
    model.write_conc_back()
    written = np.array(model.rm.GetConcentrations()).reshape(8, 40)
    assert written[COMPONENTS.index("Cl")] == pytest.approx(0.5)
    assert written[COMPONENTS.index("Na")] == pytest.approx(sodium)


def test_concentrations_to_dataframe(model):
    data = model.concentrations.to_dataframe()
    assert data.shape == (40, 8)
    assert tuple(data.columns) == COMPONENTS
    assert data["Na"].to_numpy() == pytest.approx(model.concentrations["Na"])
    assert "Charge" in model.concentrations._repr_html_()


def test_variables(model):
    variables = model.rm_variables
    for name in variables.names:
        assert name in variables[name]._repr_html_()
        assert name in repr(variables[name])
        assert name in variables._repr_html_()
    assert variables.Time is variables["Time"]
    assert variables.Time.unit == "s"
    assert variables.Time.value == 0


def test_input_only_variable(model):
    assert model.rm_variables["DensityUser"].value is None


def test_unknown_variable(model):
    with pytest.raises(NameError, match="not available"):
        model.rm_variables["nope"]
    with pytest.raises(AttributeError, match="not available"):
        _ = model.rm_variables.nope
    assert not hasattr(model.rm_variables, "nope")


def test_advection_like_iphreeqc(model):
    names = ("Na", "Cl", "K", "Ca")
    boundary = list(model.get_initial_concentrations(0).values())
    outflow = []
    for _ in range(100):
        model.update()
        data = model.concentrations.values_2d
        data[:, 1:] = data[:, :-1].copy()
        data[:, 0] = boundary
        model.write_conc_back()
        outflow.append([model.get_molality(name)[-1] for name in names])

    phreeqc = IPhreeqc()
    phreeqc.load_database("phreeqc.dat")
    solutions = Path("advect.pqi").read_text(encoding="utf-8")
    solutions = solutions.replace("SOLUTION 1\n", "SOLUTION 1-40\n")
    solutions = solutions.replace("EXCHANGE 1\n", "EXCHANGE 1-40\n")
    phreeqc.run_string(solutions + ADVECTION)
    expected = np.array(phreeqc.get_selected_output_array()[-100:], dtype=float)

    # The molalities are those before the shift of the same step.
    difference = np.abs(np.array(outflow)[1:] - expected[:-1]).max(axis=0)
    assert difference[names.index("Cl")] < 1e-9
    # At the sharp fronts, the exchange differs slightly.
    assert difference.max() < 1.5e-4
