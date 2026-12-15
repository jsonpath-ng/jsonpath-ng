"""The documented parser imports are public exports for type checkers."""

from jsonpath_ng import parse
from jsonpath_ng.ext import parse as extended_parse

parse("$.value")
extended_parse("$.value")
