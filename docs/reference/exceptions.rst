Exceptions
##########

..  module:: jsonpath_ng.exceptions

Parsing a string with :func:`jsonpath_ng.parser.parse` or :func:`jsonpath_ng.ext.parse`
raises :exc:`JsonPathLexerError` or :exc:`JsonPathParserError`
if the string is not valid.

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> from jsonpath_ng.exceptions import JsonPathLexerError, JsonPathParserError
    >>> try:
    ...     jsonpath_ng.parser.parse("$.'a")
    ... except JsonPathLexerError as error:
    ...     print(error)
    Unexpected EOF in string literal or identifier
    >>> try:
    ...     jsonpath_ng.parser.parse("$.a.")
    ... except JsonPathParserError as error:
    ...     print(error)
    Parse error near the end of string!

..  autoexception:: JSONPathError

..  autoexception:: JsonPathLexerError

..  autoexception:: JsonPathParserError
