"""
test_jsonpath_ng_ext
----------------------------------

Tests for `jsonpath_ng_ext` module.
"""

import copy
from types import MappingProxyType

import pytest

from jsonpath_ng.exceptions import JsonPathParserError
from jsonpath_ng.ext import parser
from jsonpath_ng.ext.filter import Expression
from jsonpath_ng.ext.filter import Filter
from jsonpath_ng.ext.iterable import SortedThis

from .helpers import assert_value_equality

test_cases = (
    pytest.param(
        "objects.`sorted`",
        {"objects": ["alpha", "gamma", "beta"]},
        [["alpha", "beta", "gamma"]],
        id="sorted_list",
    ),
    pytest.param(
        "objects.`sorted`[1]",
        {"objects": ["alpha", "gamma", "beta"]},
        "beta",
        id="sorted_list_indexed",
    ),
    pytest.param(
        "objects.`sorted`",
        {"objects": {"cow": "moo", "horse": "neigh", "cat": "meow"}},
        [["cat", "cow", "horse"]],
        id="sorted_dict",
    ),
    pytest.param(
        "objects.`sorted`[0]",
        {"objects": {"cow": "moo", "horse": "neigh", "cat": "meow"}},
        "cat",
        id="sorted_dict_indexed",
    ),
    pytest.param(
        "objects.`len`", {"objects": ["alpha", "gamma", "beta"]}, 3, id="len_list"
    ),
    pytest.param(
        "objects.`len`", {"objects": {"cow": "moo", "cat": "neigh"}}, 2, id="len_dict"
    ),
    pytest.param("objects[0].`len`", {"objects": ["alpha", "gamma"]}, 5, id="len_str"),
    pytest.param(
        'objects[?@="alpha"]',
        {"objects": ["alpha", "gamma", "beta"]},
        ["alpha"],
        id="filter_list",
    ),
    pytest.param(
        'objects[?@ =~ "a.+"]',
        {"objects": ["alpha", "gamma", "beta"]},
        ["alpha", "gamma"],
        id="filter_list_2",
    ),
    pytest.param(
        'objects[?@ =~ "a.+"]', {"objects": [1, 2, 3]}, [], id="filter_list_3"
    ),
    pytest.param(
        "objects.`keys`", {"objects": ["alpha", "gamma", "beta"]}, [], id="keys_list"
    ),
    pytest.param(
        "objects.`keys`",
        {"objects": {"cow": "moo", "cat": "neigh"}},
        ["cow", "cat"],
        id="keys_dict",
    ),
    pytest.param(
        "objects.cow.`path`",
        {"objects": {"cow": "moo", "cat": "neigh"}},
        "cow",
        id="path_dict",
    ),
    pytest.param(
        "objects[?cow]",
        {"objects": [{"cow": "moo"}, {"cat": "neigh"}]},
        [{"cow": "moo"}],
        id="filter_exists_syntax1",
    ),
    pytest.param(
        "objects[?@.cow]",
        {"objects": [{"cow": "moo"}, {"cat": "neigh"}]},
        [{"cow": "moo"}],
        id="filter_exists_syntax2",
    ),
    pytest.param(
        "objects[?(@.cow)]",
        {"objects": [{"cow": "moo"}, {"cat": "neigh"}]},
        [{"cow": "moo"}],
        id="filter_exists_syntax3",
    ),
    pytest.param(
        'objects[?(@."cow!?cat")]',
        {"objects": [{"cow!?cat": "moo"}, {"cat": "neigh"}]},
        [{"cow!?cat": "moo"}],
        id="filter_exists_syntax4",
    ),
    pytest.param(
        'objects[?cow="moo"]',
        {"objects": [{"cow": "moo"}, {"cow": "neigh"}, {"cat": "neigh"}]},
        [{"cow": "moo"}],
        id="filter_eq1",
    ),
    pytest.param(
        'objects[?(@.["cow"]="moo")]',
        {"objects": [{"cow": "moo"}, {"cow": "neigh"}, {"cat": "neigh"}]},
        [{"cow": "moo"}],
        id="filter_eq2",
    ),
    pytest.param(
        'objects[?cow=="moo"]',
        {"objects": [{"cow": "moo"}, {"cow": "neigh"}, {"cat": "neigh"}]},
        [{"cow": "moo"}],
        id="filter_eq3",
    ),
    pytest.param(
        'objects[?cow!="moo"]',
        {"objects": [{"cow": "moo"}, {"cow": "neigh"}]},
        [{"cow": "neigh"}],
        id="filter_ne",
    ),
    pytest.param(
        "objects[?cow>5]",
        {"objects": [{"cow": 8}, {"cow": 7}, {"cow": 5}, {"cow": "neigh"}]},
        [{"cow": 8}, {"cow": 7}],
        id="filter_gt",
    ),
    pytest.param(
        "objects[?cow>5&&cat=2]",
        {
            "objects": [
                {"cow": 8, "cat": 2},
                {"cow": 7, "cat": 2},
                {"cow": 2, "cat": 2},
                {"cow": 5, "cat": 3},
                {"cow": 8, "cat": 3},
            ]
        },
        [{"cow": 8, "cat": 2}, {"cow": 7, "cat": 2}],
        id="filter_and",
    ),
    pytest.param(
        "objects[?confidence>=0.5].prediction",
        {
            "objects": [
                {"confidence": 0.42, "prediction": "Good"},
                {"confidence": 0.58, "prediction": "Bad"},
            ]
        },
        ["Bad"],
        id="filter_float_gt",
    ),
    pytest.param(
        "objects[/cow]",
        {
            "objects": [
                {"cat": 1, "cow": 2},
                {"cat": 2, "cow": 1},
                {"cat": 3, "cow": 3},
            ]
        },
        [[{"cat": 2, "cow": 1}, {"cat": 1, "cow": 2}, {"cat": 3, "cow": 3}]],
        id="sort1",
    ),
    pytest.param(
        "objects[/cow][0].cat",
        {
            "objects": [
                {"cat": 1, "cow": 2},
                {"cat": 2, "cow": 1},
                {"cat": 3, "cow": 3},
            ]
        },
        2,
        id="sort1_indexed",
    ),
    pytest.param(
        "objects[\\cat]",
        {"objects": [{"cat": 2}, {"cat": 1}, {"cat": 3}]},
        [[{"cat": 3}, {"cat": 2}, {"cat": 1}]],
        id="sort2",
    ),
    pytest.param(
        "objects[\\cat][-1].cat",
        {"objects": [{"cat": 2}, {"cat": 1}, {"cat": 3}]},
        1,
        id="sort2_indexed",
    ),
    pytest.param(
        "objects[/cow,\\cat]",
        {
            "objects": [
                {"cat": 1, "cow": 2},
                {"cat": 2, "cow": 1},
                {"cat": 3, "cow": 1},
                {"cat": 3, "cow": 3},
            ]
        },
        [
            [
                {"cat": 3, "cow": 1},
                {"cat": 2, "cow": 1},
                {"cat": 1, "cow": 2},
                {"cat": 3, "cow": 3},
            ]
        ],
        id="sort3",
    ),
    pytest.param(
        "objects[/cow /cat]",
        {
            "objects": [
                {"cow": 2, "cat": 1},
                {"cow": 1, "cat": 2},
                {"cow": 1, "cat": 1},
            ]
        },
        [[{"cow": 1, "cat": 1}, {"cow": 1, "cat": 2}, {"cow": 2, "cat": 1}]],
        id="sort_without_comma",
    ),
    pytest.param(
        "objects[/cow,\\cat][0].cat",
        {
            "objects": [
                {"cat": 1, "cow": 2},
                {"cat": 2, "cow": 1},
                {"cat": 3, "cow": 1},
                {"cat": 3, "cow": 3},
            ]
        },
        3,
        id="sort3_indexed",
    ),
    pytest.param(
        "objects[/cat.cow]",
        {
            "objects": [
                {"cat": {"dog": 1, "cow": 2}},
                {"cat": {"dog": 2, "cow": 1}},
                {"cat": {"dog": 3, "cow": 3}},
            ]
        },
        [
            [
                {"cat": {"dog": 2, "cow": 1}},
                {"cat": {"dog": 1, "cow": 2}},
                {"cat": {"dog": 3, "cow": 3}},
            ]
        ],
        id="sort4",
    ),
    pytest.param(
        "objects[/cat.cow][0].cat.dog",
        {
            "objects": [
                {"cat": {"dog": 1, "cow": 2}},
                {"cat": {"dog": 2, "cow": 1}},
                {"cat": {"dog": 3, "cow": 3}},
            ]
        },
        2,
        id="sort4_indexed",
    ),
    pytest.param(
        "objects[/cat.(cow,bow)]",
        {
            "objects": [
                {"cat": {"dog": 1, "bow": 3}},
                {"cat": {"dog": 2, "cow": 1}},
                {"cat": {"dog": 2, "bow": 2}},
                {"cat": {"dog": 3, "cow": 2}},
            ]
        },
        [
            [
                {"cat": {"dog": 2, "cow": 1}},
                {"cat": {"dog": 2, "bow": 2}},
                {"cat": {"dog": 3, "cow": 2}},
                {"cat": {"dog": 1, "bow": 3}},
            ]
        ],
        id="sort5_twofields",
    ),
    pytest.param(
        "objects[/cat.(cow,bow)][0].cat.dog",
        {
            "objects": [
                {"cat": {"dog": 1, "bow": 3}},
                {"cat": {"dog": 2, "cow": 1}},
                {"cat": {"dog": 2, "bow": 2}},
                {"cat": {"dog": 3, "cow": 2}},
            ]
        },
        2,
        id="sort5_indexed",
    ),
    pytest.param("3 * 3", {}, [9], id="arithmetic_number_only"),
    pytest.param("$.A / 80", {"A": 200}, [2.5], id="arithmetic_div_field"),
    pytest.param("5 / 2", {}, [2.5], id="arithmetic_div_numbers"),
    pytest.param("$.foo * 10", {"foo": 4}, [40], id="arithmetic_mul1"),
    pytest.param("10 * $.foo", {"foo": 4}, [40], id="arithmetic_mul2"),
    pytest.param("$.foo * 10", {"foo": 4}, [40], id="arithmetic_mul3"),
    pytest.param("$.foo * 3", {"foo": "f"}, ["fff"], id="arithmetic_mul4"),
    pytest.param("foo * 3", {"foo": "f"}, ["foofoofoo"], id="arithmetic_mul5"),
    pytest.param("($.foo * 10 * $.foo) + 2", {"foo": 4}, [162], id="arithmetic_mul6"),
    pytest.param("$.foo * 10 * $.foo + 2", {"foo": 4}, [240], id="arithmetic_mul7"),
    pytest.param(
        "foo + bar", {"foo": "name", "bar": "node"}, ["foobar"], id="arithmetic_str0"
    ),
    pytest.param(
        'foo + "_" + bar',
        {"foo": "name", "bar": "node"},
        ["foo_bar"],
        id="arithmetic_str1",
    ),
    pytest.param(
        '$.foo + "_" + $.bar',
        {"foo": "name", "bar": "node"},
        ["name_node"],
        id="arithmetic_str2",
    ),
    pytest.param(
        "$.foo + $.bar",
        {"foo": "name", "bar": "node"},
        ["namenode"],
        id="arithmetic_str3",
    ),
    pytest.param(
        "foo.cow + bar.cow",
        {"foo": {"cow": "name"}, "bar": {"cow": "node"}},
        ["namenode"],
        id="arithmetic_str4",
    ),
    pytest.param(
        "$.objects[*].cow * 2",
        {"objects": [{"cow": 1}, {"cow": 2}, {"cow": 3}]},
        [2, 4, 6],
        id="arithmetic_list1",
    ),
    pytest.param(
        "$.objects[*].cow * $.objects[*].cow",
        {"objects": [{"cow": 1}, {"cow": 2}, {"cow": 3}]},
        [1, 4, 9],
        id="arithmetic_list2",
    ),
    pytest.param(
        "$.objects[*].cow * $.objects2[*].cow",
        {"objects": [{"cow": 1}, {"cow": 2}, {"cow": 3}], "objects2": [{"cow": 5}]},
        [],
        id="arithmetic_list_err1",
    ),
    pytest.param('$.objects * "foo"', {"objects": []}, [], id="arithmetic_err1"),
    pytest.param('"bar" * "foo"', {}, [], id="arithmetic_err2"),
    pytest.param(
        "payload.metrics[?(@.name='cpu.frequency')].value * 100",
        {
            "payload": {
                "metrics": [
                    {
                        "timestamp": "2013-07-29T06:51:34.472416",
                        "name": "cpu.frequency",
                        "value": 1600,
                        "source": "libvirt.LibvirtDriver",
                    },
                    {
                        "timestamp": "2013-07-29T06:51:34.472416",
                        "name": "cpu.user.time",
                        "value": 17421440000000,
                        "source": "libvirt.LibvirtDriver",
                    },
                ]
            }
        },
        [160000],
        id="real_life_example1",
    ),
    pytest.param(
        "payload.`sub(/(foo\\\\d+)\\\\+(\\\\d+bar)/, \\\\2-\\\\1)`",
        {"payload": "foo5+3bar"},
        ["3bar-foo5"],
        id="sub1",
    ),
    pytest.param(
        "payload.`sub(/foo\\\\+bar/, repl)`",
        {"payload": "foo+bar"},
        ["repl"],
        id="sub2",
    ),
    pytest.param("payload.`str()`", {"payload": 1}, ["1"], id="str1"),
    pytest.param(
        "payload.`split(-, 2, -1)`",
        {"payload": "foo-bar-cat-bow"},
        ["cat"],
        id="split1",
    ),
    pytest.param(
        "payload.`split(-, 2, 2)`",
        {"payload": "foo-bar-cat-bow"},
        ["cat-bow"],
        id="split2",
    ),
    pytest.param(
        "payload.`split(',', 2, -1)`",
        {"payload": "foo,bar,baz"},
        ["baz"],
        id="split3",
    ),
    pytest.param(
        'payload.`split(", ", 2, -1)`',
        {"payload": "foo, bar, baz"},
        ["baz"],
        id="split4",
    ),
    pytest.param(
        'payload.`split(", ", *, -1)`',
        {"payload": "foo, bar, baz"},
        [["foo", "bar", "baz"]],
        id="split5",
    ),
    pytest.param(
        'payload.`split(", ", -1, -1)`',
        {"payload": "foo, bar, baz"},
        ["baz"],
        id="split6",
    ),
    pytest.param(
        "payload.`split(|, -1, 1)`",
        {"payload": "foo|bar|baz"},
        ["bar|baz"],
        id="split7",
    ),
    pytest.param(
        "foo[?(@.baz==1)]",
        {"foo": [{"baz": 1}, {"baz": 2}]},
        [{"baz": 1}],
        id="bug-#2-correct",
    ),
    pytest.param(
        "foo[*][?(@.baz==1)]", {"foo": [{"baz": 1}, {"baz": 2}]}, [], id="bug-#2-wrong"
    ),
    pytest.param(
        "foo[?flag = true].color",
        {
            "foo": [
                {"color": "blue", "flag": True},
                {"color": "green", "flag": False},
            ]
        },
        ["blue"],
        id="boolean-filter-true",
    ),
    pytest.param(
        "foo[?flag = false].color",
        {
            "foo": [
                {"color": "blue", "flag": True},
                {"color": "green", "flag": False},
            ]
        },
        ["green"],
        id="boolean-filter-false",
    ),
    pytest.param(
        "foo[?flag = true].color",
        {
            "foo": [
                {"color": "blue", "flag": True},
                {"color": "green", "flag": 2},
                {"color": "red", "flag": "hi"},
            ]
        },
        ["blue"],
        id="boolean-filter-other-datatypes-involved",
    ),
    pytest.param(
        'foo[?flag = "true"].color',
        {
            "foo": [
                {"color": "blue", "flag": True},
                {"color": "green", "flag": "true"},
            ]
        },
        ["green"],
        id="boolean-filter-string-true-string-literal",
    ),
    pytest.param(
        '$[?!@..["type"]]',
        [
            {"name": "foo", "data": [{"value": "bar"}]},
            {"name": "foo", "data": [{"value": "bar", "type": "foo"}]},
        ],
        [{"name": "foo", "data": [{"value": "bar"}]}],
        id="negated_relative_query_existence",
    ),
    pytest.param(
        "$[?!data[*].type]",
        [
            {"name": "foo", "data": [{"value": "bar"}]},
            {"name": "foo", "data": [{"value": "bar", "type": "foo"}]},
        ],
        [{"name": "foo", "data": [{"value": "bar"}]}],
        id="negated_relative_query_existence_implicit_this",
    ),
    pytest.param(
        "false_positives",
        {"problems_detected": 4, "false_positives": 2},
        [2],
        id="field-starting-with-false",
    ),
    pytest.param(
        "trueName",
        {"trueName": "value"},
        ["value"],
        id="field-starting-with-true",
    ),
    pytest.param(
        "foo[?flag = true].color",
        {
            "foo": [
                {"color": "blue", "flag": True},
                {"color": "green", "flag": 2},
                {"color": "red", "flag": "hi"},
                {"color": "gray", "flag": None},
            ]
        },
        ["blue"],
        id="boolean-filter-with-null",
    ),
    pytest.param(
        "foo[?(@.v = 0)].k",
        {"foo": [{"k": "A", "v": 0.0}, {"k": "B", "v": 0.6}, {"k": "C", "v": 0}]},
        ["A", "C"],
        id="int-no-float-truncation",
    ),
    pytest.param(
        "foo[?(@.v == 0)].k",
        {"foo": [{"k": "A", "v": 0.0}, {"k": "B", "v": 0.6}, {"k": "C", "v": 0}]},
        ["A", "C"],
        id="int-no-float-truncation-double-equals",
    ),
    pytest.param(
        "foo[?(@.v = 0)].k",
        {"foo": [{"k": "A", "v": None}, {"k": "B", "v": 0}]},
        ["B"],
        id="none-lhs-does-not-crash",
    ),
    pytest.param(
        "foo[?(@.v = -1)].k",
        {"foo": [{"k": "A", "v": -0.9}, {"k": "B", "v": -1}]},
        ["B"],
        id="negative-int-rhs-no-float-truncation",
    ),
    pytest.param(
        "foo[?(@.v == null)].k",
        {
            "foo": [
                {"k": "A", "v": None},
                {"k": "B"},
                {"k": "C", "v": "null"},
                {"k": "D", "v": 0},
            ]
        },
        ["A"],
        id="null-literal-matches-json-null-only",
    ),
    pytest.param(
        "foo[?@.v == null].k",
        {"foo": [{"k": "A", "v": None}, {"k": "C", "v": "null"}]},
        ["A"],
        id="null-literal-without-parentheses",
    ),
    pytest.param(
        "foo[?(@.v != null)].k",
        {
            "foo": [
                {"k": "A", "v": None},
                {"k": "B"},
                {"k": "C", "v": "null"},
                {"k": "D", "v": 0},
            ]
        },
        ["B", "C", "D"],
        id="null-literal-not-equal-includes-missing",
    ),
    pytest.param(
        "$.b[?@ == null]",
        {"b": [None]},
        [None],
        id="rfc-9535-table-17-null-comparison",
    ),
    pytest.param(
        "$.c[?@.d == null]",
        {"c": [{}]},
        [],
        id="rfc-9535-table-17-missing-is-not-null",
    ),
    pytest.param(
        "$.b[?@ != null]",
        {"b": [None, 1, "null"]},
        [1, "null"],
        id="null-literal-not-equal-over-scalars",
    ),
    pytest.param(
        "$[?@ == null]",
        {"x": None, "y": 1},
        [None],
        id="null-literal-filters-object-members",
    ),
    pytest.param(
        "foo[?(@.v == 'null')].k",
        {"foo": [{"k": "A", "v": None}, {"k": "C", "v": "null"}]},
        ["C"],
        id="single-quoted-null-is-a-string",
    ),
    pytest.param(
        'foo[?(@.v == "null")].k',
        {"foo": [{"k": "A", "v": None}, {"k": "C", "v": "null"}]},
        ["C"],
        id="double-quoted-null-is-a-string",
    ),
    pytest.param(
        "foo[?@.v].k",
        {"foo": [{"k": "A", "v": None}, {"k": "B"}]},
        ["A"],
        id="existence-test-sees-explicit-null",
    ),
    pytest.param(
        "$.null",
        {"null": 1},
        [1],
        id="null-as-a-field-name",
    ),
    pytest.param(
        "$.a.null",
        {"a": {"null": 2}},
        [2],
        id="null-as-a-nested-field-name",
    ),
    pytest.param(
        "foo[?@.null == null].k",
        {"foo": [{"k": "A", "null": None}, {"k": "B", "null": 1}]},
        ["A"],
        id="null-as-a-field-name-in-a-filter",
    ),
    pytest.param(
        "$.true",
        {"true": 1},
        [1],
        id="true-as-a-field-name",
    ),
    pytest.param(
        "$.false",
        {"false": 1},
        [1],
        id="false-as-a-field-name",
    ),
    pytest.param(
        "$.a.true",
        {"a": {"true": 2}},
        [2],
        id="true-as-a-nested-field-name",
    ),
    pytest.param(
        "$.a.false",
        {"a": {"false": 2}},
        [2],
        id="false-as-a-nested-field-name",
    ),
    pytest.param(
        "$.true.false",
        {"true": {"false": 3}},
        [3],
        id="true-and-false-as-consecutive-field-names",
    ),
    pytest.param(
        "foo[?@.true == true].k",
        {"foo": [{"k": "A", "true": True}, {"k": "B", "true": False}, {"k": "C"}]},
        ["A"],
        id="true-as-a-field-name-in-a-filter",
    ),
    pytest.param(
        "foo[?@.false == false].k",
        {"foo": [{"k": "A", "false": False}, {"k": "B", "false": True}, {"k": "C"}]},
        ["A"],
        id="false-as-a-field-name-in-a-filter",
    ),
    pytest.param(
        "foo[?@.true].k",
        {"foo": [{"k": "A", "true": 0}, {"k": "B"}]},
        ["A"],
        id="true-as-a-field-name-existence-test",
    ),
    pytest.param(
        "foo[?@.v == true].k",
        {"foo": [{"k": "A", "v": True}, {"k": "B", "v": "true"}, {"k": "C"}]},
        ["A"],
        id="true-literal-is-still-a-boolean-in-a-filter",
    ),
    pytest.param(
        "$.truthy",
        {"truthy": 1, "true": 2},
        [1],
        id="field-name-starting-with-true-is-unaffected",
    ),
    pytest.param(
        "foo[?@.v == true].k",
        {
            "foo": [
                {"k": "A", "v": True},
                {"k": "B", "v": 1},
                {"k": "C", "v": 1.0},
                {"k": "D", "v": "true"},
                {"k": "E"},
            ]
        },
        ["A"],
        id="true-literal-does-not-match-the-number-one",
    ),
    pytest.param(
        "foo[?@.v == false].k",
        {
            "foo": [
                {"k": "A", "v": False},
                {"k": "B", "v": 0},
                {"k": "C", "v": 0.0},
                {"k": "D", "v": None},
                {"k": "E", "v": ""},
            ]
        },
        ["A"],
        id="false-literal-does-not-match-the-number-zero",
    ),
    pytest.param(
        "foo[?@.v == 1].k",
        {"foo": [{"k": "A", "v": True}, {"k": "B", "v": 1}, {"k": "C", "v": 1.0}]},
        ["B", "C"],
        id="number-literal-one-does-not-match-true",
    ),
    pytest.param(
        "foo[?@.v == 0].k",
        {"foo": [{"k": "A", "v": False}, {"k": "B", "v": 0}, {"k": "C", "v": 0.0}]},
        ["B", "C"],
        id="number-literal-zero-does-not-match-false",
    ),
    pytest.param(
        "foo[?@.v != true].k",
        {
            "foo": [
                {"k": "A", "v": True},
                {"k": "B", "v": 1},
                {"k": "C", "v": False},
                {"k": "D", "v": "x"},
            ]
        },
        ["B", "C", "D"],
        id="true-literal-not-equal-includes-the-number-one",
    ),
    pytest.param(
        "foo[?@.v != 1].k",
        {"foo": [{"k": "A", "v": True}, {"k": "B", "v": 1}, {"k": "C", "v": 2}]},
        ["A", "C"],
        id="number-literal-not-equal-includes-true",
    ),
    pytest.param(
        "foo[?@.v < 2].k",
        {"foo": [{"k": "A", "v": True}, {"k": "B", "v": 1}]},
        ["B"],
        id="booleans-are-not-less-than-numbers",
    ),
    pytest.param(
        "foo[?@.v >= 1].k",
        {"foo": [{"k": "A", "v": True}, {"k": "B", "v": 1}]},
        ["B"],
        id="booleans-are-not-greater-than-or-equal-to-numbers",
    ),
    pytest.param(
        "foo[?@.v >= true].k",
        {"foo": [{"k": "A", "v": True}, {"k": "B", "v": 1}, {"k": "C", "v": False}]},
        ["A"],
        id="true-literal-greater-than-or-equal-is-equality",
    ),
    pytest.param(
        "foo[?@.v <= false].k",
        {"foo": [{"k": "A", "v": False}, {"k": "B", "v": 0}, {"k": "C", "v": True}]},
        ["A"],
        id="false-literal-less-than-or-equal-is-equality",
    ),
    pytest.param(
        "foo[?@.v > false].k",
        {"foo": [{"k": "A", "v": True}, {"k": "B", "v": False}]},
        [],
        id="booleans-are-unordered-greater-than",
    ),
    pytest.param(
        "foo[?@.v < true].k",
        {"foo": [{"k": "A", "v": True}, {"k": "B", "v": False}]},
        [],
        id="booleans-are-unordered-less-than",
    ),
    pytest.param(
        "$.b[?@ == true]",
        {"b": [True, 1, "true"]},
        [True],
        id="true-literal-over-scalars-excludes-one",
    ),
    pytest.param(
        "foo[?@.v <= null].k",
        {"foo": [{"k": "A", "v": None}, {"k": "B", "v": 1}]},
        ["A"],
        id="null-literal-less-than-or-equal",
    ),
    pytest.param(
        "foo[?@.v >= null].k",
        {"foo": [{"k": "A", "v": None}, {"k": "B", "v": 1}]},
        ["A"],
        id="null-literal-greater-than-or-equal",
    ),
    pytest.param(
        "foo[?@.v < null].k",
        {"foo": [{"k": "A", "v": None}, {"k": "B", "v": 1}]},
        [],
        id="null-literal-less-than",
    ),
    pytest.param(
        "foo[?@.v > null].k",
        {"foo": [{"k": "A", "v": None}, {"k": "B", "v": 1}]},
        [],
        id="null-literal-greater-than",
    ),
    pytest.param(
        "foo[?@.v =~ null].k",
        {"foo": [{"k": "A", "v": None}, {"k": "B", "v": "is null"}]},
        ["B"],
        id="regex-operator-keeps-null-as-pattern-text",
    ),
)


@pytest.mark.parametrize("path, data, expected_values", test_cases)
def test_values(path, data, expected_values):
    results = parser.parse(path).find(data)
    assert_value_equality(results, expected_values)


def test_backslash_is_not_division():
    with pytest.raises(JsonPathParserError):
        parser.parse(r"A \ 80")


def test_filter_find_does_not_mutate_mapping():
    source = {
        "objects": {
            "first": {"score": 90},
            "second": {"score": 50},
        }
    }
    original = copy.deepcopy(source)

    matches = parser.parse("$.objects[?(@.score >= 85)]").find(source)

    assert [match.value for match in matches] == [{"score": 90}]
    assert [str(match.full_path) for match in matches] == ["objects.first"]
    assert source == original

    matches[0].value = {"score": 95}
    assert source["objects"] == {
        "first": {"score": 95},
        "second": {"score": 50},
    }


def test_filter_find_accepts_read_only_mapping():
    source = MappingProxyType(
        {
            "objects": {
                "first": {"score": 90},
                "second": {"score": 50},
            }
        }
    )

    matches = parser.parse("$.objects[?(@.score >= 85)]").find(source)

    assert [match.value for match in matches] == [{"score": 90}]


def test_filter_removes_matching_mapping_entries():
    source = {
        "first": {"score": 90},
        "second": {"score": 50},
    }

    parser.parse("$[?(@.score >= 85)]").filter(lambda _: True, source)

    assert source == {"second": {"score": 50}}


def test_filter_stops_evaluating_after_first_failed_expression():
    calls = []

    class MatchesSecondValue:
        def find(self, value):
            calls.append(("first", value))
            return [value] if value == 2 else []

    class RecordsLaterExpression:
        def find(self, value):
            calls.append(("second", value))
            return [value]

    matches = Filter([MatchesSecondValue(), RecordsLaterExpression()]).find([1, 2, 3])

    assert [match.value for match in matches] == [2]
    assert calls == [("first", 1), ("first", 2), ("second", 2), ("first", 3)]


@pytest.mark.parametrize(
    "datum, expect_match",
    [
        pytest.param({"bar": 1}, True, id="field-absent-item-passes"),
        pytest.param({"foo": 1}, False, id="field-present-item-excluded"),
    ],
)
def test_negation_expression_find_returns_list(datum, expect_match):
    """
    Verify that negation returns a list.

    This is a regression test.
    """

    result = Expression(parser.parse("foo"), "!", None).find(datum)
    assert isinstance(result, list)
    assert bool(result) == expect_match


def test_invalid_hyphenation_in_key():
    # This test is almost copied-and-pasted directly from `test_jsonpath.py`.
    # However, the parsers generate different exceptions for this syntax error.
    # This discrepancy needs to be resolved.
    with pytest.raises(JsonPathParserError):
        parser.parse("foo.-baz")


@pytest.mark.parametrize(
    "path, data",
    (
        pytest.param("$.`sorted`", 5, id="plain-int-at-root"),
        pytest.param("$.`sorted`", "text", id="plain-str-at-root"),
        pytest.param("$.`sorted`", None, id="plain-null-at-root"),
        pytest.param("$.`sorted`", True, id="plain-bool-at-root"),
        pytest.param("$[/a]", 5, id="expressions-int-at-root"),
        pytest.param("$[/a]", {"a": 1}, id="expressions-dict-at-root"),
        pytest.param("$.x.`sorted`", {"x": 5}, id="plain-int-under-child"),
        pytest.param("$.x.`sorted`", {"x": "text"}, id="plain-str-under-child"),
        pytest.param("$.x[/a]", {"x": 5}, id="expressions-int-under-child"),
        pytest.param("$.x[/a]", {"x": {"a": 1}}, id="expressions-dict-under-child"),
        pytest.param("$.x.`sorted`.y", {"x": 5}, id="plain-int-then-child"),
        pytest.param("$.x[/a].a", {"x": {"a": 1}}, id="expressions-dict-then-child"),
    ),
)
def test_sorted_selects_nothing_from_incompatible_values(path, data):
    """`sorted` can't sort scalars (or apply sort expressions to objects).

    Like every RFC 9535 selector that is applied to an incompatible value,
    it must select nothing, instead of raising an exception.
    """

    assert parser.parse(path).find(data) == []


@pytest.mark.parametrize(
    "path, data, expected_values",
    (
        pytest.param("$.`sorted`", [2, 1], [[1, 2]], id="plain-list-at-root"),
        pytest.param(
            "$.`sorted`", {"b": 1, "a": 2}, [["a", "b"]], id="plain-dict-at-root"
        ),
        pytest.param(
            "$[/a]",
            [{"a": 2}, {"a": 1}],
            [[{"a": 1}, {"a": 2}]],
            id="expressions-list-at-root",
        ),
        pytest.param(
            "$.x.`sorted`", {"x": [2, 1]}, [[1, 2]], id="plain-list-under-child"
        ),
    ),
)
def test_sorted_find_returns_list(path, data, expected_values):
    """`sorted` must return a list of datums, even at the root."""

    results = parser.parse(path).find(data)
    assert isinstance(results, list)
    assert_value_equality(results, expected_values)


def test_sorted_find_accepts_unwrapped_data():
    """Like `Len`, `Keys`, and `Path`, `SortedThis.find()` wraps raw data."""

    results = SortedThis().find([2, 1])
    assert isinstance(results, list)
    assert_value_equality(results, [[1, 2]])
    assert SortedThis().find(5) == []


# The cases below exercise deprecated syntax.
# Delete everything below this comment when v2.0.0 is released.

deprecated_syntax_test_cases = (
    pytest.param(
        "payload.(id|(resource.id))",
        {"payload": {"id": "foobar"}},
        ["foobar"],
        id="union_real_life_example2",
    ),
    pytest.param(
        "payload.id|(resource.id)",
        {"payload": {"resource": {"id": "foobar"}}},
        ["foobar"],
        id="union_real_life_example3",
    ),
    pytest.param(
        "payload.id|(resource.id)",
        {"payload": {"id": "yes", "resource": {"id": "foobar"}}},
        ["yes", "foobar"],
        id="union_real_life_example4",
    ),
    pytest.param(
        "objects[?cow>5&cat=2]",
        {
            "objects": [
                {"cow": 8, "cat": 2},
                {"cow": 7, "cat": 2},
                {"cow": 2, "cat": 2},
                {"cow": 5, "cat": 3},
                {"cow": 8, "cat": 3},
            ]
        },
        [{"cow": 8, "cat": 2}, {"cow": 7, "cat": 2}],
        id="filter_and_ampersand",
    ),
)


@pytest.mark.parametrize("path, data, expected_values", deprecated_syntax_test_cases)
def test_values_with_deprecated_syntax(path, data, expected_values):
    with pytest.warns(DeprecationWarning, match="version 2.0.0"):
        query = parser.parse(path)

    assert_value_equality(query.find(data), expected_values)


@pytest.mark.parametrize(
    "text, match_expected",
    [
        ("$[?((@.a + @.b) * 3 > 10)]", True),
        ("$[?(3 * (@.a + @.b) > 10)]", True),
        ("$[?((@.a + @.b) * 3 < 10)]", False),
        ("$[?(@.a + @.b > 3)]", True),
        ("$[?(@.a * 3 > 5)]", True),
    ],
)
def test_filter_arithmetic_grouping_roundtrip(text, match_expected):
    value = {"a": 2, "b": 2}
    data = [value]
    original = copy.deepcopy(data)
    query = parser.parse(text)
    replay = parser.parse(str(query))
    for expression in (query, replay):
        matches = expression.find(data)
        if match_expected:
            assert len(matches) == 1
            assert matches[0].value == value
        else:
            assert matches == []
    assert replay == query
    assert data == original
