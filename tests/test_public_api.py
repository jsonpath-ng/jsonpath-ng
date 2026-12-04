import jsonpath_ng
import jsonpath_ng.jsonpath


def test_all_is_defined():
    assert hasattr(jsonpath_ng, "__all__")
    assert hasattr(jsonpath_ng.jsonpath, "__all__")


def test_all_lists_the_public_api():
    assert "parse" in jsonpath_ng.__all__

    for name in (
        "AutoIdForDatum",
        "Child",
        "Container",
        "DatumInContext",
        "Descendants",
        "Fields",
        "FilterFunction",
        "Index",
        "JSONPath",
        "JSONPathError",
        "LIST_KEY",
        "NOT_SET",
        "Parent",
        "Root",
        "Slice",
        "This",
        "Where",
        "WhereNot",
        "Wildcard",
        "auto_id_field",
        "parse",
    ):
        assert name in jsonpath_ng.__all__
        assert hasattr(jsonpath_ng, name)


def test_package_all_is_the_jsonpath_all_plus_parse():
    assert jsonpath_ng.__all__ == [*jsonpath_ng.jsonpath.__all__, "parse"]


def test_all_excludes_private_names():
    assert not [name for name in jsonpath_ng.__all__ if name.startswith("_")]

    # Deprecated names are only available through `__getattr__`,
    # and must not be treated as part of the public API.
    assert "Union" not in jsonpath_ng.__all__
    assert "Intersect" not in jsonpath_ng.__all__

    # Imported modules must not leak into the public API.
    for name in (
        "annotations",
        "exceptions",
        "itertools",
        "jsonpath",
        "lexer",
        "logger",
        "logging",
        "parser",
        "re",
        "typing",
        "warnings",
    ):
        assert name not in jsonpath_ng.__all__


def test_star_import_exports_exactly_all():
    namespace = {}
    exec("from jsonpath_ng import *", namespace)

    # `exec` adds `__builtins__` to the namespace; ignore dunder names.
    exported = {name for name in namespace if not name.startswith("__")}

    assert exported == set(jsonpath_ng.__all__)
