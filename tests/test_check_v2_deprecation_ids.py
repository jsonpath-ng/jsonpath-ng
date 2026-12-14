"""
Verify the script that checks the V2DEP deprecation IDs.
"""

import pathlib

import pytest

from assets import check_v2_deprecation_ids as checker


@pytest.mark.parametrize(
    "ids, labels, expected_errors",
    [
        pytest.param(set(), set(), [], id="none"),
        pytest.param({"V2DEP01"}, {"v2dep01"}, [], id="one"),
        pytest.param(
            {"V2DEP01", "V2DEP02", "V2DEP03"},
            {"v2dep01", "v2dep02", "v2dep03"},
            [],
            id="sequential",
        ),
        pytest.param(
            {"V2DEP01"},
            {"v2dep01", "unrelated"},
            [],
            id="extra-labels-are-allowed",
        ),
        pytest.param(
            {"V2DEP02"},
            {"v2dep02"},
            ["V2DEP01 is missing, but a higher ID exists."],
            id="missing-first",
        ),
        pytest.param(
            {"V2DEP01", "V2DEP04"},
            {"v2dep01", "v2dep04"},
            [
                "V2DEP02 is missing, but a higher ID exists.",
                "V2DEP03 is missing, but a higher ID exists.",
            ],
            id="missing-middle",
        ),
        pytest.param(
            {"V2DEP1"},
            {"v2dep1"},
            ["V2DEP1 must be 'V2DEP' followed by two digits."],
            id="one-digit",
        ),
        pytest.param(
            {"V2DEP001"},
            {"v2dep001"},
            ["V2DEP001 must be 'V2DEP' followed by two digits."],
            id="three-digits",
        ),
        pytest.param(
            {"V2DEP01", "V2DEP02"},
            {"v2dep01"},
            ["V2DEP02 has no '.. _v2dep02:' label in the upgrade page."],
            id="missing-label",
        ),
        pytest.param(
            {"V2DEP01"},
            {"upgrade-pipe"},
            ["V2DEP01 has no '.. _v2dep01:' label in the upgrade page."],
            id="misspelled-label",
        ),
    ],
)
def test_check_ids(ids, labels, expected_errors):
    assert checker.check_ids(ids, labels) == expected_errors


def test_find_ids_reads_every_python_file_below_the_directory(fs):
    fs.create_file("/source/a.py", contents='"V2DEP01"  # V2DEP02\n')
    fs.create_file("/source/package/b.py", contents='"V2DEP01", "V2DEP03"\n')
    fs.create_file("/source/ignored.txt", contents="V2DEP04\n")

    assert checker.find_ids(pathlib.Path("/source")) == {
        "V2DEP01",
        "V2DEP02",
        "V2DEP03",
    }


def test_find_page_url_reads_the_assignment(fs):
    contents = '_OTHER = "x"\n_UPGRADE_PAGE_URL = "https://example.com/a/"\n'
    fs.create_file("/source/_deprecations.py", contents=contents)

    module = pathlib.Path("/source/_deprecations.py")
    assert checker.find_page_url(module) == "https://example.com/a/"


def test_find_page_url_without_an_assignment(fs):
    fs.create_file("/_deprecations.py", contents="pass\n")

    url = checker.find_page_url(pathlib.Path("/_deprecations.py"))
    assert url is None


@pytest.mark.parametrize(
    "url, expected_errors",
    [
        pytest.param("https://example.com/en/latest/how-to/page/", [], id="matches"),
        pytest.param(
            "https://example.com/en/latest/how-to/page/#fragment-is-ignored",
            [],
            id="fragment",
        ),
        pytest.param(
            "https://example.com/en/latest/how-to/other/",
            [
                "The URL path is '/en/latest/how-to/other/',"
                " but the page is '/en/latest/how-to/page/'."
            ],
            id="renamed-page",
        ),
        pytest.param(
            "https://example.com/en/latest/page/",
            [
                "The URL path is '/en/latest/page/',"
                " but the page is '/en/latest/how-to/page/'."
            ],
            id="moved-page",
        ),
        pytest.param(
            "https://example.com/en/latest/how-to/page",
            [
                "The URL path is '/en/latest/how-to/page',"
                " but the page is '/en/latest/how-to/page/'."
            ],
            id="no-trailing-slash",
        ),
        pytest.param(
            None, ["The _UPGRADE_PAGE_URL assignment was not found."], id="no-url"
        ),
    ],
)
def test_check_page_url(url, expected_errors):
    docs = pathlib.PurePosixPath("/docs")
    page = docs / "how-to" / "page.rst"

    assert checker.check_page_url(url, page, docs) == expected_errors


def test_find_labels_reads_only_label_definitions(fs):
    contents = (
        "..  _v2dep01:\n\n"
        "Heading\n=======\n\n"
        ".. _v2dep02:\n\n"
        "..  _trailing-space:  \n\n"
        "See :ref:`v2dep03` and .. _not-a-label: in prose.\n"
        "..  note::\n"
    )
    fs.create_file("/docs/page.rst", contents=contents)

    page = pathlib.Path("/docs/page.rst")
    assert checker.find_labels(page) == {"v2dep01", "v2dep02", "trailing-space"}


def test_the_source_ids_and_url_match_the_upgrade_page():
    ids = checker.find_ids(checker.source_directory)
    labels = checker.find_labels(checker.upgrade_page)
    url = checker.find_page_url(checker.deprecations_module)

    assert checker.check_ids(ids, labels) == []
    assert (
        checker.check_page_url(url, checker.upgrade_page, checker.docs_directory) == []
    )
