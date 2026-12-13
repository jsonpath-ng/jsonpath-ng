About the two parsers
#####################

jsonpath-ng has two functions that parse a query string:
:func:`jsonpath_ng.parser.parse` and :func:`jsonpath_ng.ext.parse`.
This page explains why there are two, and how to choose between them.


Why there are two
=================

jsonpath-ng was originally forked from `jsonpath-rw`_
and the extensions of another fork, `jsonpath-rw-ext`_,
were copied in under the ``jsonpath_ng.ext`` module.

Each parser has its own lexer and its own grammar.

Neither is :rfc:`9535` compliant,
because RFC 9535 was formalized 17 years after JSONPath was first published,
and more than 10 years after jsonpath-rw was first created.


Choosing a parser
=================

Use :func:`jsonpath_ng.ext.parse` if a query needs filters,
arithmetic, or named operators such as ```len```.
:doc:`/reference/syntax` and :doc:`/reference/extensions`
say which syntax needs it.
Use :func:`jsonpath_ng.parser.parse` otherwise.

For query strings that come from an untrusted source,
:func:`jsonpath_ng.parser.parse` is the safer choice,
because it has no regular expressions or arithmetic.
See :doc:`security/untrusted-queries`.


The parsers will be replaced
============================

Both parsers are built with PLY,
which jsonpath-ng v2 will replace.
See :doc:`about-v2`.


..  Links
..  -----
..  _`jsonpath-rw`: https://github.com/kennknowles/python-jsonpath-rw
..  _`jsonpath-rw-ext`: https://pypi.python.org/pypi/jsonpath-rw-ext/
