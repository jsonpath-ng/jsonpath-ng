Modifying data with jsonpath-ng
###############################

In this tutorial we will change values in a document,
and then remove values from it,
using the expressions we first met in :doc:`getting-started`.


Set up
======

We begin with the same document and expression as before.

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> data = {"foo": [{"baz": 1}, {"baz": 2}]}
    >>> expression = jsonpath_ng.parser.parse("foo[*].baz")


Change every selected value
===========================

To set every value that the expression selects,
we call ``update()`` with the document and the new value.

..  code-block:: pycon

    >>> expression.update(data, 3)
    {'foo': [{'baz': 3}, {'baz': 3}]}

Both ``baz`` values are now ``3``.

``update()`` changed our document itself,
and it returned that same document.
We can see the change in ``data``:

..  code-block:: pycon

    >>> data
    {'foo': [{'baz': 3}, {'baz': 3}]}


Change one value
================

Every match has a ``full_path``, which leads to just that value.
To change only the first value, we find the matches
and update using the first match's ``full_path``.

..  code-block:: pycon

    >>> matches = expression.find(data)
    >>> matches[0].full_path.update(data, 4)
    {'foo': [{'baz': 4}, {'baz': 3}]}

Only the first ``baz`` changed.


Remove values
=============

To remove values, we call ``filter()`` with a function.
The function receives each selected value,
and a value is removed when the function returns ``True``.

First, we start again with a fresh document.
We select each item of the list ``foo``,
and remove the items whose ``baz`` is ``2``.

..  code-block:: pycon

    >>> data = {"foo": [{"baz": 1}, {"baz": 2}]}
    >>> items = jsonpath_ng.parser.parse("foo[*]")
    >>> items.filter(lambda item: item["baz"] == 2, data)
    {'foo': [{'baz': 1}]}

The second item is gone.
Like ``update()``, ``filter()`` changed our document:

..  code-block:: pycon

    >>> data
    {'foo': [{'baz': 1}]}


What we have done
=================

We set every selected value, set a single value,
and removed values that matched a test.

For more ways to select and change values, see the :doc:`/how-to/index`.
For every attribute and method, see the :doc:`/reference/index`.
