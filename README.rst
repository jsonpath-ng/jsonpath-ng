jsonpath-ng
===========

jsonpath-ng is a JSONPath library for Python
that aims to be standards compliant, as defined in `RFC 9535`_.

---------------------------------------------------------------------------

jsonpath-ng selects values from JSON-like data, and it can update and remove them.
Its expressions are first-class objects
that are easy to analyze, transform, parse, print, and extend.

Install it with pip:

..  code-block:: shell

    pip install --upgrade jsonpath-ng

Then select values from a document:

..  code:: pycon

    >>> data = {"foo": [{"baz": 1}, {"baz": 2}]}
    >>> import jsonpath_ng.parser
    >>> expression = jsonpath_ng.parser.parse("foo[*].baz")
    >>> [match.value for match in expression.find(data)]
    [1, 2]


Documentation
-------------

The `documentation`_ is hosted on Read the Docs.


..  Links
..  -----
..
..  _RFC 9535: https://www.rfc-editor.org/info/rfc9535/
..  _documentation: https://jsonpath-ng.readthedocs.io/en/latest/
