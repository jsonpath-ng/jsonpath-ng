"""
Time queries whose regular expression backtracks catastrophically.

Each two characters added to the text make the search about four times slower.
"""

import time

from jsonpath_ng.ext import parse

FILTER_QUERY = "$[?@.a =~ '^(a+)+$']"
SUB_QUERY = "$[*].a.`sub(/^(a+)+$/, x)`"


def seconds(query, length):
    """Return the seconds that `query` takes to search `length` characters."""

    expression = parse(query)
    data = [{"a": "a" * length + "!"}]
    start = time.perf_counter()
    expression.find(data)
    return time.perf_counter() - start


if __name__ == "__main__":
    for length in range(16, 26, 2):
        print(
            f"{length} characters:"
            f" filter {seconds(FILTER_QUERY, length):.3f} s,"
            f" sub {seconds(SUB_QUERY, length):.3f} s"
        )
