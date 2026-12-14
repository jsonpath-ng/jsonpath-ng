``requirements/``
#################

This directory contains the files that manage dependencies for the project.

At the time of writing, Poetry supports discrete dependency groups
but always resolves dependencies coherently across all groups.
However, in some cases, dependencies do not need to be coherently resolved;
for example, Sphinx's dependencies do not need to be resolved
together with the test suite's dependencies.

Each subdirectory in this directory contains a ``pyproject.toml`` file
with purpose-specific dependencies listed.


How it's used
=============

Tox is configured to use the exported ``requirements*.txt`` files as needed.

Read the Docs is configured to use ``requirements/docs/requirements.txt``.
This helps ensure reproducible documentation builds.

The GitHub Actions publishing workflow uses ``requirements/build/requirements-build.txt``
to install build dependencies, which helps ensure reproducible package builds
and protects release builds against tampered packages.


How it's updated
================

A tox label, ``update``, ensures that dependencies can be easily updated,
and that ``requirements*.txt`` files are consistently re-exported.

This can be invoked by running:

..  code-block::

    tox run -m update


How to add dependencies
=======================

New dependencies can be added to a given subdirectory's ``pyproject.toml``
by manually modifying the file.

Then, the dependencies must be recalculated and exported:

..  code-block::

    tox run -m update
