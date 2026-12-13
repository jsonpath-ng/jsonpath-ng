"""
Count the matches of a query that chains descendant segments.

Each additional ``..*`` multiplies the number of matches,
so a document nested to depth *d* produces *d* choose *k* matches
for *k* segments.
"""

from jsonpath_ng.parser import parse


def nested(depth):
    """Return a document in which each object contains the next, `depth` times."""

    document = 1
    for _ in range(depth):
        document = {"a": document}
    return document


def match_count(depth, segments):
    """Return the query and the number of matches that it finds."""

    query = "$" + "..*" * segments
    return query, len(parse(query).find(nested(depth)))


if __name__ == "__main__":
    for segments in range(1, 5):
        query, count = match_count(50, segments)
        print(f"{query}: {count:,} matches")
