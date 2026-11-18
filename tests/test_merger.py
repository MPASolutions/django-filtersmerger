"""
Tests for ``FilterMerger``, ``TotalFilter`` and ``RequestFilter``: the filters listed in FILTER_MERGER_CLASSES
are applied one after the other, and the ones that changed the queryset are reported as applied.
"""

import pytest
from django.test import RequestFactory
from tests.testapp.models import Item

from django_filtersmerger import FilterMerger, RequestFilter
from django_filtersmerger.params import DictFilterParams, RequestFilterParams
from django_filtersmerger.total import TotalFilter

COLOR = "tests.filters.ColorFilter"
SIZE = "tests.filters.SizeFilter"
CLONE = "tests.filters.CloneFilter"
KWARGS = "tests.filters.KwargsFilter"


def names(queryset):
    """Sorted names of the items in the queryset."""
    return sorted(queryset.values_list("name", flat=True))


# ###################################### REQUEST FILTER ######################################


def test_request_filter_returns_the_queryset_untouched(items):
    queryset = Item.objects.all()
    assert RequestFilter().filter_queryset(queryset) is queryset


def test_request_filter_refuses_to_read_a_param_before_the_params_are_set():
    with pytest.raises(Exception, match="Params not set"):
        RequestFilter().get_param("COLOR")


def test_request_filter_reads_the_params_it_was_given():
    request_filter = RequestFilter()
    params = DictFilterParams({"COLOR": "red"})
    request_filter.set_params(params)
    assert request_filter.get_params() is params
    assert request_filter.get_param("COLOR") == "red"


# ###################################### TOTAL FILTER ######################################


def test_total_filter_chains_every_registered_filter(items):
    total_filter = TotalFilter()
    total_filter.set_params(DictFilterParams({"COLOR": "red", "SIZE": "5"}))
    assert names(total_filter.filter_queryset(Item.objects.all())) == ["red_big"]
    assert total_filter.get_last_applied() == [COLOR, SIZE]


def test_total_filter_follows_the_order_of_the_settings(items, settings):
    settings.FILTER_MERGER_CLASSES = [SIZE, COLOR]
    total_filter = TotalFilter()
    total_filter.set_params(DictFilterParams({"COLOR": "red", "SIZE": "5"}))
    total_filter.filter_queryset(Item.objects.all())
    assert total_filter.get_last_applied() == [SIZE, COLOR]


def test_total_filter_passes_its_kwargs_to_every_filter(items, settings):
    settings.FILTER_MERGER_CLASSES = [KWARGS]
    total_filter = TotalFilter()
    total_filter.set_params(DictFilterParams({}))
    assert names(total_filter.filter_queryset(Item.objects.all(), color="blue")) == ["blue_big", "blue_small"]
    assert total_filter.get_last_applied() == [KWARGS]


def test_total_filter_has_nothing_applied_before_filtering():
    assert TotalFilter().get_last_applied() is None


def test_total_filter_counts_as_applied_a_filter_returning_a_copy_of_the_queryset(items, settings):
    # the queryset is compared by identity: a copy counts as applied even if it filters nothing
    settings.FILTER_MERGER_CLASSES = [CLONE]
    total_filter = TotalFilter()
    total_filter.set_params(DictFilterParams({}))
    assert len(total_filter.filter_queryset(Item.objects.all())) == 4
    assert total_filter.get_last_applied() == [CLONE]


def test_total_filter_raises_on_a_class_that_does_not_exist(settings):
    settings.FILTER_MERGER_CLASSES = ["tests.filters.MissingFilter"]
    total_filter = TotalFilter()
    total_filter.set_params(DictFilterParams({}))
    with pytest.raises(AttributeError):
        total_filter.filter_queryset(Item.objects.none())


# ###################################### MERGER ######################################


def test_merger_without_params_leaves_the_queryset_unfiltered(items):
    filter_merger = FilterMerger()
    assert names(filter_merger.get_queryset(Item)) == ["blue_big", "blue_small", "red_big", "red_small"]
    assert filter_merger.get_last_applied() == []


def test_merger_filters_with_a_dictionary_of_params(items):
    filter_merger = FilterMerger(params={"COLOR": "blue"})
    assert names(filter_merger.get_queryset(Item)) == ["blue_big", "blue_small"]
    assert filter_merger.get_last_applied() == [COLOR]


def test_merger_filters_with_the_params_of_the_request(items):
    request = RequestFactory().get("/", {"COLOR": "red", "SIZE": "5"})
    filter_merger = FilterMerger(request=request)
    assert names(filter_merger.get_queryset(Item)) == ["red_big"]
    assert filter_merger.get_last_applied() == [COLOR, SIZE]


def test_merger_prefers_the_request_over_the_dictionary(items):
    request = RequestFactory().get("/", {"COLOR": "red"})
    filter_merger = FilterMerger(request=request, params={"COLOR": "blue"})
    assert isinstance(filter_merger.get_params_proxy(), RequestFilterParams)
    assert names(filter_merger.get_queryset(Item)) == ["red_big", "red_small"]


def test_merger_reads_an_empty_dictionary_of_params():
    params = FilterMerger(params={}).get_params_proxy()
    assert isinstance(params, DictFilterParams)
    assert params.params == {}


def test_merger_without_request_and_params_reads_an_empty_dictionary():
    params = FilterMerger().get_params_proxy()
    assert isinstance(params, DictFilterParams)
    assert params.params == {}


def test_merger_starts_from_the_initial_queryset(items):
    filter_merger = FilterMerger(params={"SIZE": "5"})
    queryset = filter_merger.get_queryset(Item, initial_queryset=Item.objects.filter(color="red"))
    assert names(queryset) == ["red_big"]


def test_merger_returns_the_queryset_and_the_applied_filters(items):
    queryset, applied = FilterMerger(params={"SIZE": "5"}).get_queryset_applied(Item)
    assert names(queryset) == ["blue_big", "red_big"]
    assert applied == [SIZE]


def test_merger_filters_a_given_queryset(items):
    filter_merger = FilterMerger(params={"COLOR": "red"})
    queryset = filter_merger.filter_queryset(Item.objects.filter(size=1))
    assert names(queryset) == ["red_small"]
    assert filter_merger.get_last_applied() == [COLOR]


def test_merger_debug_headers_list_the_applied_filters(items):
    filter_merger = FilterMerger(params={"COLOR": "red", "SIZE": "5"})
    filter_merger.filter_queryset(Item.objects.all())
    assert filter_merger.get_last_debug_headers() == {"MpaFilterApplied": f"{COLOR},{SIZE}"}


@pytest.mark.parametrize("params", [None, {}])
def test_merger_debug_headers_are_empty_without_applied_filters(items, params):
    filter_merger = FilterMerger(params=params)
    assert filter_merger.get_last_debug_headers() == {"MpaFilterApplied": ""}
    filter_merger.filter_queryset(Item.objects.all())
    assert filter_merger.get_last_debug_headers() == {"MpaFilterApplied": ""}


# ###################################### DEFECTS ######################################


def test_merger_without_the_setting_leaves_the_queryset_unfiltered(items, settings):
    del settings.FILTER_MERGER_CLASSES
    filter_merger = FilterMerger(params={"COLOR": "red"})
    assert len(filter_merger.get_queryset(Item)) == 4
    assert filter_merger.get_last_applied() == []
