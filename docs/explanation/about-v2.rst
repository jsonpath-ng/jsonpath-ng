About jsonpath-ng v2
####################

jsonpath-ng v2 will remove or change several features
that v1.x already warns about with a :exc:`DeprecationWarning`.
This page explains why.

To update your code, see :doc:`/how-to/upgrade-to-v2`.


RFC 9535 compliance
===================

:rfc:`9535` is the standard for JSONPath.

However, the RFC was only formalized in 2024,
17 years after JSONPath was first documented by Stefan Gössner.
Before the RFC was formalized, JSONPath implementations disagreed with each other,
and jsonpath-ng accumulated unique syntax and behavior of its own.

jsonpath-ng v2 will offer strict compliance with RFC 9535,
and most of the deprecations remove something that the RFC does not describe,
or something that behaves differently from the way the RFC says it must.
In some cases, removals are necessary to make room for RFC compliance.

Therefore, deprecations are being introduced in v1
to help inform developers of, and prepare them for, v2 removals.


PLY replacement
===============

The lexer and parser that jsonpath-ng uses, PLY, will be replaced and removed in v2.
Its design has some technical characteristics that are not ideal
in a production software package.

Therefore, PLY will be replaced and removed in v2.
