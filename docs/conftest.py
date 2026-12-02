"""
Support testing the interactive `pycon` examples in the documentation.
"""

import pytest


@pytest.fixture(autouse=True)
def reset_auto_id_field(monkeypatch):
    """Isolate each document from the ``auto_id_field`` global."""

    monkeypatch.setattr("jsonpath_ng.jsonpath.auto_id_field", None)
