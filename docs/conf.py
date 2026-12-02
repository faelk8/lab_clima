"""Configuração do portal Sphinx do ClimateWatch."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

project = "ClimateWatch"
author = "Rafael"
copyright = "2026, Rafael"
root_doc = "index"
language = "pt_BR"
extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinxcontrib.mermaid",
]
source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
myst_enable_extensions = ["colon_fence", "deflist", "fieldlist"]
myst_fence_as_directive = ["mermaid"]
myst_heading_anchors = 3
exclude_patterns = [
    "_build",
    "evidence/*",
    "learning-notes.md",
    "plan.md",
    "planning",
    "linkedin*",
]
autodoc_typehints = "none"
autodoc_member_order = "bysource"
autoclass_content = "both"
nitpicky = True
nitpick_ignore_regex = [
    ("py:class", r"(datetime|pathlib|collections)\..*"),
    ("py:class", r"climatewatch\.infrastructure\..*"),
]
html_theme = "alabaster"
html_title = "ClimateWatch — documentação do laboratório"
html_static_path = []
mermaid_version = "11.12.0"
