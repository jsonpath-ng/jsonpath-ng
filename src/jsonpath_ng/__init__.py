import warnings

from ._deprecations import _DEPRECATED_CLASS_NAMES
from ._deprecations import _deprecated_class_warning
from ._deprecations import get_v2_deprecation_warning
from .jsonpath import *  # noqa
from .parser import parse  # noqa

__all__ = [
    "AutoIdForDatum",
    "Child",
    "DatumInContext",
    "Descendants",
    "Fields",
    "Index",
    "JSONPath",
    "Parent",
    "Root",
    "Slice",
    "This",
    "Where",
    "WhereNot",
    "Wildcard",
    "parse",
]


def __getattr__(name: str) -> object:
    if name in _DEPRECATED_CLASS_NAMES:
        from . import jsonpath

        warnings.warn(_deprecated_class_warning(name), stacklevel=2)
        return getattr(jsonpath, f"_{name}")
    if name == "__version__":
        warning = get_v2_deprecation_warning(
            "V2DEP11",
            "The `__version__` attribute is deprecated. "
            'Use `importlib.metadata.version("jsonpath-ng")` instead.',
        )
        warnings.warn(warning, stacklevel=2)
        import importlib.metadata

        return importlib.metadata.version("jsonpath-ng")
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
