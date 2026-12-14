About RFC 9535
##############

:rfc:`9535` is the IETF standard for JSONPath.
It was published in February 2024.
This page explains the model that the RFC uses,
because the syntax in :doc:`/reference/syntax` is easier to follow
with that model in mind.


Why a standard matters
======================

JSONPath was first described by Stefan Gössner in 2007,
and for 17 years each implementation interpreted that description in its own way.
RFC 9535 settles the questions that the description left open,
such as what a query returns when the data lacks a member,
or how a slice treats an out-of-range bound.

Implementations that follow the RFC agree with each other on those questions.
That is why jsonpath-ng is moving toward the RFC:
see :doc:`about-v2`.


Nodes and nodelists
===================

A *node* is a JSON value together with its location in the document.
A *nodelist* is an ordered list of nodes.
Every query takes a document and produces a nodelist.

In jsonpath-ng, :meth:`~jsonpath_ng.jsonpath.JSONPath.find` returns the nodelist.
Each element of the list is a node:
``value`` is the JSON value, and ``full_path`` is its location.

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> data = {"numbers": [10, 20, 30, 40, 50]}
    >>> nodelist = jsonpath_ng.parser.parse("$.numbers[1:3]").find(data)
    >>> [(str(node.full_path), node.value) for node in nodelist]
    [('numbers.[1]', 20), ('numbers.[2]', 30)]


Segments and selectors
======================

A query is evaluated from left to right.
The root identifier ``$`` produces a nodelist that contains only the document itself.
Each *segment* that follows takes the nodelist from the segment before it
and produces a new nodelist.

A segment works on one input node at a time.
For each input node, its *selectors* select zero or more nodes from among
the children of that node (child segments),
or from among the children of that node and all of its descendants (descendant segments).
The nodes that the segment selected for every input node are joined, in order,
to form the segment's nodelist.
The nodelist from the last segment is the result of the query.

For example, ``$.store.book[?@.price < 10].title`` evaluates in these steps:

..  csv-table::
    :header: "Segment", "Nodelist after the segment"

    "``$``", "The document."
    "``.store``", "The ``store`` object."
    "``.book``", "The ``book`` array."
    "``[?@.price < 10]``", "The books that cost less than 10."
    "``.title``", "The titles of those books."

Two properties follow from this model:

*   A query never fails because the data lacks something.
    When a selector finds nothing, the nodelist is empty,
    and a segment that receives an empty nodelist produces an empty nodelist.
    An empty nodelist is a valid result.
*   Duplicate nodes are not removed.
    If two selectors select the same node, the node appears twice in the nodelist.

..  code-block:: pycon

    >>> from jsonpath_ng.parser import parse
    >>> data = {"book": {"title": "Moby Dick"}}
    >>> [m.value for m in parse("$.missing.title").find(data)]
    []
    >>> [m.value for m in parse("$.book['title','title']").find(data)]
    ['Moby Dick', 'Moby Dick']

Duplicates matter for resource use.
See :doc:`security/untrusted-queries`.


How jsonpath-ng relates to RFC 9535
===================================

jsonpath-ng was written before the RFC existed,
and it has some syntax and behavior of its own.
:doc:`about-v2` describes how jsonpath-ng v2 will align with the RFC.

The RFC defines filter selectors,
but :func:`jsonpath_ng.parser.parse` does not understand them.
:func:`jsonpath_ng.ext.parse` does.
Use :func:`jsonpath_ng.ext.parse` for queries that contain a filter.

The text of the RFC and its errata are included in :doc:`/rfc9535/index`.
