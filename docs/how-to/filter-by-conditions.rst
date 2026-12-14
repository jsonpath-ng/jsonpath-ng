How to select values that meet a condition
###########################################

This page shows how to select only the nodes that meet a condition.
For the complete filter syntax, see :doc:`/reference/syntax` and :doc:`/reference/extensions`.

Filters require :func:`jsonpath_ng.ext.parse`.
The examples on this page use these functions and this document.

..  code-block:: pycon

    >>> import jsonpath_ng.ext
    >>> def find(path):
    ...     expression = jsonpath_ng.ext.parse(path)
    ...     return [match.value for match in expression.find(data)]
    ...
    >>> data = {
    ...     "books": [
    ...         {
    ...             "title": "Moby Dick",
    ...             "price": 8.99,
    ...             "year": 1851,
    ...             "tags": ["fiction", "sea"],
    ...             "author": {"name": "Melville"},
    ...             "stock": None,
    ...         },
    ...         {
    ...             "title": "Emma",
    ...             "price": 5,
    ...             "year": 1815,
    ...             "tags": ["fiction"],
    ...             "author": {"name": "Austen"},
    ...         },
    ...         {
    ...             "title": "Dune",
    ...             "price": 12,
    ...             "year": 1965,
    ...             "tags": [],
    ...             "author": {"name": "Herbert"},
    ...             "stock": 0,
    ...         },
    ...     ],
    ...     "limit": 9,
    ...     "authors": {"a": {"age": 30}, "b": {"age": 50}},
    ... }


Compare a value to a literal
============================

Write a filter selector, ``[?expression]``, and use ``@`` for the node being tested.
The comparison operators are ``==``, ``!=``, ``<``, ``<=``, ``>``, and ``>=``.

..  code-block:: pycon

    >>> find("$.books[?@.price < 10].title")
    ['Moby Dick', 'Emma']
    >>> find("$.books[?@.title == 'Dune'].year")
    [1965]
    >>> find("$.books[?@.author.name != 'Austen'].title")
    ['Moby Dick', 'Dune']

Enclose a string in quotes.
A word without quotes on the right side of a comparison is deprecated;
see :ref:`V2DEP05 <v2dep05>`.

A string is never equal to a number,
so ``@.year == '1851'`` selects nothing.


Require several conditions, or any of them
==========================================

Join conditions with ``&&`` (both) or ``||`` (either).
``&&`` binds more tightly than ``||``; use parentheses to group conditions.

..  code-block:: pycon

    >>> find("$.books[?@.price >= 8.99 && @.year > 1900].title")
    ['Dune']
    >>> find("$.books[?@.price < 6 || @.year > 1900].title")
    ['Emma', 'Dune']
    >>> find("$.books[?(@.price < 6 || @.price > 10) && @.year > 1900].title")
    ['Dune']


Select nodes that have, or lack, a member
=========================================

A query without a comparison is true when the query selects at least one node.
Start it with ``!`` to select the nodes for which the query selects nothing.

A member whose value is ``null`` exists,
and a member whose value is false, ``0``, or empty exists too.

..  code-block:: pycon

    >>> find("$.books[?@.stock].title")
    ['Moby Dick', 'Dune']
    >>> find("$.books[?!@.stock].title")
    ['Emma']

Compare with ``null`` to select the nodes whose member has that value.

..  code-block:: pycon

    >>> find("$.books[?@.stock == null].title")
    ['Moby Dick']


Compare a value to another value in the document
================================================

Start a query with ``$`` to refer to the root of the document,
and use it on either side of a comparison.

..  code-block:: pycon

    >>> find("$.books[?@.price < $.limit].title")
    ['Moby Dick', 'Emma']


Select nodes by an item in an array
===================================

A filter can be used inside of the query that a filter tests.

..  code-block:: pycon

    >>> find("$.books[?@.tags[?@ == 'sea']].title")
    ['Moby Dick']

Use ```len``` to test the size of an array, an object, or a string.

..  code-block:: pycon

    >>> find("$.books[?@.tags.`len` > 0].title")
    ['Moby Dick', 'Emma']


Select nodes whose text matches a pattern
=========================================

Use ``=~`` to test whether a string contains a match for a regular expression.
The regular expression must be a string literal.
Python's ``re.search()`` runs it, so it needs ``^`` to match only at the start of a string.

..  code-block:: pycon

    >>> find("$.books[?@.title =~ '^[DE]'].title")
    ['Emma', 'Dune']
    >>> find("$.books[?@.author.name =~ 'e$'].title")
    ['Moby Dick']

A value that is not a string never matches.
Do not let untrusted sources choose the regular expression;
see :doc:`/explanation/security/regular-expressions`.


Select from objects and from nested values
==========================================

For an object, a filter tests the member values.
A filter after ``..`` tests every node below the starting point.

..  code-block:: pycon

    >>> find("$.authors[?@.age > 40]")
    [{'age': 50}]
    >>> find("$..[?@.age > 40]")
    [{'age': 50}]
    >>> find("$..books[?@.price == 5].title")
    ['Emma']


Use a condition that Python must test
=====================================

When a condition cannot be written as a query,
select the nodes with a query and test them in Python.

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> matches = jsonpath_ng.parser.parse("$.books[*]").find(data)
    >>> [match.value["title"] for match in matches if len(match.value["title"]) < 5]
    ['Emma', 'Dune']
