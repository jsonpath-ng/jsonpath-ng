Fixed
-----

*   Fix ``sorted`` raising ``TypeError`` when the values can't be ordered.

    Queries like ``$.a.`sorted``` and ``$.a[/b]`` now select nothing
    if ``a`` holds values (or ``b`` fields) that Python can't compare,
    such as a number and a string, or a number and ``null``.
