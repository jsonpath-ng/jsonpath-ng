"""
Check the ``V2DEP`` deprecation IDs and warnings in the source.

*   The IDs must be sequential.
*   Every ID in the source must have a corresponding label on the upgrade page.
*   The path of the URL in the warnings must be the location of the upgrade page
    in the documentation, like ``/en/latest/how-to/upgrade-to-v2/``.
"""

import pathlib
import re
import sys
import urllib.parse

root = pathlib.Path(__file__).resolve().parents[1]
source_directory = root / "src/jsonpath_ng"
docs_directory = root / "docs"
upgrade_page = docs_directory / "how-to/upgrade-to-v2.rst"
deprecations_module = source_directory / "_deprecations.py"


def find_ids(directory: pathlib.Path) -> set[str]:
    """Find every ``V2DEP`` ID in the Python files below a directory."""

    ids: set[str] = set()
    for path in directory.rglob("*.py"):
        ids.update(re.findall(r"V2DEP\d+", path.read_text(encoding="utf-8")))
    return ids


def find_labels(page: pathlib.Path) -> set[str]:
    """Find every label that is defined in a reStructuredText page."""

    text = page.read_text(encoding="utf-8")
    return set(re.findall(r"^\.\.\s+_([^:\s]+):\s*$", text, flags=re.MULTILINE))


def find_page_url(module: pathlib.Path) -> str | None:
    """Find the URL of the upgrade page that the warnings link to."""

    text = module.read_text(encoding="utf-8")
    match = re.search(r'^_UPGRADE_PAGE_URL = "([^"]*)"$', text, flags=re.MULTILINE)
    return match.group(1) if match else None


def check_page_url(
    url: str | None, page: pathlib.Path, docs: pathlib.Path
) -> list[str]:
    """Return a description of each problem with the URL of the upgrade page."""

    if url is None:
        return ["The _UPGRADE_PAGE_URL assignment was not found."]
    expected_path = f"/en/latest/{page.relative_to(docs).with_suffix('').as_posix()}/"
    actual_path = urllib.parse.urlparse(url).path
    if actual_path != expected_path:
        return [f"The URL path is {actual_path!r}, but the page is {expected_path!r}."]
    return []


def check_ids(ids: set[str], labels: set[str]) -> list[str]:
    """Return a description of each problem with the IDs and the page's labels."""

    errors = [
        f"{dep_id} must be 'V2DEP' followed by two digits."
        for dep_id in sorted(ids)
        if not re.fullmatch(r"V2DEP\d\d", dep_id)
    ]
    numbers = {int(dep_id.removeprefix("V2DEP")) for dep_id in ids}
    errors.extend(
        f"V2DEP{number:02d} is missing, but a higher ID exists."
        for number in range(1, max(numbers, default=0))
        if number not in numbers
    )
    errors.extend(
        f"{dep_id} has no '.. _{dep_id.lower()}:' label in the upgrade page."
        for dep_id in sorted(ids)
        if re.fullmatch(r"V2DEP\d\d", dep_id) and dep_id.lower() not in labels
    )
    return errors


def main() -> int:
    if not upgrade_page.is_file():
        print(f"The upgrade page was not found: {upgrade_page.relative_to(root)}")
        return 1
    errors = check_ids(find_ids(source_directory), find_labels(upgrade_page))
    errors.extend(
        check_page_url(find_page_url(deprecations_module), upgrade_page, docs_directory)
    )
    for error in errors:
        print(error)
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
