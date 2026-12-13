About untrusted queries
#######################

..  include:: disclaimer.txt

A short query string can make jsonpath-ng do an enormous amount of work
or build an enormous result.
Limiting the length of a query does not, by itself, prevent this,
because the amount of work depends on the query's structure.

An untrusted query can also contain a regular expression that backtracks catastrophically.
See :doc:`regular-expressions`.


Arithmetic
==========

The extended parser, :func:`jsonpath_ng.ext.parse`, supports arithmetic on strings and lists.
Multiplying a string or a list repeats it,
so each factor in a query multiplies the length of the result.

``$.a * 1000 * 1000`` is 17 characters long.
If ``a`` is a string of 100 characters,
the value that the query builds has 100,000,000 characters.
The same query builds a list of 100,000,000 items from a list of 100 items.

..  literalinclude:: reproducers/amplification.py
    :language: python

:func:`jsonpath_ng.parser.parse` does not support arithmetic.


Chained descendant segments
===========================

Each ``..`` in a query searches every value nested inside the previous matches,
and a value is a match once for every way that the query reaches it.
Both parsers behave this way.
:rfc:`9535` specifies that a nodelist keeps duplicate nodes.

In a document that is nested to depth *d*,
where each value contains only the next,
a query with *k* descendant segments, like ``$..*..*..*``, has *d* choose *k* matches.
The 13-character query ``$..*..*..*..*`` finds 3,921,225 matches
in such a document that is nested to depth 100.
Data that is nested deeply can be very small, so the document does not need to be large.

..  literalinclude:: reproducers/descendants.py
    :language: python

Queries that you write are also affected
when they contain several ``..`` and the data is untrusted.
See :doc:`untrusted-data`.

For ideas to reduce these hazards, see :doc:`/how-to/handle-untrusted-input`.
