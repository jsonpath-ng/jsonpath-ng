from jsonpath_ng import JSONPath
from jsonpath_ng import parse
from jsonpath_ng.ext import parse as ext_parse

expr: JSONPath = parse("$.a")
ext_expr: JSONPath = ext_parse("$.a")
