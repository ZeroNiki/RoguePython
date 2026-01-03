import os
import sys
sys.path.insert(0, os.path.abspath("../presentation"))
sys.path.insert(0, os.path.abspath("../domain/character"))
sys.path.insert(0, os.path.abspath("../domain/world"))
sys.path.insert(0, os.path.abspath("../domain"))
sys.path.insert(0, os.path.abspath("../dataLayer"))
sys.path.insert(0, os.path.abspath('..'))
# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'Roguelike 1980'
copyright = '2026, nellaror, madgeker'
author = 'nellaror, madgeker'
release = 'v0.1'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [ 
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",          # Google / NumPy style docstrings
    "sphinx_autodoc_typehints",
    "myst_parser",                  # Markdown support
]

templates_path = ['_templates']
exclude_patterns = []

language = 'ru'

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'alabaster'
html_static_path = ['_static']
