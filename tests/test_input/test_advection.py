# -*- coding: utf-8 -*-

import pytest

import helpers
from phreeqpy.input import keywords


def test_advection_all():
    code = helpers.cut_code("""
    ADVECTION
        -cells 5
        -shifts 30
        -time_step 10000000.0
        -initial_time 1.0
        -print_cells 1-3 5
        -print_frequency 5
        -punch_cells 3-5
        -punch_frequency 5
        -warnings True""")
    adv = keywords.Advection()
    adv.cells = 5
    adv.shifts = 30
    adv.time_step = 1e7
    adv.initial_time = 1.0
    adv.print_cells = "1-3 5"
    adv.warnings = True
    adv.print_frequency = 5
    adv.punch_cells = "3-5"
    adv.punch_frequency = 5
    helpers.show_code(code, adv, whitespace_fill=".")
    assert str(adv) == code


def test_advection_wrong_identifier():
    adv = keywords.Advection()
    pytest.raises(NameError, setattr, adv, "wrong", 5)


def test_advection_instances_are_independent():
    first = keywords.Advection()
    second = keywords.Advection()
    first.cells = 5
    second.cells = 7
    assert first.cells.value == 5
    assert second.cells.value == 7


def test_advection_value_can_only_be_set_once():
    adv = keywords.Advection()
    adv.cells = 5
    with pytest.raises(AttributeError):
        adv.cells = 6


def test_advection_has_no_number_after_other_keyword():
    keywords.EquilibriumPhases()
    adv = keywords.Advection()
    with pytest.raises(NameError):
        adv.number = 1


def test_advection_writes_only_given_identifiers():
    adv = keywords.Advection()
    adv.cells = 3
    adv.shifts = 2
    assert str(adv) == "ADVECTION\n    -cells 3\n    -shifts 2"
