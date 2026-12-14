JSONPath syntax
###############

This page summarizes the query syntax that :rfc:`9535` defines.
For the mental model behind it, see :doc:`/explanation/about-rfc9535`.

A query is a root identifier (``$``) followed by zero or more segments.
Each segment selects nodes from the nodes that the previous segment selected.
The result of a query is the list of nodes that the last segment selected.

Filter selectors require :func:`jsonpath_ng.ext.parse`.
Everything else on this page is also understood by
:func:`jsonpath_ng.parser.parse`.


Examples
========

The examples on this page query this document
and print only the value of each node that a query selects.

..  code-block:: pycon

    >>> data = {
    ...     "store": {
    ...         "book": [
    ...             {"title": "Sayings of the Century", "price": 8.95},
    ...             {"title": "Moby Dick", "price": 8.99, "isbn": "0-553-21311-3"},
    ...             {"title": "The Lord of the Rings", "price": 22.99, "isbn": "0-395-19395-8"},
    ...         ],
    ...         "bicycle": {"color": "red", "price": 399},
    ...     },
    ...     "numbers": [10, 20, 30, 40, 50],
    ...     "first name": "Ada",
    ... }
    >>> import jsonpath_ng.parser
    >>> def find(path):
    ...     expression = jsonpath_ng.parser.parse(path)
    ...     return [match.value for match in expression.find(data)]
    ...


Root identifier
===============

..  csv-table::
    :header: "Syntax", "Selects"

    "``$``", "The whole document."

..  code-block:: pycon

    >>> find("$") == [data]
    True


Segments
========

A segment is either a child segment or a descendant segment.

..  csv-table::
    :header: "Kind", "Syntax", "Selects from each input node"

    "Child", "``.name``, ``.*``, ``[selectors]``", "Children of the node."
    "Descendant", "``..name``, ``..*``, ``..[selectors]``", "Children of the node and of all of its descendants."

The dotted forms ``.name`` and ``..name`` are shorthand
for ``['name']`` and ``..['name']``.
The shorthand ``.*`` is equivalent to ``[*]``.

..  code-block:: pycon

    >>> find("$.store.bicycle.color")
    ['red']
    >>> find("$..price")
    [8.95, 8.99, 22.99, 399]
    >>> find("$..book[0].title")
    ['Sayings of the Century']


Selectors
=========

A bracketed segment contains one or more selectors, separated by commas.
A selector that does not match anything selects no nodes and is not an error.
In particular, a name selector applied to an array,
or an index selector applied to an object, selects no nodes.

..  csv-table::
    :header: "Selector", "Syntax", "Selects"

    "Name", "``['name']``, ``[""name""]``", "The member of an object with that name."
    "Wildcard", "``[*]``", "Every member of an object, or every element of an array."
    "Index", "``[0]``, ``[-1]``", "The array element at that index."
    "Slice", "``[start:end:step]``", "The array elements in the range."
    "Filter", "``[?expression]``", "The children for which the expression is true."


Name selector
-------------

Use brackets for a name that is not a plain identifier, such as a name with a space.

..  code-block:: pycon

    >>> find("$['first name']")
    ['Ada']
    >>> find('$["store"]["bicycle"]["color"]')
    ['red']
    >>> find("$.store.nothing")
    []
    >>> find("$.numbers.price")
    []

Several names can be listed in one segment:

..  code-block:: pycon

    >>> find("$.store.bicycle['color','price']")
    ['red', 399]


Wildcard selector
-----------------

..  code-block:: pycon

    >>> find("$.store.bicycle.*")
    ['red', 399]
    >>> find("$.numbers[*]")
    [10, 20, 30, 40, 50]
    >>> find("$.numbers[0].*")
    []


Index selector
--------------

Indexes start at ``0``.
A negative index counts from the end of the array, so ``-1`` is the last element.
An index that is out of range selects nothing.

..  code-block:: pycon

    >>> find("$.numbers[0]")
    [10]
    >>> find("$.numbers[-1]")
    [50]
    >>> find("$.numbers[9]")
    []
    >>> find("$.store[0]")
    []

Several indexes can be listed in one segment:

..  code-block:: pycon

    >>> find("$.numbers[0,2]")
    [10, 30]


Slice selector
--------------

``[start:end:step]`` selects the elements from ``start`` up to, but not including, ``end``,
moving by ``step``.

*   ``start``, ``end``, and ``step`` are each optional.
*   The default ``step`` is ``1``.
*   When ``step`` is positive, the default ``start`` is the first element
    and the default ``end`` is past the last element.
*   When ``step`` is negative, the elements are visited in reverse order,
    the default ``start`` is the last element,
    and the default ``end`` is before the first element.
*   A negative ``start`` or ``end`` counts from the end of the array.
*   A ``start`` or ``end`` that is out of range is limited to the bounds of the array.
*   A ``step`` of ``0`` selects nothing.

..  code-block:: pycon

    >>> find("$.numbers[1:3]")
    [20, 30]
    >>> find("$.numbers[:2]")
    [10, 20]
    >>> find("$.numbers[-2:]")
    [40, 50]
    >>> find("$.numbers[::2]")
    [10, 30, 50]
    >>> find("$.numbers[::-1]")
    [50, 40, 30, 20, 10]
    >>> find("$.numbers[3:99]")
    [40, 50]
    >>> find("$.numbers[::0]")
    []


Filter selector
---------------

A filter selector tests each child of the input node.
For an array, the children are its elements.
For an object, the children are its member values.
The selector selects the children for which the expression is true.

In a filter expression, ``@`` stands for the child being tested,
and ``$`` stands for the root of the document.

..  csv-table::
    :header: "Expression", "True when"

    "``@.isbn``", "The query selects at least one node, even if the node's value is ``null``."
    "``!@.isbn``", "The query selects no nodes."
    "``@.price < 10``", "The comparison is true."
    "``@.price < 10 && @.isbn``", "Both operands are true."
    "``@.price < 10 || @.isbn``", "At least one operand is true."
    "``(@.price < 10 || @.isbn) && @.price > 9``", "The expression is true; parentheses group operands."

The comparison operators are ``==``, ``!=``, ``<``, ``<=``, ``>``, and ``>=``.
Each operand of a comparison is a literal or a query.
A literal is a number, a string in single or double quotes, ``true``, ``false``, or ``null``.
Values of different types, such as a string and a number, are never equal.
The operator ``&&`` binds more tightly than ``||``.

The examples below use :func:`jsonpath_ng.ext.parse`.

..  code-block:: pycon

    >>> import jsonpath_ng.ext
    >>> def find_with_filter(path):
    ...     expression = jsonpath_ng.ext.parse(path)
    ...     return [match.value for match in expression.find(data)]
    ...
    >>> find_with_filter("$.numbers[?@ > 20]")
    [30, 40, 50]
    >>> find_with_filter("$.store.book[?@.price < 10].title")
    ['Sayings of the Century', 'Moby Dick']
    >>> find_with_filter("$.store.book[?@.isbn].title")
    ['Moby Dick', 'The Lord of the Rings']
    >>> find_with_filter("$.store.book[?!@.isbn].title")
    ['Sayings of the Century']
    >>> find_with_filter("$.store.book[?@.price < 10 && @.isbn].title")
    ['Moby Dick']
    >>> find_with_filter("$.store.book[?@.price < 10 || @.isbn == '0-395-19395-8'].title")
    ['Sayings of the Century', 'Moby Dick', 'The Lord of the Rings']
    >>> find_with_filter("$.store.book[?(@.price < 10 || @.isbn) && @.price > 9].title")
    ['The Lord of the Rings']
    >>> find_with_filter("$.store.book[?@.title == 'Moby Dick'].price")
    [8.99]
    >>> find_with_filter("$.numbers[?@ == '10']")
    []
    >>> find_with_filter("$.store.book[?@.price > $.numbers[0]].title")
    ['The Lord of the Rings']
    >>> find_with_filter("$..[?@.color == 'red'].price")
    [399]
