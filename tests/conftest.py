"""Shared fixtures for the django-filtersmerger test suite."""

import pytest
from model_bakery import baker


@pytest.fixture
def items(db):
    """Four items covering every combination of color and size used by the test filters."""
    return {
        "red_small": baker.make("testapp.Item", name="red_small", color="red", size=1),
        "red_big": baker.make("testapp.Item", name="red_big", color="red", size=10),
        "blue_small": baker.make("testapp.Item", name="blue_small", color="blue", size=1),
        "blue_big": baker.make("testapp.Item", name="blue_big", color="blue", size=10),
    }
