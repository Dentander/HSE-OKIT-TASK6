from unittest.mock import Mock, patch

import pytest
import requests

from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.AccountManager import AccountManager


@pytest.mark.parametrize(
    "method,args",
    [
        ("withdraw", ("user", 1, 2.0)),
        ("deposit", ("user", 1, 2.0)),
        ("get_balance", ("user", 1)),
        ("register", ("user", "test-credential")),
        ("login", ("user", "test-credential")),
        ("logout", ("user", 1)),
    ],
)
def test_http_requests_have_timeout_and_keep_tls_validation(method, args):
    client = ApiClient("https://example.test")
    with patch("ru.hse.client.ApiClient.requests.post") as post:
        post.return_value.text = "0"
        getattr(client, method)(*args)
    assert post.call_args.kwargs["timeout"] == 10.0
    assert post.call_args.kwargs.get("verify", True) is True


def test_request_timeout_is_converted_to_operation_response():
    client = ApiClient("https://example.test")
    with patch(
        "ru.hse.client.ApiClient.requests.post", side_effect=requests.Timeout("timeout")
    ):
        response = client.get_balance("user", 1)
    assert response.code == response.UNDEFINED_ERROR


def test_ping_uses_validated_ip_without_shell_and_retries():
    client = ApiClient("https://example.test")
    resolved = [(2, 1, 6, "", ("127.0.0.1", 0))]
    with (
        patch("ru.hse.client.ApiClient.shutil.which", return_value="/usr/bin/ping"),
        patch("ru.hse.client.ApiClient.socket.getaddrinfo", return_value=resolved),
        patch("ru.hse.client.ApiClient.subprocess.run") as run,
    ):
        run.side_effect = [Mock(returncode=1), Mock(returncode=0)]
        assert client.ping("localhost", retry_count=1)
    assert run.call_count == 2
    assert run.call_args.args[0][-2:] == ["1", "127.0.0.1"]
    assert run.call_args.kwargs["shell"] is False
    assert run.call_args.kwargs["timeout"] == 5.0


def test_invalid_resolved_target_never_starts_a_process():
    client = ApiClient("https://example.test")
    resolved = [(2, 1, 6, "", ("127.0.0.1;echo injected", 0))]
    with (
        patch("ru.hse.client.ApiClient.shutil.which", return_value="/usr/bin/ping"),
        patch("ru.hse.client.ApiClient.socket.getaddrinfo", return_value=resolved),
        patch("ru.hse.client.ApiClient.subprocess.run") as run,
    ):
        assert client.ping("invalid.test", retry_count=0) is False
        run.assert_not_called()


@pytest.mark.parametrize("method", ["call_register", "call_login", "call_logout"])
def test_missing_authorization_source_raises_runtime_error(method):
    manager = AccountManager(Mock(), Mock())
    manager.server_auth_data = None
    args = (Mock(),) if method == "call_logout" else ("user", "test-credential")
    with pytest.raises(RuntimeError, match="Authorization source is not initialized"):
        getattr(manager, method)(*args)
