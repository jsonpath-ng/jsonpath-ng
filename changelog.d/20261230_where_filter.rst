Fixed
-----

*   Fix ``Where.filter`` (and ``WhereNot.filter``) removing nothing.
    Matches of ``where``/``wherenot`` expressions are now removed
    from the data when the filter function returns a true value.
