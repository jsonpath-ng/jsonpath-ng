Expressions and matches
#######################

A parser returns an *expression*, which is a tree of the node classes below.
An expression can also be built by hand
by passing nodes to the classes that combine them.
These two expressions are equal:

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> from jsonpath_ng.jsonpath import Child, Fields, Index, Root
    >>> built = Child(Child(Root(), Fields("a")), Index(0))
    >>> built == jsonpath_ng.parser.parse("$.a[0]")
    True
    >>> str(built)
    '$.a.[0]'

The classes and the attribute below are in the ``jsonpath_ng.jsonpath`` module.

..  module:: jsonpath_ng.jsonpath


Evaluating an expression
========================

Every node class inherits the methods of :class:`JSONPath`.

..  autoclass:: JSONPath
    :members: find, find_or_create, update, update_or_create, filter, child, make_datum


Nodes
=====

Root and current value
----------------------

..  autoclass:: Root

..  autoclass:: This

Combining expressions
---------------------

..  autoclass:: Child

..  autoclass:: Parent

..  autoclass:: Where

..  autoclass:: WhereNot

..  autoclass:: Descendants

Selecting children
------------------

..  autoclass:: Fields

..  autoclass:: Wildcard

..  autoclass:: Index

..  autoclass:: Slice


Matches
=======

..  autoclass:: DatumInContext
    :members: value, path, context, full_path, id_pseudopath, in_context, wrap

..  autoclass:: AutoIdForDatum

..  autodata:: auto_id_field
    :no-value:
