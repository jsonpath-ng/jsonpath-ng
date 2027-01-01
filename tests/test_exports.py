import jsonpath_ng
import jsonpath_ng.ext
import jsonpath_ng.jsonpath


def test_core_all_exports():
    assert "parse" in jsonpath_ng.__all__
    for name in jsonpath_ng.jsonpath.__all__:
        assert name in jsonpath_ng.__all__
    for name in jsonpath_ng.__all__:
        assert not name.startswith("_")
        assert hasattr(jsonpath_ng, name)


def test_core_all_excludes_internal_and_deprecated_names():
    for name in (
        "Union",
        "Intersect",
        "__version__",
        "logger",
        "logging",
        "warnings",
    ):
        assert name not in jsonpath_ng.__all__


def test_ext_all_exports():
    assert jsonpath_ng.ext.__all__ == ("parse",)
    assert hasattr(jsonpath_ng.ext, "parse")
