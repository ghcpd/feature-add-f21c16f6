"""Tests verifying that URL query parameter ordering is preserved as provided by the user."""

import collections

import requests


class TestParameterOrderPreservation:
    """Verify that the library preserves the order of query parameters
    exactly as specified by the caller, rather than rearranging them."""

    def test_ordered_dict_params_preserve_insertion_order(self):
        """An OrderedDict of params should appear in the URL in insertion order."""
        params = collections.OrderedDict(
            [("z", 1), ("a", 1), ("k", 1), ("d", 1)]
        )
        req = requests.Request("GET", "http://example.com/", params=params).prepare()
        assert req.url == "http://example.com/?z=1&a=1&k=1&d=1"

    def test_list_of_tuples_params_preserve_order(self):
        """A list of (key, value) tuples should keep the given order in the URL."""
        params = [("second", "2"), ("first", "1"), ("third", "3")]
        req = requests.Request("GET", "http://example.com/", params=params).prepare()
        assert req.url == "http://example.com/?second=2&first=1&third=3"

    def test_post_body_preserves_field_order(self):
        """POST form data provided as an OrderedDict should preserve field order
        in the encoded body."""
        data = collections.OrderedDict(
            [("zeta", "last"), ("alpha", "first"), ("mu", "middle")]
        )
        req = requests.Request(
            "POST", "http://example.com/form", data=data
        ).prepare()
        assert req.body == "zeta=last&alpha=first&mu=middle"

    def test_duplicate_keys_preserve_order(self):
        """When the same key appears multiple times, the original order must
        be maintained."""
        params = [("b", "1"), ("a", "2"), ("b", "3")]
        req = requests.Request("GET", "http://example.com/", params=params).prepare()
        # All three pairs in original order
        assert req.url == "http://example.com/?b=1&a=2&b=3"

    def test_mixed_session_params_preserve_order(self):
        """Parameters passed through a Session should also keep order."""
        params = collections.OrderedDict(
            [("q", "search"), ("category", "books"), ("author", "Doe")]
        )
        session = requests.Session()
        req = requests.Request("GET", "http://example.com/", params=params)
        prep = session.prepare_request(req)
        assert prep.url == "http://example.com/?q=search&category=books&author=Doe"
