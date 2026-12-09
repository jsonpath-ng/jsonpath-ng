class JSONPathError(Exception):
    """
    The base class of the exceptions that jsonpath-ng defines.

    It is raised directly when code assigns to the value
    of a :class:`~jsonpath_ng.jsonpath.AutoIdForDatum`.
    """


class JsonPathLexerError(JSONPathError):
    """A JSONPath string contains text that is not part of the syntax."""


class JsonPathParserError(JSONPathError):
    """A JSONPath string contains valid tokens in an order that is not valid."""
