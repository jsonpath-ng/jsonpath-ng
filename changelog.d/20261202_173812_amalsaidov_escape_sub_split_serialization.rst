Fixed
-----

*   Escape backslashes and back-quotes when serializing ``sub`` and ``split``
    operators so that ``str()`` re-parses to an equivalent expression instead
    of silently corrupting the pattern (for example, ``\\d`` no longer
    degrades to ``d``).
