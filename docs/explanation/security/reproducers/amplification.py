"""
Show that arithmetic multiplies the size of its result.

The result is as long as the text multiplied by every factor in the query.
"""

from jsonpath_ng.ext import parse


def result_length(text_length, *factors):
    """Return the query and the length of the value that it produces."""

    query = "$.a" + "".join(f" * {factor}" for factor in factors)
    [match] = parse(query).find({"a": "x" * text_length})
    return query, len(match.value)


if __name__ == "__main__":
    query, length = result_length(100, 100, 100)
    print(f"A {len(query)}-character query produced {length:,} characters.")
