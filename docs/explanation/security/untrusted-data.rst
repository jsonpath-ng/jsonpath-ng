About untrusted data
####################

..  include:: disclaimer.txt

A document does not need to be large to make a query run for hours or exhaust memory.
A query that contains ``..`` visits every value nested inside the document,
and a document can describe far more values than it contains.

JSON text always describes a tree of finite size.
YAML does not:
an *anchor* gives a value a name, and an *alias* refers to that value again.
Data that was built in Python can also refer to the same value in more than one place.
Parsers like PyYAML build one object and refer to it from every alias.

An untrusted document can also contain text that makes a regular expression backtrack catastrophically.
See :doc:`regular-expressions`.


Recursive data
==============

An alias can refer to a value that contains it, and the data is then recursive.
A query that contains ``..`` never finishes on recursive data,
because the search keeps going into the same values.
``find()``, ``update()``, and ``filter()`` behave this way
with both :func:`jsonpath_ng.parser.parse` and :func:`jsonpath_ng.ext.parse`.

``$..name`` never finishes on the data that this YAML file describes:

..  literalinclude:: reproducers/recursive.yaml
    :language: yaml


Shared values
=============

Data that are not recursive can still describe an enormous number of values.
The example YAML file below is under 1,000 bytes,
but the list ``level10`` contains 3\ :sup:`10` = 59,049 copies of ``"x"``
and 147,621 values in all.
Each additional level multiplies the number of values by three,
so a few more lines make a search run for hours or exhaust memory.
``$.level10..*`` makes a match for every one of those values.

..  literalinclude:: reproducers/aliases.yaml
    :language: yaml


Deeply nested data
==================

Queries that chain several ``..`` multiply their matches in deeply nested data,
as described in :doc:`untrusted-queries`,
including queries that you wrote yourself.
In data that is nested to depth *d*, where each value contains only the next,
a query with *k* descendant segments finds *d* choose *k* matches.

For ideas to protect an application, see :doc:`/how-to/handle-untrusted-input`.
