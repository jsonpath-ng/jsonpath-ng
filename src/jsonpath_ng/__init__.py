import warnings

from ._deprecations import _DEPRECATED_CLASS_NAMES
from ._deprecations import _deprecated_class_warning
from ._deprecations import get_v2_deprecation_warning
from .jsonpath import LIST_KEY
from .jsonpath import NOT_SET
from .jsonpath import AutoIdForDatum
from .jsonpath import Child
from .jsonpath import Container
from .jsonpath import DatumInContext
from .jsonpath import Descendants
from .jsonpath import Fields
from .jsonpath import FilterFunction
from .jsonpath import Index
from .jsonpath import JSONPath
from .jsonpath import JSONPathError
from .jsonpath import Parent
from .jsonpath import Root
from .jsonpath import Slice
from .jsonpath import This
from .jsonpath import Where
from .jsonpath import WhereNot
from .jsonpath import Wildcard
from .jsonpath import auto_id_field
from .parser import parse

__all__ = (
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
)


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
