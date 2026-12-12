import sys
import types
import warnings

_DEPRECATED_CLASS_NAMES = frozenset({"Union", "Intersect"})
_UPGRADE_PAGE_URL = "https://jsonpath-ng.rtfd.io/en/latest/how-to/upgrade-to-v2/"


def get_v2_deprecation_warning(dep_id: str, message: str) -> DeprecationWarning:
    """Build the warning for a deprecation that is documented on the upgrade page.

    ``dep_id`` is the deprecation's full string ID, like ``V2DEP01``.
    It is also the lowercased name of the section on the upgrade page.
    """

    url = f"{_UPGRADE_PAGE_URL}#{dep_id.lower()}"
    return DeprecationWarning(
        f"{dep_id}: {message} "
        f"See {url} for more information. "
        "It will be removed in version 2.0.0."
    )


def _deprecated_class_warning(name: str) -> DeprecationWarning:
    return get_v2_deprecation_warning(
        "V2DEP03", f"`{name}` is deprecated, along with the operator that creates it."
    )


def _warn_about_deprecated_syntax(dep_id: str, message: str) -> None:
    """Warn about syntax that is deprecated, from inside a parser production.

    The parser's productions run deep inside of PLY,
    so a fixed `stacklevel` would attribute the warning to jsonpath-ng's internals.
    The warning is instead attributed to the first caller outside jsonpath-ng,
    which is the code that called `parse()`.
    """

    stacklevel = 1
    frame: types.FrameType | None = sys._getframe(0)
    while frame is not None:
        module = frame.f_globals.get("__name__", "")
        if module != "jsonpath_ng" and not module.startswith("jsonpath_ng."):
            break
        stacklevel += 1
        frame = frame.f_back

    warnings.warn(get_v2_deprecation_warning(dep_id, message), stacklevel=stacklevel)
