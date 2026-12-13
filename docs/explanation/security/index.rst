About security
##############

jsonpath-ng does not limit how much time, memory, or recursion
a query uses on the data that it searches.
A query string, a regular expression, or a document from an untrusted source
can therefore make a program run for hours or exhaust its memory.

:rfc:`9535` warns that JSONPath implementations are open to this kind of attack,
and that they need "appropriate resource management" to mitigate it.
jsonpath-ng leaves resource management to the application.

To protect an application, see :doc:`/how-to/handle-untrusted-input`.

..  include:: disclaimer.txt


Hazards
=======

..  csv-table::
    :header: "Hazard", "Untrusted input that triggers it", "Details"
    :widths: 30, 30, 40

    "Regular expression backtracking", "A query, or data matched by a regular expression", ":doc:`regular-expressions`"
    "Arithmetic that multiplies the size of its result", "A query", ":doc:`untrusted-queries`"
    "Chained descendant segments (``..``)", "A query, or deeply nested data", ":doc:`untrusted-queries`"
    "Recursive data", "Data", ":doc:`untrusted-data`"
    "Data that shares values through references", "Data", ":doc:`untrusted-data`"

Each page includes small reproducer files,
and the test suite runs them at a reduced size.
Run a reproducer only on a system where a hang or an out-of-memory failure is acceptable.


..  toctree::
    :hidden:

    regular-expressions
    untrusted-queries
    untrusted-data
