Getting started with jsonpath-ng
################################

In this tutorial we will install jsonpath-ng,
select values from a JSON document,
and find out where in the document each value came from.


Install jsonpath-ng
===================

First, install jsonpath-ng:

..  code-block:: shell

    pip install --upgrade jsonpath-ng

Now, start Python by running ``python``.
We will type each line that begins with ``>>>`` into it.


Select values
=============

We begin with a small document.
It has one key, ``foo``, that holds a list of two objects.

..  code-block:: pycon

    >>> data = {"foo": [{"baz": 1}, {"baz": 2}]}

Next, we import jsonpath-ng's parser
and use it to turn the query ``foo[*].baz`` into an expression.

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> expression = jsonpath_ng.parser.parse("foo[*].baz")

The query means "the ``baz`` of every object in the list ``foo``".
Now we ask the expression to find those values in our document.
Each one is returned as a match, and a match's ``value`` is the value found.

..  code-block:: pycon

    >>> [match.value for match in expression.find(data)]
    [1, 2]

We selected both ``baz`` values.


Find where each value came from
===============================

Every match remembers where it came from.
Its ``full_path`` is the route from the top of the document to the value.

..  code-block:: pycon

    >>> [str(match.full_path) for match in expression.find(data)]
    ['foo.[0].baz', 'foo.[1].baz']

The first value is the ``baz`` of item ``0`` of ``foo``,
and the second is the ``baz`` of item ``1``.


Load a document from JSON
=========================

Documents usually arrive as JSON text.
We use Python's ``json`` module to turn the text into a document,
and then we select values from it as before.

..  code-block:: pycon

    >>> import json
    >>> data = json.loads('{"foo": [{"baz": 1}, {"baz": 2}]}')
    >>> [match.value for match in expression.find(data)]
    [1, 2]

If the JSON is in a file, ``json.load()`` reads it from the open file instead:

..  code-block:: python

    with open("myfile.json") as f:
        data = json.load(f)


Select values with a condition
==============================

The parser we have used so far understands paths.
To select only some values, we choose them with a condition,
and that needs jsonpath-ng's extended parser.

Here we select every ``baz`` that is greater than ``1``.

..  code-block:: pycon

    >>> import jsonpath_ng.ext
    >>> conditional = jsonpath_ng.ext.parse("foo[?@.baz > 1].baz")
    >>> [match.value for match in conditional.find(data)]
    [2]

Only the second value met the condition.


What we have done
=================

We installed jsonpath-ng, selected values from a document,
found each value's path, loaded a document from JSON,
and selected values with a condition.

To change the values we found, continue with :doc:`modifying-data`.
For more about the two parsers, see :doc:`/explanation/about-the-two-parsers`.
