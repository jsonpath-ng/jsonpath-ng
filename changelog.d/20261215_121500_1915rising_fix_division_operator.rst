Fixed
-----

*   Fix the extended parser rejecting the division operator.

    A ``/`` outside a bracketed sort list is now lexed as the division
    operator instead of a sort direction, so expressions like
    ``$.A / 80`` parse and evaluate. (#17)
