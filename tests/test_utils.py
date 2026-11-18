"""
Tests for ``django_filtersmerger.utils`` and the ``filtersmerger_utils`` template tags: the PARAM of the
registered filters, grouped the way the django-webix list buttons remove them.
"""

import pytest
from django.template import Context, Template
from tests import filters

from django_filtersmerger.utils import get_registered_filters_param, get_request_filter


@pytest.fixture
def registered(settings):
    """One filter for each group of the template tags, plus one without PARAM."""
    settings.FILTER_MERGER_CLASSES = [
        "tests.filters.ColorFilter",
        "tests.filters.DjangoBaseWebixFilter",
        "tests.filters.SpatialFilter",
        "tests.filters.CloneFilter",
    ]


# ###################################### CLASS LOOKUP ######################################


def test_get_request_filter_imports_the_class_of_a_dotted_path():
    assert get_request_filter("tests.filters.ColorFilter") is filters.ColorFilter


def test_get_request_filter_raises_on_a_missing_module():
    with pytest.raises(ModuleNotFoundError):
        get_request_filter("tests.missing.ColorFilter")


def test_get_request_filter_raises_on_a_missing_class():
    with pytest.raises(AttributeError):
        get_request_filter("tests.filters.MissingFilter")


# ###################################### PARAM OF ONE FILTER ######################################


def test_registered_param_of_a_filter_by_class_name(registered):
    assert get_registered_filters_param("ColorFilter") == "COLOR"


def test_registered_param_is_none_for_a_filter_without_param(registered):
    assert get_registered_filters_param("CloneFilter") is None


@pytest.mark.parametrize("filter_name", ["SizeFilter", "", "tests.filters.ColorFilter"])
def test_registered_param_is_none_for_a_filter_not_registered(registered, filter_name):
    assert get_registered_filters_param(filter_name) is None


# ###################################### PARAMS OF ALL FILTERS ######################################


def test_registered_params_group_the_filters(registered):
    assert get_registered_filters_param() == {
        "registered_filters": {
            "ColorFilter": "COLOR",
            "DjangoBaseWebixFilter": "filters",
            "SpatialFilter": "GEOFILTER",
            "CloneFilter": None,
        },
        "extra_filter": {"ColorFilter": "COLOR", "CloneFilter": None},
        "spatial_filter": {"SpatialFilter": "GEOFILTER"},
    }


def test_registered_params_are_empty_without_filters(settings):
    settings.FILTER_MERGER_CLASSES = []
    assert get_registered_filters_param() == {"registered_filters": {}, "extra_filter": {}, "spatial_filter": {}}


# ###################################### TEMPLATE TAGS ######################################


def test_request_filter_param_template_filter_renders_the_param(registered):
    template = Template(
        "{% load filtersmerger_utils %}"
        "{% with param='SpatialFilter'|request_filter_param %}[{{ param }}]{% endwith %}"
        "[{{ 'SizeFilter'|request_filter_param }}]"
    )
    assert template.render(Context()) == "[GEOFILTER][None]"


def test_get_request_filter_params_tag_fills_the_context(registered):
    template = Template(
        "{% load filtersmerger_utils %}[{% get_request_filter_params %}]"
        "{{ filter_params.DjangoBaseWebixFilter }},"
        "{{ extra_filter_params.ColorFilter }},"
        "{{ extra_filter_params.SpatialFilter|default:'-' }},"
        "{{ spatial_filter_params.SpatialFilter }}"
    )
    assert template.render(Context()) == "[]filters,COLOR,-,GEOFILTER"
