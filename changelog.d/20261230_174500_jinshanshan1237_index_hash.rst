Fixed
-----

*   Fix ``Index`` objects that compare equal hashing differently when their
    indices are given in a different order, which broke dict and set lookups.
