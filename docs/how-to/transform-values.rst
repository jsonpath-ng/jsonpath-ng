How to transform values
#######################

This page shows how to compute new values from a document,
how to change the values in a document,
and how to remove them.


The examples on this page change this document.

..  code-block:: pycon

    >>> data = {
    ...     "items": [
    ...         {"name": "ada lovelace", "qty": 2, "price": 5},
    ...         {"name": "alan turing", "qty": 3, "price": 4},
    ...     ]
    ... }


Replace values in the document
==============================

Parse the query and call ``update()`` with the new value.
Every value that the query selects is replaced.
``update()`` changes the document in place and returns it,
so the example copies the document to keep the original.

..  code-block:: pycon

    >>> import copy
    >>> import jsonpath_ng.ext
    >>> import jsonpath_ng.parser
    >>> expression = jsonpath_ng.parser.parse("$.items[*].price")
    >>> expression.update(copy.deepcopy(data), 0)["items"]
    [{'name': 'ada lovelace', 'qty': 2, 'price': 0}, {'name': 'alan turing', 'qty': 3, 'price': 0}]

``update()`` ignores a query that selects nothing;
see `Add values that do not exist`_ to create them.

Filters can select the values to replace.
Only the matching nodes are changed.

..  code-block:: pycon

    >>> orders = {"items": [{"qty": 2}, {"qty": 3}]}
    >>> jsonpath_ng.ext.parse("$.items[?@.qty > 2].qty").update(orders, 0)
    {'items': [{'qty': 2}, {'qty': 0}]}


Compute each new value from the old one
=======================================

Pass a function instead of a value.
``update()`` calls it as ``function(value, container, key)``
for every match and replaces the match with what the function returns.
``container`` is the dictionary or list that holds the value,
and ``key`` is the name or index of the value in the container.
A function that returns ``None`` leaves the value as it is.

The query must end with a field name, a wildcard, or an index.

..  code-block:: pycon

    >>> expression = jsonpath_ng.parser.parse("$.items[*].name")
    >>> expression.update(data, lambda value, container, key: value.title())["items"]
    [{'name': 'Ada Lovelace', 'qty': 2, 'price': 5}, {'name': 'Alan Turing', 'qty': 3, 'price': 4}]

Use ``container`` to compute a value from its siblings.

..  code-block:: pycon

    >>> expression = jsonpath_ng.parser.parse("$.items[*].qty")
    >>> expression.update(data, lambda value, container, key: value * container["price"])["items"]
    [{'name': 'Ada Lovelace', 'qty': 10, 'price': 5}, {'name': 'Alan Turing', 'qty': 12, 'price': 4}]


Add values that do not exist
============================

Call ``update_or_create()`` to create the parts of the document that are missing.
Each missing member is created as an empty dictionary,
and the last one is then replaced with the value.

..  code-block:: pycon

    >>> expression = jsonpath_ng.parser.parse("$.items[*].tax")
    >>> expression.update(data, 1)["items"][0]
    {'name': 'Ada Lovelace', 'qty': 10, 'price': 5}
    >>> expression.update_or_create(data, 1)["items"][0]
    {'name': 'Ada Lovelace', 'qty': 10, 'price': 5, 'tax': 1}
    >>> jsonpath_ng.parser.parse("$.store.open").update_or_create(data, True)["store"]
    {'open': True}

A function is also accepted.
For a member that does not exist yet, it receives an empty dictionary as the ``value``.


Change one of the matches
=========================

Evaluate the ``full_path`` of a match to change only that value.

..  code-block:: pycon

    >>> matches = jsonpath_ng.parser.parse("$.items[*].name").find(data)
    >>> matches[1].full_path.update(data, "Alan M. Turing")["items"][1]["name"]
    'Alan M. Turing'


Remove values from the document
===============================

Call ``filter()`` with a function that decides what to remove.
It is called with the value of each match
and the match is removed if the function returns a true value.
``filter()`` changes the document in place and returns it.

..  code-block:: pycon

    >>> jsonpath_ng.parser.parse("$.items[*].tax").filter(lambda value: True, data)["items"][0]
    {'name': 'Ada Lovelace', 'qty': 10, 'price': 5}
    >>> jsonpath_ng.parser.parse("$.items[*]").filter(lambda item: item["qty"] > 10, data)["items"]
    [{'name': 'Ada Lovelace', 'qty': 10, 'price': 5}]

When a filter selector can express the condition,
remove every match.

..  code-block:: pycon

    >>> orders = {"items": [{"qty": 2}, {"qty": 3}]}
    >>> jsonpath_ng.ext.parse("$.items[?@.qty > 2]").filter(lambda item: True, orders)
    {'items': [{'qty': 2}]}
