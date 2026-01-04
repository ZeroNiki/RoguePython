import os
import sys
sys.path.insert(0, os.path.abspath(".."))

# Если хочешь точечно
sys.path.insert(0, os.path.abspath("../presentation"))
sys.path.insert(0, os.path.abspath("../domain"))
sys.path.insert(0, os.path.abspath("../dataLayer"))
# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'Rogue 1980'
copyright = '2026, nellaror, madgeker'
author = 'nellaror, madgeker'
release = 'v0.1'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

# -- Extensions -------------------------------------------------------------
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",          # Google/NumPy style docstrings
    "sphinx_autodoc_typehints",     # автоподстановка типов
    "myst_parser",                  # Markdown support
]


templates_path = ['_templates']
exclude_patterns = []

language = 'ru'

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'alabaster'
html_static_path = ['_static']
