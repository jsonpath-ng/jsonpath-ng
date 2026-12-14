import pathlib
import tomllib

# General configuration
# ---------------------

# The suffix of source filenames.
source_suffix = {".rst": "restructuredtext"}

# The main toctree document.
master_doc = "index"

# General information about the project.
project = "jsonpath-ng"
copyright = "2013, jsonpath-ng contributors"

# Extract the project version.
pyproject_ = pathlib.Path(__file__).parent.parent / "pyproject.toml"
info_ = tomllib.loads(pyproject_.read_text())
version = release = info_["project"]["version"]

# The name of the Pygments (syntax highlighting) style to use.
pygments_style = "sphinx"

# Don't show "Powered by" text.
html_show_sphinx = False

nitpicky = True

extensions = [
    "sphinx.ext.autodoc",
    "sphinx_issues",
]

# `sphinx.ext.autodoc` configuration
# ----------------------------------

# Document members in the order they appear in the source code.
autodoc_member_order = "bysource"

# `sphinx_issues` configuration
# -----------------------------

issues_github_path = "jsonpath-ng/jsonpath-ng"


# HTML theme configuration
# ------------------------

html_theme = "alabaster"
html_theme_options = {
    # Link to GitHub
    "github_user": "jsonpath-ng",
    "github_repo": "jsonpath-ng",
    "github_button": True,
    "github_type": "star",
    "github_count": False,
}

# Alabaster's default sidebars, plus the headings of the current page.
html_sidebars = {
    "**": [
        "about.html",
        "searchfield.html",
        "localtoc.html",
        "navigation.html",
        "relations.html",
        "donate.html",
    ],
}

# Don't copy source .rst files into the built documentation.
html_copy_source = False
