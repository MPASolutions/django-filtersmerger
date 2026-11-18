"""
Tests for ``django_filtersmerger.params``: where a filter parameter is read from.

RequestFilterParams looks in GET, then POST, then in the JSON of the ``post`` GET param or, for an ajax
request, of the body. DictFilterParams reads a plain dictionary, the way scripts call the filters.
"""

import json

import pytest
from django.test import RequestFactory

from django_filtersmerger.params import DictFilterParams, FilterParams, RequestFilterParams

AJAX = {"HTTP_X_REQUESTED_WITH": "XMLHttpRequest"}


@pytest.fixture
def rf():
    """Factory of the requests read by RequestFilterParams."""
    return RequestFactory()


# ###################################### BASE ######################################


def test_base_params_return_none_for_any_name():
    assert FilterParams().get_param("COLOR") is None


# ###################################### DICT ######################################


def test_dict_params_return_the_value_of_the_key():
    assert DictFilterParams({"COLOR": "red"}).get_param("COLOR") == "red"


def test_dict_params_return_none_for_a_missing_key():
    assert DictFilterParams({"COLOR": "red"}).get_param("SIZE") is None


def test_dict_params_keep_the_type_of_the_value():
    assert DictFilterParams({"SIZE": [1, 2]}).get_param("SIZE") == [1, 2]


# ###################################### GET AND POST ######################################


def test_request_params_read_a_get_param(rf):
    params = RequestFilterParams(rf.get("/", {"COLOR": "red"}))
    assert params.get_param("COLOR") == "red"


def test_request_params_return_empty_string_for_a_get_param_without_value(rf):
    params = RequestFilterParams(rf.get("/?COLOR="))
    assert params.get_param("COLOR") == ""


def test_request_params_return_the_last_value_of_a_repeated_get_param(rf):
    params = RequestFilterParams(rf.get("/?COLOR=red&COLOR=blue"))
    assert params.get_param("COLOR") == "blue"


def test_request_params_read_a_form_post_param(rf):
    params = RequestFilterParams(rf.post("/", {"COLOR": "red"}))
    assert params.get_param("COLOR") == "red"


def test_request_params_prefer_get_over_post(rf):
    params = RequestFilterParams(rf.post("/?COLOR=blue", {"COLOR": "red"}))
    assert params.get_param("COLOR") == "blue"


def test_request_params_return_none_for_a_missing_param(rf):
    params = RequestFilterParams(rf.post("/?SIZE=1", {"SIZE": "2"}))
    assert params.get_param("COLOR") is None


# ###################################### JSON ######################################


def test_request_params_read_the_json_of_the_post_get_param(rf):
    params = RequestFilterParams(rf.get("/", {"post": json.dumps({"COLOR": "red", "SIZE": 3})}))
    assert params.get_param("COLOR") == "red"
    assert params.get_param("SIZE") == 3


def test_request_params_ignore_a_post_get_param_that_is_not_json(rf):
    params = RequestFilterParams(rf.get("/", {"post": "{not json", "COLOR": "red"}))
    assert params.data is None
    assert params.get_param("COLOR") == "red"
    assert params.get_param("SIZE") is None


def test_request_params_read_the_json_body_of_an_ajax_request(rf):
    request = rf.post("/", json.dumps({"COLOR": "red"}), content_type="application/json", **AJAX)
    assert RequestFilterParams(request).get_param("COLOR") == "red"


def test_request_params_ignore_the_json_body_of_a_request_that_is_not_ajax(rf):
    request = rf.post("/", json.dumps({"COLOR": "red"}), content_type="application/json")
    params = RequestFilterParams(request)
    assert params.data is None
    assert params.get_param("COLOR") is None


def test_request_params_ignore_an_ajax_body_that_is_not_json(rf):
    request = rf.post("/", {"COLOR": "red"}, **AJAX)
    params = RequestFilterParams(request)
    assert params.data is None
    assert params.get_param("COLOR") == "red"


def test_request_params_prefer_the_post_get_param_over_the_ajax_body(rf):
    request = rf.post(
        "/?post=" + json.dumps({"COLOR": "blue"}),
        json.dumps({"COLOR": "red"}),
        content_type="application/json",
        **AJAX,
    )
    assert RequestFilterParams(request).get_param("COLOR") == "blue"


def test_request_params_prefer_get_over_the_json(rf):
    request = rf.post("/?COLOR=blue", json.dumps({"COLOR": "red"}), content_type="application/json", **AJAX)
    assert RequestFilterParams(request).get_param("COLOR") == "blue"


def test_request_params_return_none_when_the_json_is_null(rf):
    params = RequestFilterParams(rf.get("/", {"post": "null"}))
    assert params.get_param("COLOR") is None


# ###################################### DEFECTS ######################################


def test_request_params_ignore_a_json_body_that_is_not_an_object(rf):
    request = rf.post("/", json.dumps(["red"]), content_type="application/json", **AJAX)
    assert RequestFilterParams(request).get_param("COLOR") is None


def test_request_params_read_a_multipart_post_already_parsed(rf):
    request = rf.post("/", {"COLOR": "red"})
    assert request.POST["COLOR"] == "red"
    assert RequestFilterParams(request).get_param("COLOR") == "red"
