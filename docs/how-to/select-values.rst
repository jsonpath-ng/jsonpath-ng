How to select values from a document
####################################

This page shows how to get values, and the paths to them, out of a document.
For the query syntax, see :doc:`/reference/syntax`.

The examples on this page search this document.

..  code-block:: pycon

    >>> import json
    >>> data = json.loads("""
    ...     {
    ...         "store": {
    ...             "book": [
    ...                 {"title": "Sayings of the Century", "price": 8.95},
    ...                 {"title": "Moby Dick", "price": 8.99, "isbn": "0-553-21311-3"},
    ...                 {"title": "The Lord of the Rings", "price": 22.99}
    ...             ],
    ...             "bicycle": {"color": "red", "price": 399}
    ...         }
    ...     }
    ... """)


Get the values that a query selects
===================================

Parse the query, call ``find()``, and read the ``value`` of each match.

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> expression = jsonpath_ng.parser.parse("$.store.book[*].title")
    >>> matches = expression.find(data)
    >>> [match.value for match in matches]
    ['Sayings of the Century', 'Moby Dick', 'The Lord of the Rings']

An expression can be used again with any number of documents.


Choose a parser
===============

Use :func:`jsonpath_ng.ext.parse` instead of :func:`jsonpath_ng.parser.parse`
to select values with filters, arithmetic, and named operators such as ```len```.
:doc:`/reference/extensions` lists the syntax that only it understands.

..  code-block:: pycon

    >>> import jsonpath_ng.ext
    >>> expression = jsonpath_ng.ext.parse("$.store.book[?@.price < 10].title")
    >>> [match.value for match in expression.find(data)]
    ['Sayings of the Century', 'Moby Dick']

To choose among the values with a condition,
see :doc:`filter-by-conditions`.

If the query comes from an untrusted source,
see :doc:`handle-untrusted-input` before parsing it.


Get a single value
==================

``find()`` always returns a list.
Take the first match, and supply a default for when there is none.

..  code-block:: pycon

    >>> matches = jsonpath_ng.parser.parse("$.store.bicycle.color").find(data)
    >>> next((match.value for match in matches), None)
    'red'
    >>> matches = jsonpath_ng.parser.parse("$.store.skateboard.color").find(data)
    >>> next((match.value for match in matches), None) is None
    True

Use a sentinel object as the default
if the document can contain a ``null`` value that the query might select.

..  code-block:: pycon

    >>> missing = object()
    >>> matches = jsonpath_ng.parser.parse("$.store.skateboard").find(data)
    >>> next((match.value for match in matches), missing) is missing
    True


Tell whether anything was selected
==================================

A query that selects nothing is not an error.
``find()`` returns an empty list.

..  code-block:: pycon

    >>> matches = jsonpath_ng.parser.parse("$.store.skateboard").find(data)
    >>> matches
    []
    >>> bool(matches)
    False


Get the path to a value
=======================

The ``full_path`` of a match is an expression that leads to the value from the root of the document.
Convert it with ``str()`` to display it.

..  code-block:: pycon

    >>> matches = jsonpath_ng.parser.parse("$..isbn").find(data)
    >>> [str(match.full_path) for match in matches]
    ['store.book.[1].isbn']

Evaluate a ``full_path`` to select the same value again from the document.

..  code-block:: pycon

    >>> [match.value for match in matches[0].full_path.find(data)]
    ['0-553-21311-3']

``path`` is only the last segment of the path,
and ``context`` is the match for the value that contains the match.

..  code-block:: pycon

    >>> matches[0].path
    Fields('isbn')
    >>> matches[0].context.value
    {'title': 'Moby Dick', 'price': 8.99, 'isbn': '0-553-21311-3'}

:class:`~jsonpath_ng.jsonpath.DatumInContext` describes every attribute of a match.
