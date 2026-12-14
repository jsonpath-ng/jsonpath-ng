Parsing
#######

Each parser turns a JSONPath string into an expression,
which is an instance of a :class:`~jsonpath_ng.jsonpath.JSONPath` subclass.
Every ``parse()`` call returns a new expression.

``jsonpath_ng.parser.parse()`` does not understand extensions
such as filters and arithmetic.
``jsonpath_ng.ext.parse()`` understands everything
that ``jsonpath_ng.parser.parse()`` does, and also those extensions.

..  code-block:: pycon

    >>> import jsonpath_ng.ext
    >>> import jsonpath_ng.parser
    >>> data = {"prices": [4, 12]}
    >>> [m.value for m in jsonpath_ng.parser.parse("$.prices[*]").find(data)]
    [4, 12]
    >>> [m.value for m in jsonpath_ng.ext.parse("$.prices[?@ > 5]").find(data)]
    [12]

..  autofunction:: jsonpath_ng.parser.parse

..  autofunction:: jsonpath_ng.ext.parse
