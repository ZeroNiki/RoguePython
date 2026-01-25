import os
import sys

sys.path.insert(0, os.path.abspath(".."))
sys.path.insert(0, os.path.abspath("../dataLayer"))
sys.path.insert(0, os.path.abspath("../presentation"))
sys.path.insert(0, os.path.abspath("../domain"))
sys.path.insert(0, os.path.abspath("../domain/world"))
sys.path.insert(0, os.path.abspath("../domain/entities"))
sys.path.insert(0, os.path.abspath("../domain/entities/items/"))
sys.path.insert(0, os.path.abspath("../domain/entities/enemies/"))
sys.path.insert(0, os.path.abspath("../domain/entities/enemies/AI"))
# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'ROGUE 1980'
copyright = '2026, nellaror, madgeker'
author = 'nellaror, madgeker'
release = 'v1.0'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx_autodoc_typehints",
    "myst_parser",
]


templates_path = ['_templates']
exclude_patterns = []

language = 'ru'

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'alabaster'
html_static_path = ['_static']
