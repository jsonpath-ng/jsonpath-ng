"""Verify the reproducers that the security documentation includes.

The reproducers are never run at their documented scale.
Each test shows the cause of the hazard at a size that finishes quickly.
"""

import math
import pathlib
import re
import runpy

import pytest
import yaml

import jsonpath_ng
import jsonpath_ng.ext
import jsonpath_ng.parser

reproducers = (
    pathlib.Path(__file__).parents[1] / "docs/explanation/security/reproducers"
)


def load_script(name):
    return runpy.run_path(str(reproducers / name))


class WorkLimitExceeded(Exception):
    pass


class CountingDict(dict):
    """A dictionary that fails after any traversal reads it too many times."""

    limit = 1000
    reads = 0

    @classmethod
    def count_read(cls):
        cls.reads += 1
        if cls.reads > cls.limit:
            raise WorkLimitExceeded

    def items(self):
        self.count_read()
        return super().items()

    def values(self):
        self.count_read()
        return super().values()

    def get(self, *args, **kwargs):
        self.count_read()
        return super().get(*args, **kwargs)

    def __contains__(self, key):
        self.count_read()
        return super().__contains__(key)

    def __getitem__(self, key):
        self.count_read()
        return super().__getitem__(key)


class CountingLoader(yaml.SafeLoader):
    """Load every YAML mapping as a `CountingDict`."""


def construct_counting_dict(loader, node):
    data = CountingDict()
    yield data
    data.update(loader.construct_mapping(node))


CountingLoader.add_constructor("tag:yaml.org,2002:map", construct_counting_dict)


@pytest.fixture(autouse=True)
def reset_counting_dict():
    CountingDict.reads = 0


@pytest.mark.parametrize(
    ("query_name", "re_function"),
    (
        pytest.param("FILTER_QUERY", "search", id="filter"),
        pytest.param("SUB_QUERY", "compile", id="sub"),
    ),
)
def test_regular_expression_reaches_re_unmodified(query_name, re_function, monkeypatch):
    redos = load_script("redos.py")
    patterns = []
    original = getattr(re, re_function)

    def spy(pattern, *args, **kwargs):
        patterns.append(pattern)
        return original(pattern, *args, **kwargs)

    monkeypatch.setattr(re, re_function, spy)

    redos["seconds"](redos[query_name], 3)

    assert "^(a+)+$" in patterns


@pytest.mark.parametrize(
    "query_name",
    (
        pytest.param("FILTER_QUERY", id="filter"),
        pytest.param("SUB_QUERY", id="sub"),
    ),
)
def test_regular_expression_time_grows_exponentially_with_text_length(query_name):
    """Text that is 6 characters longer takes 64 times longer; require only 8."""

    redos = load_script("redos.py")
    seconds = redos["seconds"]
    query = redos[query_name]

    short = min(seconds(query, 16) for _ in range(3))
    long = seconds(query, 22)

    assert long > 8 * short


@pytest.mark.parametrize(
    ("text_length", "factors"),
    (
        pytest.param(100, (10,), id="one-factor"),
        pytest.param(7, (3, 5, 11), id="three-different-factors"),
    ),
)
def test_arithmetic_multiplies_the_length_of_a_string(text_length, factors):
    amplification = load_script("amplification.py")

    _, length = amplification["result_length"](text_length, *factors)

    assert length == text_length * math.prod(factors)


def test_arithmetic_multiplies_the_length_of_a_list():
    [match] = jsonpath_ng.ext.parse("$.a * 100 * 100").find({"a": [0] * 10})

    assert len(match.value) == 100_000


@pytest.mark.parametrize("segments", (1, 2, 3))
def test_chained_descendant_segments_find_d_choose_k_matches(segments):
    descendants = load_script("descendants.py")

    _, count = descendants["match_count"](20, segments)

    assert count == math.comb(20, segments)


@pytest.mark.parametrize(
    "parse",
    (
        pytest.param(jsonpath_ng.parser.parse, id="parser"),
        pytest.param(jsonpath_ng.ext.parse, id="ext"),
    ),
)
@pytest.mark.parametrize(
    "operation",
    (
        pytest.param(lambda expression, data: expression.find(data), id="find"),
        pytest.param(lambda expression, data: expression.update(data, 1), id="update"),
        pytest.param(
            lambda expression, data: expression.filter(lambda value: False, data),
            id="filter",
        ),
    ),
)
def test_descendants_never_finish_on_recursive_data(parse, operation):
    text = (reproducers / "recursive.yaml").read_text()
    data = yaml.load(text, Loader=CountingLoader)
    assert data["root"]["self"] is data["root"]

    with pytest.raises(WorkLimitExceeded):
        operation(parse("$..name"), data)


def test_counting_dict_allows_a_traversal_of_data_that_is_not_recursive():
    """Confirm that the recursive-data test does not fail for any data."""

    data = CountingDict(root=CountingDict(name="loop"))

    matches = jsonpath_ng.parser.parse("$..name").find(data)

    assert [match.value for match in matches] == ["loop"]


def test_aliases_describe_far_more_values_than_the_file_contains():
    path = reproducers / "aliases.yaml"
    data = yaml.safe_load(path.read_text())

    matches = jsonpath_ng.parser.parse("$.level10..*").find(data)

    values = [match.value for match in matches]

    assert path.stat().st_size < 1000
    assert values.count("x") == 3**10
    assert len(values) == 147_621
