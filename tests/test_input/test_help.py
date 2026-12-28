from phreeqpy.input import keywords, phreeqpy_help


def test_general_help(capsys):
    phreeqpy_help()
    assert 'PHREEQC keywords' in capsys.readouterr().out


def test_keyword_help(capsys):
    phreeqpy_help(keywords.Advection(), verbose=True)
    out = capsys.readouterr().out
    assert 'ADVECTION' in out
    assert 'punch_frequency:' in out


def test_verbose_help_for_keyword_without_identifiers(capsys):
    phreeqpy_help(keywords.EquilibriumPhases(), verbose=True)
    assert 'EQUILIBRIUM_PHASES' in capsys.readouterr().out


def test_identifier_help(capsys):
    phreeqpy_help(keywords.Advection().cells)
    out = capsys.readouterr().out
    assert 'cells' in out
    assert 'PositiveInteger' in out
