Extensions
##########

This page describes the syntax that jsonpath-ng understands
in addition to :rfc:`9535`, and which parser understands it.
For the syntax that :rfc:`9535` defines, see :doc:`syntax`.

..  csv-table::
    :header: "Syntax", "``jsonpath_ng.parser.parse``", "``jsonpath_ng.ext.parse``"

    "``where`` and ``wherenot``", "Yes", "Yes"
    "```this``` and ```parent```", "Yes", "Yes"
    "```len```, ```keys```, ```path```, ```str()```, ```sub()```, ```split()```", "No", "Yes"
    "```sorted``` and ``[/field]``, ``[\field]``", "No", "Yes"
    "Arithmetic", "No", "Yes"
    "The filter operators ``=`` and ``=~``", "No", "Yes"

The examples on this page use these functions.

..  code-block:: pycon

    >>> import jsonpath_ng.ext
    >>> import jsonpath_ng.parser
    >>> def find_basic(path, data):
    ...     expression = jsonpath_ng.parser.parse(path)
    ...     return [match.value for match in expression.find(data)]
    ...
    >>> def find(path, data):
    ...     expression = jsonpath_ng.ext.parse(path)
    ...     return [match.value for match in expression.find(data)]
    ...


Where and wherenot
==================

..  csv-table::
    :header: "Syntax", "Selects"

    "*a* ``where`` *b*", "The nodes that *a* selects, if *b* selects at least one node when it starts at that node."
    "*a* ``wherenot`` *b*", "The nodes that *a* selects, if *b* selects no nodes when it starts at that node."

..  code-block:: pycon

    >>> data = {
    ...     "people": [
    ...         {"name": "Ada", "email": "ada@example.com"},
    ...         {"name": "Alan"},
    ...     ],
    ... }
    >>> find_basic("$.people[*] where email", data)
    [{'name': 'Ada', 'email': 'ada@example.com'}]
    >>> find_basic("$.people[*] wherenot email", data)
    [{'name': 'Alan'}]

``where`` and ``wherenot`` bind more tightly than ``.``.
``$.a.* where c.d`` is ``$.a.(* where c).d``.
Enclose the second query in parentheses to test it as a whole.

..  code-block:: pycon

    >>> data = {"a": {"x": {"c": {"d": 1}}, "y": {"c": {"e": 2}}}}
    >>> find_basic("$.a.* where c.d", data)
    []
    >>> find_basic("$.a.* where (c.d)", data)
    [{'c': {'d': 1}}]


This and parent
===============

..  csv-table::
    :header: "Syntax", "Selects"

    "```this```", "The node itself."
    "```parent```", "The node that contains the node."

..  code-block:: pycon

    >>> data = {"a": {"x": {"b": 1, "c": "one"}, "y": {"b": 2, "c": "two"}}}
    >>> find_basic("$.a.x.`this`.b", data)
    [1]
    >>> find_basic("$.a.*.b.`parent`.c", data)
    ['one', 'two']


Named operators
===============

A name between backquotes is a named operator.
These named operators select a value that is computed from the node:

..  csv-table::
    :header: "Syntax", "Selects"

    "```len```", "The number of elements of an array, members of an object, or characters of a string."
    "```keys```", "Each member name of an object, as a string."
    "```path```", "The last segment of the path to the node, as a string."
    "```str()```", "The value converted to a string by Python's ``str()``."
    "```sub(/regex/, replacement)```", "The string with ``re.sub()`` applied to it. Nothing is selected if the string does not change."
    "```split(chars, segment, maxsplit)```", "A part of the string, after ``str.split()`` is applied to it."
    "```sorted```", "The array sorted, or the member names of an object sorted."

``len`` and ``keys`` select nothing for a value that has no length or no members.

..  code-block:: pycon

    >>> data = {"title": "Moby Dick", "tags": ["fiction", "sea"], "price": 8.99}
    >>> find("$.tags.`len`", data)
    [2]
    >>> find("$.title.`len`", data)
    [9]
    >>> find("$.price.`len`", data)
    []
    >>> find("$.`keys`", data)
    ['title', 'tags', 'price']
    >>> find("$.tags[*].`path`", data)
    ['[0]', '[1]']
    >>> find("$.price.`str()`", data)
    ['8.99']

A backslash in ``sub`` must be written twice.
Group references in the replacement look like ``\\1``.

..  code-block:: pycon

    >>> find("$.title.`sub(/Dick/, Whale)`", data)
    ['Moby Whale']
    >>> find(r"$.title.`sub(/(\\w+) (\\w+)/, \\2, \\1)`", data)
    ['Dick, Moby']
    >>> find("$.title.`sub(/Ahab/, Whale)`", data)
    []

``split`` has three arguments.

*   ``chars`` is the separator.
    It can be enclosed in quotes, which is necessary for a separator such as ``,``.
*   ``segment`` is the index of the part to select,
    or ``*`` to select a list of all of the parts.
    A part that does not exist selects nothing.
*   ``maxsplit`` is the maximum number of splits.
    A negative number means that there is no limit.

``split`` selects nothing for a value that is not a string.

..  code-block:: pycon

    >>> data = {"csv": "a,b,c", "sentence": "one two three"}
    >>> find("$.csv.`split(',', 1, -1)`", data)
    ['b']
    >>> find("$.csv.`split(',', *, -1)`", data)
    [['a', 'b', 'c']]
    >>> find("$.csv.`split(',', *, 1)`", data)
    [['a', 'b,c']]
    >>> find("$.sentence.`split( , -1, -1)`", data)
    ['three']
    >>> find("$.csv.`split(',', 9, -1)`", data)
    []


Sorting
=======

``sorted`` selects one node, which is the sorted array.
The members of an object are sorted by name.

A bracketed list of sort fields sorts an array of objects.
Each sort field is a query.
``/`` sorts that field in ascending order and ``\`` sorts it in descending order.
When several fields are listed,
the first field is the primary sort key, and the next fields break ties.

..  csv-table::
    :header: "Syntax", "Selects"

    "``.`sorted```", "The sorted array."
    "``[/field]``", "The array sorted by ``field``, in ascending order."
    "``[\field]``", "The array sorted by ``field``, in descending order."
    "``[/field1, \field2]``", "The array sorted by ``field1``, then by ``field2``."

..  code-block:: pycon

    >>> data = {
    ...     "numbers": [3, 1, 2],
    ...     "books": [
    ...         {"title": "B", "year": 2000},
    ...         {"title": "A", "year": 2000},
    ...         {"title": "C", "year": 1990},
    ...     ],
    ... }
    >>> find("$.numbers.`sorted`", data)
    [[1, 2, 3]]
    >>> find(r"$.books[/title]", data)
    [[{'title': 'A', 'year': 2000}, {'title': 'B', 'year': 2000}, {'title': 'C', 'year': 1990}]]
    >>> find(r"$.books[\year, /title][*].title", data)
    ['A', 'B', 'C']


Arithmetic
==========

The operators ``+``, ``-``, and ``*`` combine two operands.
An operand is a query, a number, or a string.
The operators are Python's operators,
so ``+`` joins strings and concatenates arrays, and ``*`` repeats a string.

..  csv-table::
    :header: "Operands", "Result"

    "A query and a value", "One result for each node that the query selects."
    "Two queries", "One result for each pair of nodes, if both queries select the same number of nodes."

Nothing is selected if the operands have types that Python cannot combine,
or if two queries select different numbers of nodes.

An operand that is a single unquoted name, such as ``fish``, is a string.
Write ``$.fish`` to select the member.
An operand such as ``a.b`` is a query.

..  code-block:: pycon

    >>> data = {
    ...     "cow": "foo",
    ...     "fish": "bar",
    ...     "n": 4,
    ...     "first": [1, 2],
    ...     "second": [3],
    ...     "objects": [{"cow": 2, "cat": 3}, {"cow": 4, "cat": 6}],
    ... }
    >>> find("$.n * 12", data)
    [48]
    >>> find("$.n - 1.5", data)
    [2.5]
    >>> find("$.cow + $.fish", data)
    ['foobar']
    >>> find("$.cow + '_' + $.fish", data)
    ['foo_bar']
    >>> find("$.cow + '_' + fish", data)
    ['foo_fish']
    >>> find("cow + fish", data)
    ['cowfish']
    >>> find("$.first + $.second", data)
    [[1, 2, 3]]
    >>> find("$.cow + $.n", data)
    []
    >>> find("$.objects[*].cow + $.objects[*].cat", data)
    [5, 10]
    >>> find("$.objects[*].cow * 10", data)
    [20, 40]


Filters
=======

:doc:`syntax` describes filter selectors.
These filter operators are additional.

..  csv-table::
    :header: "Syntax", "True when"

    "``@.a = 1``", "The same as ``@.a == 1``."
    "``@.a =~ 'pattern'``", "The value is a string and ``re.search()`` finds the pattern in it."

The pattern of ``=~`` must be a string literal.
For the risks of using patterns in a filter, see :doc:`/explanation/security/regular-expressions`.

A named operator or arithmetic can be used in the query of a comparison.

..  code-block:: pycon

    >>> data = {
    ...     "books": [
    ...         {"title": "Moby Dick", "tags": ["fiction", "sea"], "price": 8},
    ...         {"title": "Emma", "tags": ["fiction"], "price": 5},
    ...     ],
    ... }
    >>> find("$.books[?@.price = 5].title", data)
    ['Emma']
    >>> find("$.books[?@.title =~ '^M'].title", data)
    ['Moby Dick']
    >>> find("$.books[?@.tags.`len` > 1].title", data)
    ['Moby Dick']
    >>> find("$.books[?@.price * 2 > 12].title", data)
    ['Moby Dick']


Automatic IDs
=============

While :data:`jsonpath_ng.jsonpath.auto_id_field` is set to a name,
a node that lacks a member with that name has an ID member,
and the value of the member is the path to the node.
An ID that a node already has is used in the paths of the nodes inside of it.

..  code-block:: pycon

    >>> import jsonpath_ng.jsonpath
    >>> jsonpath_ng.jsonpath.auto_id_field = "id"
    >>> data = {"foo": [{"id": "bizzle"}, {"baz": 3}]}
    >>> find_basic("foo[*].id", data)
    ['foo.bizzle', 'foo.[1]']
    >>> data = {"id": "root", "foo": [{"id": "bizzle"}, {"baz": 3}]}
    >>> find_basic("foo[*].id", data)
    ['root.foo.bizzle', 'root.foo.[1]']
    >>> jsonpath_ng.jsonpath.auto_id_field = None


Deprecated syntax
=================

jsonpath-ng accepts this syntax and issues a :exc:`DeprecationWarning`.
Use the replacement instead.
:doc:`/how-to/upgrade-to-v2` has the details of each.

..  csv-table::
    :header: "ID", "Deprecated", "Replace with"

    ":ref:`V2DEP01 <v2dep01>`", "``a | b``", "Run each query and concatenate the matches"
    ":ref:`V2DEP02 <v2dep02>`", "``a & b``", "Nothing; it never worked"
    ":ref:`V2DEP04 <v2dep04>`", "``&`` in a filter", "``&&``"
    ":ref:`V2DEP05 <v2dep05>`", "``@.a == foo``", "``@.a == 'foo'``"
