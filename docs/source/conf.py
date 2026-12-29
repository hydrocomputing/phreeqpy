"""Sphinx configuration."""

from importlib.metadata import version as get_version

project = "PhreeqPy"
author = copyright = "Mike Müller"
release = version = get_version("phreeqpy")

extensions = [
    "myst_nb",
    "sphinx.ext.autodoc",
    "sphinx_autodoc_typehints",
    "sphinx_copybutton",
    "sphinx_design",
]
myst_enable_extensions = ["colon_fence", "dollarmath"]
myst_heading_anchors = 3
# Docstrings use single backticks for code
default_role = "code"

# Copy only the code from examples with prompts
copybutton_exclude = ".linenos, .gp, .go"

html_theme = "furo"
# Shown on every page
html_title = f"{project} {release}"
html_favicon = "_static/phreeqpy.ico"
html_static_path = ["_static"]
html_css_files = ["notebooks.css"]

nb_execution_mode = "auto"
nb_execution_raise_on_error = True
# On a new machine, Matplotlib first searches for fonts, which can take a while.
nb_execution_timeout = 300
