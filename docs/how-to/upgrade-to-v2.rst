How to prepare for jsonpath-ng v2.0
###################################

jsonpath-ng v1.x issues a :exc:`DeprecationWarning`
when your code uses something that v2.0.0 will remove or change.
Replace each deprecated usage with the alternative on this page,
and your code will work in v1.x and in v2.0.0.

For why these changes are being made, see :doc:`/explanation/about-v2`.


Pin dependencies
================

It is strongly recommended that all developers pin their dependencies.

Whether in a ``requirements.txt`` file or in ``pyproject.toml``,
be sure that you are protecting your software from using jsonpath-ng v2
before you're ready to support it.

At the very least, specify an upper bound for jsonpath-ng, like:

..  code-block:: text

    jsonpath-ng<2

When v2 is released and you've tested its use, update the version pin.


Find deprecated usage
=====================

Run your program or tests with every :exc:`DeprecationWarning` raised as an error,
so that each use fails loudly and shows a traceback:

..  code-block:: shell

    python -W error::DeprecationWarning your_script.py
    python -m pytest -W error::DeprecationWarning

Also search your code for ``debug=``.
Python's default warning filters do not display every :exc:`DeprecationWarning`.

Parsing a query string issues a warning once for each deprecated operator in the string.

Each warning starts with an ID, like ``V2DEP01``,
and links to the section of this page with the same ID.


Summary
=======

..  csv-table::
    :header: "ID", "Deprecated", "Replace with"

    ":ref:`V2DEP01 <v2dep01>`", "``a | b``", "Run each query and concatenate the matches"
    ":ref:`V2DEP02 <v2dep02>`", "``a & b``", "Nothing; it never worked"
    ":ref:`V2DEP03 <v2dep03>`", "``Union``, ``Intersect``", "Nothing; stop using the names"
    ":ref:`V2DEP04 <v2dep04>`", "``&`` in a filter", "``&&``"
    ":ref:`V2DEP05 <v2dep05>`", "``$[?@.a == foo]``", "``$[?@.a == 'foo']``"
    ":ref:`V2DEP06 <v2dep06>`", "``Fields('*')``", "``Wildcard()``"
    ":ref:`V2DEP07 <v2dep07>`", "``Slice()``", "``Wildcard()``"
    ":ref:`V2DEP08 <v2dep08>`", "``Filter([])``", "``Wildcard()``"
    ":ref:`V2DEP09 <v2dep09>`", "The ``debug`` parameter", "Remove it"
    ":ref:`V2DEP10 <v2dep10>`", "``ExtentedJsonPathParser``", "``ExtendedJsonPathParser``"
    ":ref:`V2DEP11 <v2dep11>`", "``jsonpath_ng.__version__``", "``importlib.metadata.version()``"


..  _v2dep01:

V2DEP01: Replace the ``|`` operator between paths
=================================================

The ``|`` (pipe) operator between paths is deprecated.
For example:

..  code-block:: text

    (a.b) | (c.d)

The parser issues this warning:

..  code-block:: text

    V2DEP01: The `|` (union) operator is deprecated.

There is no equivalent, RFC-compliant syntax that will work in all circumstances.
If the two queries only differ in the name of one field,
a bracketed selection of both names is equivalent:

..  code-block:: text

    Deprecated: (a.b) | (a.c)
    Supported:  $.a['b', 'c']

For other cases, the functionality can be replicated using two JSONPath queries:

..  code-block:: python

    # Deprecated
    jsonpath_ng.parser.parse("(a.b) | (c.d)").find(data)

    # Supported
    jsonpath_ng.parser.parse("$.a.b").find(data) + jsonpath_ng.parser.parse("$.c.d").find(data)


The ``|`` operator binds more tightly than ``.``, so:

..  code-block:: text

    Query:      a.b | c.d
    Equivalent: a.(b | c).d

Test the results of the new code against the results of the old code.


..  _v2dep02:

V2DEP02: Remove the ``&`` operator between paths
================================================

The ``&`` operator between paths is deprecated.
For example:

..  code-block:: text

    ($.a) & ($.b)

The parser issues this warning:

..  code-block:: text

    V2DEP02: The `&` (intersection) operator is deprecated.

This operator parses but was never implemented
(it would raise ``NotImplementedError`` when ``find()`` was called).
It never worked, and has no equivalent RFC-compliant syntax.


..  _v2dep03:

V2DEP03: Stop using ``Union`` and ``Intersect``
===============================================

The jsonpath-ng classes ``Union`` and ``Intersect`` are deprecated.
Importing or accessing either class issues this warning,
with the name of the class that was accessed:

..  code-block:: python

    from jsonpath_ng.jsonpath import Union

    import jsonpath_ng
    jsonpath_ng.Union

The usage above will trigger this warning:

..  code-block:: text

    V2DEP03: `Union` is deprecated, along with the operator that creates it.

The classes only exist for the ``|`` and ``&`` operators.
Remove the operators as described in :ref:`V2DEP01 <v2dep01>` and :ref:`V2DEP02 <v2dep02>`,
and delete the code that refers to the classes.


..  _v2dep04:

V2DEP04: Replace ``&`` with ``&&`` in filters
=============================================

jsonpath-ng added AND functionality in filters using the ``&`` (ampersand) operator,
but RFC 9535 chose to use a double ampersand:

..  code-block:: text

    Deprecated: $[?@.a == 1  &   @.b == 1]
    Supported:  $[?@.a == 1  &&  @.b == 1]

The parser now issues this warning:

..  code-block:: text

    V2DEP04: The `&` operator in filters is deprecated.
    Use `&&` instead.


..  _v2dep05:

V2DEP05: Quote strings in filter comparisons
============================================

Unquoted strings in filter comparisons are deprecated:

..  code-block:: text

    Deprecated: $[?@.a ==  foo ]
    Supported:  $[?@.a == 'foo']

The parser issues this warning:

..  code-block:: text

    V2DEP05: An unquoted word as a comparison operand is deprecated.
    Write `'foo'` instead.

This applies to every comparison operator.

Numbers, ``true``, ``false``, ``null``,
and queries that begin with ``@`` or ``$`` are not unquoted words.


..  _v2dep06:

V2DEP06: Replace ``Fields('*')`` with ``Wildcard()``
====================================================

jsonpath-ng v1 has no way to manually instantiate a
:class:`~jsonpath_ng.jsonpath.Fields` class with a field named ``"*"`` (asterisk).
This is because the ``Fields`` class was used both for named fields
and for wildcards.

A new class, :class:`~jsonpath_ng.jsonpath.Wildcard`, has been introduced,
but the existing v1 ``Fields``-based wildcard behavior has been retained.
However, it is now deprecated.

This usage is now deprecated:

..  code-block:: python

    from jsonpath_ng.jsonpath import Fields

    Fields("*")

The constructor issues this warning:

..  code-block:: text

    V2DEP06: Using `Fields('*')` as a wildcard is deprecated.
    Use `Wildcard()` to select every child.

A ``Fields`` that lists ``*`` among other names, like ``Fields("a", "*")``, issues the same warning.

Moving forward, use :class:`~jsonpath_ng.jsonpath.Wildcard`:

..  code-block:: python

    from jsonpath_ng.jsonpath import Wildcard

    Wildcard()

In version 2.0.0, ``Fields("*")`` will select only a field named ``"*"``.

Parsing a query string, like ``$.*``, does not issue this warning.


..  _v2dep07:

V2DEP07: Replace ``Slice()`` with ``Wildcard()``
================================================

In jsonpath-ng v1, ``Slice()`` (with no arguments) selects all members of an object.
This usage is now deprecated:

..  code-block:: text

    V2DEP07: A `Slice()` with no parameters is deprecated.
    Use `Wildcard()` to select every child.

Such usage is behaviorally identical
to the :class:`~jsonpath_ng.jsonpath.Wildcard` class,
and developers should migrate to that usage.

In version 2.0.0, it will only select the items of an array.
A ``Slice`` with at least one parameter, like ``Slice(0, 2)``, is not deprecated.
Parsing a query string, like ``$[:]``, does not issue this warning.

..  code-block:: python

    from jsonpath_ng.jsonpath import Slice, Wildcard

    Slice()     # Deprecated
    Wildcard()  # Supported


..  _v2dep08:

V2DEP08: Replace ``Filter([])`` with ``Wildcard()``
===================================================

A ``Filter`` created with no expressions issues this warning:

..  code-block:: text

    V2DEP08: Creating a Filter with no expressions is deprecated.

..  code-block:: python

    from jsonpath_ng.ext.filter import Filter
    from jsonpath_ng.jsonpath import Wildcard

    Filter([])  # Deprecated

    Wildcard()  # Supported

In version 2.0.0, creating a ``Filter`` with no expressions will raise an exception.

Parsing a query string cannot create a ``Filter`` without expressions.


..  _v2dep09:

V2DEP09: Remove the ``debug`` parameter
=======================================

The ``debug`` parameter is now deprecated in all locations:

..  code-block:: python

    import jsonpath_ng.ext
    from jsonpath_ng.parser import JsonPathParser

    expression = jsonpath_ng.ext.parse("$.a", debug=True)
    parser = JsonPathParser(debug=True)

Using the parameter, even by setting it to ``False``, issues this warning:

..  code-block:: text

    V2DEP09: The `debug` parameter is deprecated.
    It no longer has any effect.

The parameter has no effect, so simply remove it wherever it is used.


..  _v2dep10:

V2DEP10: Fix the spelling of ``ExtendedJsonPathParser``
=======================================================

The ``ExtendedJsonPathParser`` previously had a typo in its name.
Accessing the class by its old name will issue this warning:

..  code-block:: text

    V2DEP10: ExtentedJsonPathParser is a deprecated name.
    Please use 'ExtendedJsonPathParser' instead.

To fix this, simply use the correct name:

..  code-block:: python

    from jsonpath_ng.ext.parser import ExtendedJsonPathParser


..  _v2dep11:

V2DEP11: Get the version from ``importlib.metadata``
====================================================

``jsonpath_ng.__version__`` is deprecated and will be removed in jsonpath-ng v2.

The attribute issues this warning:

..  code-block:: text

    V2DEP11: The `__version__` attribute is deprecated.
    Use `importlib.metadata.version("jsonpath-ng")` instead.

This is the correct formulation for determining the package version in code:

..  code-block:: pycon

    >>> import importlib.metadata
    >>> version = importlib.metadata.version("jsonpath-ng")
    >>> isinstance(version, str)
    True
