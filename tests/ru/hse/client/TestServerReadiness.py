from unittest.mock import Mock, patch

import pytest
import requests

from TestServerClientSystem import _wait_server


def test_waits_until_api_routes_are_ready():
    with (
        patch("TestServerClientSystem.requests.post") as post,
        patch("TestServerClientSystem.time.sleep"),
    ):
        post.side_effect = [
            requests.ConnectionError("starting"),
            Mock(status_code=404),
            Mock(status_code=200),
        ]
        _wait_server("127.0.0.1", 7000)
    assert post.call_count == 3
    assert post.call_args.args[0].endswith("/account/balance")
    assert post.call_args.kwargs["json"] == {"login": "__readiness__", "session": 0}


def test_fails_when_api_does_not_become_ready():
    with (
        patch("TestServerClientSystem.time.monotonic", side_effect=[0, 0, 2]),
        patch(
            "TestServerClientSystem.requests.post", return_value=Mock(status_code=404)
        ),
        patch("TestServerClientSystem.time.sleep"),
        pytest.raises(RuntimeError, match="Server API was not ready"),
    ):
        _wait_server("127.0.0.1", 7000, timeout_s=1)
