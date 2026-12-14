How to build an expression in Python
####################################

This page shows how to create an expression from node classes
instead of parsing a JSONPath string.
The classes are described in :doc:`/reference/expressions`.

The examples on this page search this document.

..  code-block:: pycon

    >>> data = {
    ...     "store": {
    ...         "book": [
    ...             {"title": "Sayings of the Century", "price": 8.95},
    ...             {"title": "Moby Dick", "price": 8.99},
    ...             {"title": "The Lord of the Rings", "price": 22.99},
    ...         ],
    ...         "bicycle": {"color": "red", "price": 399},
    ...     },
    ... }


Combine nodes
=============

Each segment of a query is a node class,
and :class:`~jsonpath_ng.jsonpath.Child` joins two expressions.
Start with :class:`~jsonpath_ng.jsonpath.Root` for ``$``.

..  code-block:: pycon

    >>> from jsonpath_ng.jsonpath import Child, Fields, Index, Root
    >>> expression = Child(Child(Child(Root(), Fields("store")), Fields("book")), Index(0))
    >>> str(expression)
    '$.store.book.[0]'
    >>> [match.value for match in expression.find(data)]
    [{'title': 'Sayings of the Century', 'price': 8.95}]

An expression that you build is equal to the one that the parser returns.

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> expression == jsonpath_ng.parser.parse("$.store.book[0]")
    True

Add a segment to an expression with ``child()``.

..  code-block:: pycon

    >>> book = Child(Child(Root(), Fields("store")), Fields("book"))
    >>> str(book.child(Index(1)).child(Fields("title")))
    '$.store.book.[1].title'

``child()`` leaves out a leading :class:`~jsonpath_ng.jsonpath.Root`
and a :class:`~jsonpath_ng.jsonpath.This`,
so an expression that you build with ``child()`` from ``Root()`` alone
is not equal to the parsed expression, even though it selects the same nodes.
Use ``Child(Root(), ...)`` as above when you need them to be equal.


Select the elements of an array
===============================

..  csv-table::
    :header: "Class", "Query"

    "``Index(1)``", "``[1]``"
    "``Index(0, 2)``", "``[0,2]``"
    "``Slice(1, 3)``", "``[1:3]``"
    "``Slice(step=-1)``", "``[::-1]``"
    "``Wildcard()``", "``*``"

..  code-block:: pycon

    >>> from jsonpath_ng.jsonpath import Slice, Wildcard
    >>> [match.value for match in Child(book, Slice(1, 3)).find(data)]
    [{'title': 'Moby Dick', 'price': 8.99}, {'title': 'The Lord of the Rings', 'price': 22.99}]
    >>> [match.value for match in Child(book, Slice(step=-1)).find(data)][0]["title"]
    'The Lord of the Rings'

Use ``Wildcard()`` to select every child of an object or an array.
``Fields("*")`` and ``Slice()`` without arguments also did that,
but they are deprecated; see :ref:`V2DEP06 <v2dep06>` and :ref:`V2DEP07 <v2dep07>`.


Select descendants
==================

:class:`~jsonpath_ng.jsonpath.Descendants` is ``..``.
Its second expression is applied to the starting expression
and to every node below it.

..  code-block:: pycon

    >>> from jsonpath_ng.jsonpath import Descendants
    >>> expression = Descendants(Root(), Fields("price"))
    >>> str(expression)
    '($..price)'
    >>> [match.value for match in expression.find(data)]
    [8.95, 8.99, 22.99, 399]


Select nodes that have a member
===============================

:class:`~jsonpath_ng.jsonpath.Where` selects the nodes of its first expression
for which its second expression selects something.
:class:`~jsonpath_ng.jsonpath.WhereNot` selects the other nodes.

..  code-block:: pycon

    >>> from jsonpath_ng.jsonpath import Where, WhereNot
    >>> books = Child(book, Wildcard())
    >>> [match.value["title"] for match in Where(books, Fields("isbn")).find(data)]
    []
    >>> [match.value["title"] for match in WhereNot(books, Fields("isbn")).find(data)]
    ['Sayings of the Century', 'Moby Dick', 'The Lord of the Rings']

These classes are the ``where`` and ``wherenot`` syntax,
which is not :rfc:`9535`-compliant syntax.
The syntax is described in :doc:`/reference/extensions`.


Use a name that comes from a variable
=====================================

Build the expression instead of inserting the name in a query string.
A name that contains a quote, a dot, or a bracket is only one name,
and it cannot change the meaning of the rest of the expression.

..  code-block:: pycon

    >>> for name in ["it's", "a.b", "a[0]"]:
    ...     expression = Child(Root(), Fields(name))
    ...     print([match.value for match in expression.find({name: 1})])
    [1]
    [1]
    [1]

``Fields`` accepts several names to select them together:
``Fields("color", "price")`` is ``color,price``.


Use the expression
==================

A built expression has the methods of a parsed expression:
``find()``, ``update()``, and ``filter()``.
See :doc:`select-values` and :doc:`transform-values`.

..  code-block:: pycon

    >>> bicycle = Child(Child(Root(), Fields("store")), Fields("bicycle"))
    >>> Child(bicycle, Fields("color")).update(data, "blue")["store"]["bicycle"]
    {'color': 'blue', 'price': 399}

Convert an expression to a query string with ``str()``,
and combine a built expression with a parsed one by passing them both to a node class.

..  code-block:: pycon

    >>> parsed = jsonpath_ng.parser.parse("$.store.book")
    >>> [match.value["title"] for match in Child(parsed, Index(0)).find(data)]
    ['Sayings of the Century']
