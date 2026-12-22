"""The package declares its public names, so type checkers see them (#352).

Without ``__all__``, pyright reports ``from jsonpath_ng import parse`` as a
private import and suggests the submodule instead, even though the import is in
the README and is the documented entry point.
"""

import jsonpath_ng


def test_public_names_are_exported():
    for name in jsonpath_ng.__all__:
        assert hasattr(jsonpath_ng, name), f"{name} is in __all__ but not importable"


def test_documented_import_is_public():
    assert "parse" in jsonpath_ng.__all__


def test_every_public_class_is_listed():
    import inspect

    from jsonpath_ng import jsonpath

    classes = {
        name
        for name, obj in vars(jsonpath).items()
        if inspect.isclass(obj) and not name.startswith("_") and obj.__module__ == jsonpath.__name__
    }
    missing = sorted(classes - set(jsonpath_ng.__all__))
    assert not missing, f"public classes missing from __all__: {missing}"
