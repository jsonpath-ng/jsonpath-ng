Writing documentation
#####################

This page describes how the jsonpath-ng documentation is organized,
how to decide where new material belongs,
and how to build, test, and lint the documentation.


The four kinds of documentation
===============================

The documentation follows the `Diataxis`_ framework,
which suggests that each page of documentation meets a specific user need
and therefore falls into one of these four categories:

*   Tutorials
*   How-to guides
*   Explanation
*   Reference

To decide a page's category, ask two questions:

1.  Does the content tell the reader what to *do*,
    or does the content help them *understand* something?

    Tutorials and how-to guides tell the user what to do.
    References and explanations help the user understand something.

2.  Is the reader trying to *study* or *work*?

    Tutorials and explanations are useful when studying.
    How-to guides and references are useful when working.

Thus:

..  csv-table::
    :header: "Combined answers", "Category"

    "do, study", "tutorial"
    "do, work", "how-to"
    "understand, study", "explanation"
    "understand, work", "reference"


Where pages go
==============

Four of the subdirectories in ``docs/`` contain categorized documentation.
Within a category, add pages to that category's ``index.rst`` toctree.

..  csv-table::
    :header: "Directory", "Category", "Title convention", "Style"

    "``tutorials/``", "Tutorial", "Names the outcome.", "Uses ""we"", gives exact expected output, and offers no options or alternatives."
    "``how-to/``", "How-to guide", """How to *do something*"".", "Gives imperative steps for a goal, adapts to variations, and omits teaching."
    "``reference/``", "Reference", "Names the thing described.", "States facts and warnings plainly, with no opinions."
    "``explanation/``", "Explanation", """About *a topic*"".", "Answers a ""why"" question. Opinions and history are permissible here."

Documentation for jsonpath-ng developers lives in the ``docs/project/`` directory.

``docs/rfc9535/`` and ``docs/changelog.rst`` hold the text of RFC 9535
and the project's changelog; neither is a place for new documentation.

Reference pages describe only jsonpath-ng.
Material about the JSONPath standard itself is summarized or linked to.

A how-to title names the reader's goal, not the tool's features.
"How to select values from a document" is a goal;
"Using the ``parse()`` function" is a tool operation.


Writing examples
================

Examples in the documentation must be verifiable
so that the documentation can't silently go stale.

Interactive examples
--------------------

Write short interactive examples as ``pycon`` blocks
that begin each statement with ``>>>`` and continuation lines with ``...``,
as they are displayed by the Python REPL.

For example:

..  code-block:: rst

    ..  code-block:: pycon

        >>> import jsonpath_ng.parser
        >>> expression = jsonpath_ng.parser.parse(
        ...     "$.a"
        ... )
        >>> [match.value for match in expression.find({"a": 1})]
        [1]

The code block will render like this:

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> expression = jsonpath_ng.parser.parse(
    ...     "$.a"
    ... )
    >>> [match.value for match in expression.find({"a": 1})]
    [1]

Blocks containing ``>>>`` are treated as testable code
and will be executed and tested by the test suite.


Examples that must not run
--------------------------

Deprecated code examples (such as the "before" half of an upgrade recipe)
must not be written with ``>>>`` in the code block
because the test suite will run the code
and will escalate a ``DeprecationWarning`` to a test failure.

Prefer ``code-block:: python`` for this situation.

Nothing verifies these blocks, so run each one by hand
when you write it and confirm it behaves as the page claims.
Copy warning and error messages exactly from the code or its tests.


Longer examples and files
-------------------------

Include a longer script or a data file from a real file
with ``literalinclude`` instead of pasting it inline in a ``code-block``.

Have a test run or load that file,
so that a change to the library that breaks the example also breaks the test suite.


The README example
------------------

The interactive example in ``README.rst`` must stay identical
to the first examples in the :doc:`/tutorials/getting-started` tutorial.


Building, testing, and linting
==============================

Run the full test suite:

..  code-block:: shell

    tox run-parallel

This will build the documentation in ``build/docs``.
It can be reviewed in a browser.

Stage the files and run the pre-commit hooks:

..  code-block:: shell

    prek run --all-files

Documentation changes are ready when the full test suite passes
and all pre-commit hooks pass for every changed file.


..  Links
..  -----
..  _Diataxis: https://diataxis.fr/
..  _tox: https://tox.wiki/
