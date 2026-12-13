About regular expression backtracking
#####################################

..  include:: disclaimer.txt

Python's ``re`` module can take exponential time to search a string
when a pattern has nested or overlapping repetition, like ``^(a+)+$``,
and the string almost matches but fails at the end.

jsonpath-ng passes regular expressions to ``re`` unmodified
in two places that only the extended parser, :func:`jsonpath_ng.ext.parse`, provides:

*   The ``=~`` operator in a filter, like ``$[?@.a =~ 'pattern']``,
    which searches each string value with ``re.search()``.
*   The ``sub`` named operator, like ``$.a.`sub(/pattern/, replacement)```,
    which compiles the pattern when the query is parsed
    and then replaces matches in each value.

:func:`jsonpath_ng.parser.parse` supports neither.


Who controls the pattern and the text
=====================================

The slowdown depends on both the pattern and the text that it searches,
so either one can come from an attacker:

*   An untrusted *query* can contain a pattern that backtracks catastrophically.
    The text can be any long string in the data,
    because some patterns backtrack catastrophically on almost any text,
    so the attacker needs no control over the data.
*   An untrusted *document* can contain text that backtracks catastrophically
    when searched by a pattern that you wrote.
    A pattern that looks harmless can be vulnerable.


Reproducer
==========

This script times both operators on text that almost matches ``^(a+)+$``.

..  literalinclude:: reproducers/redos.py
    :language: python


Mitigations
===========

*   Do not accept queries that contain ``=~`` or ``sub`` from untrusted sources.
    :func:`jsonpath_ng.parser.parse` rejects them.
*   Write patterns without nested or overlapping repetition,
    like ``(a+)+``, ``(a|a)*``, or ``(.*a)*``.
*   Limit the length of the text before it is searched.
*   Run the query in a separate process with a timeout.

For ideas, see :doc:`/how-to/handle-untrusted-input`.
