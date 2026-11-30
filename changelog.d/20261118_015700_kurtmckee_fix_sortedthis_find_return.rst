Fixed
-----

*   Fix ``sorted`` raising exceptions when applied to incompatible values.

    Previously, ``TypeError`` or ``AttributeError`` could be raised.

    Queries like ``$.a.`sorted``` and ``$.a[/b]`` now select nothing
    if ``a`` is a scalar, or if ``a`` is an object
    and the query uses sort expressions, as RFC 9535 selectors do.
