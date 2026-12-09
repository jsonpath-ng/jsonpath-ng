Parsing
#######

Each parser turns a JSONPath string into an expression,
which is an instance of a :class:`~jsonpath_ng.jsonpath.JSONPath` subclass.
Every ``parse()`` call returns a new expression.

``jsonpath_ng.parse()`` understands the core syntax.
``jsonpath_ng.ext.parse()`` understands the core syntax
and extensions such as filters and arithmetic.

..  code-block:: pycon

    >>> import jsonpath_ng
    >>> import jsonpath_ng.ext
    >>> data = {"prices": [4, 12]}
    >>> [m.value for m in jsonpath_ng.parse("$.prices[*]").find(data)]
    [4, 12]
    >>> [m.value for m in jsonpath_ng.ext.parse("$.prices[?@ > 5]").find(data)]
    [12]

..  autofunction:: jsonpath_ng.parse

..  autofunction:: jsonpath_ng.ext.parse
