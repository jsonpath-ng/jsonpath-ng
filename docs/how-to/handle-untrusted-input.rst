How to handle untrusted input
#############################

This page describes steps that developers can take to better protect an application
that searches data, or runs queries, that come from an untrusted source.
For why these steps are needed, see :doc:`/explanation/security/index`.

..  include:: ../explanation/security/disclaimer.txt


Use fixed queries
=================

If users only need to choose what to look for,
write the queries yourself and let users select among them.
Then only the data is untrusted.


Restrict the queries that users supply
======================================

If users must supply queries, take these steps before running a query.

1.  Parse queries with :func:`jsonpath_ng.parser.parse`, not :func:`jsonpath_ng.ext.parse`.
    :func:`jsonpath_ng.parser.parse` has no arithmetic, regular expressions, nor filters.
    (This guidance will likely change for jsonpath-ng v2, due to RFC 9535 compliance.)

2.  Limit the length of the query,
    and limit the number of ``..`` segments in it.
    A count of the ``..`` characters in the string can only overcount,
    which makes it a safe limit.

3.  Reject the query if it cannot be parsed.
    Parsing raises a :exc:`~jsonpath_ng.exceptions.JSONPathError`.

..  code-block:: pycon

    >>> import jsonpath_ng.parser
    >>> def parse_untrusted(query):
    ...     if len(query) > 200 or query.count("..") > 2:
    ...         raise ValueError("The query is too long or is too complex.")
    ...     return jsonpath_ng.parser.parse(query)
    >>> parse_untrusted("$.store..price")
    Descendants(Child(Root(), Fields('store')), Fields('price'))

..  code-block:: pycon

    >>> parse_untrusted("$..*..*..*")
    Traceback (most recent call last):
    ...
    ValueError: The query is too long or is too complex.

Choose limits that suit your data and your queries.
Limits should be far below the amount of work that stops your application.

If users need the extended parser, apply the same limits,
and see :doc:`/explanation/security/regular-expressions`
to decide whether to reject queries that contain ``=~`` or ``sub``.

The limits above do not bound arithmetic operators,
which can multiply the strings and lists in the data,
so also limit the resources that the query can use, as described below.


Check data before querying it
=============================

Some data formats support recursion and duplicated data content.
YAML and constructed Python data can describe these types of data structures,
so reject data that hold the same list or dictionary in more than one place.
JSON loaded from text never has either.

The code below finds recursive data and data that share values through references.

..  code-block:: pycon

    >>> def has_shared_references(data):
    ...     seen = set()
    ...     stack = [data]
    ...     while stack:
    ...         value = stack.pop()
    ...         if isinstance(value, dict):
    ...             children = value.values()
    ...         elif isinstance(value, list):
    ...             children = value
    ...         else:
    ...             continue
    ...         if id(value) in seen:
    ...             return True
    ...         seen.add(id(value))
    ...         stack.extend(children)
    ...     return False

    >>> has_shared_references({"a": [1, 2], "b": {"c": 3}})
    False

    >>> recursive = {}
    >>> recursive["self"] = recursive
    >>> has_shared_references(recursive)
    True

    >>> shared = [0]
    >>> has_shared_references({"a": shared, "b": shared})
    True

Also limit the size of the data before you load it,
and limit how deeply it can be nested.


Limit the resources that a query can use
========================================

If a query or the data that it searches might still be too costly,
run the query in a separate process.
Stop it if it takes too long, and limit the memory that it can use.
On Unix, the standard library supports both:
use ``subprocess.run(..., timeout=...)`` to stop a process that takes too long,
and use ``resource.setrlimit(resource.RLIMIT_AS, ...)`` in the process to limit its memory.

A separate process can be stopped, and its memory limited, whatever the query is doing,
so this protects against every hazard that the explanation pages describe.
