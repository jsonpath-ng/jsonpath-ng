jsonpath-ng
###########

jsonpath-ng is a JSONPath library for Python
that aims to be standards compliant, as defined in :rfc:`9535`.

---------------------------------------------------------------------------

jsonpath-ng selects values from JSON-like data, and it can update and remove them.
Its expressions are first-class objects
that are easy to analyze, transform, parse, print, and extend.

Install it with pip:

..  code-block:: shell

    pip install --upgrade jsonpath-ng


Where to start
==============

:doc:`Tutorials <tutorials/index>`
    Lessons that introduce jsonpath-ng step by step.
    Start here if you are new to the library.

:doc:`How-to guides <how-to/index>`
    Steps for accomplishing specific goals,
    such as selecting values, filtering by conditions, and handling untrusted input.

:doc:`Reference <reference/index>`
    Descriptions of the parsers, expressions, exceptions, and query syntax.

:doc:`Explanation <explanation/index>`
    Background on how jsonpath-ng works and why it works that way,
    including security considerations and the plans for version 2.


About the project
=================

:doc:`Project <project/index>`
    Material for people who contribute to jsonpath-ng.

:doc:`Changelog <changelog>`
    What changed in each release.

:doc:`RFC 9535 <rfc9535/index>`
    The text of the JSONPath standard and its errata.


..  toctree::
    :hidden:

    tutorials/index
    how-to/index
    reference/index
    explanation/index
    project/index
    changelog
    rfc9535/index
