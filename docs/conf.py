"""Конфигурация Sphinx для документации NEON SERPENT."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

project = "NEON SERPENT"
author = "Участники проекта NEON SERPENT"
copyright = "2026, " + author
release = "1.0"
language = "ru"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
]

exclude_patterns = ["_build"]

html_theme = "sphinx_rtd_theme"
