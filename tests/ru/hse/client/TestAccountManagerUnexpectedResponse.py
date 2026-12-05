from unittest.mock import Mock, patch

import pytest

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.AccountManager import AccountManager
from ru.hse.OperationResponse import OperationResponse


@pytest.mark.parametrize("method", ["register", "login", "logout"])
def test_unexpected_response_is_recorded_as_operation_exception(method):
    manager = AccountManager(
        Mock(spec=IAuthorizationSource), Mock(spec=IAccountDataSource)
    )
    response = OperationResponse(999, "unexpected server response")
    with patch.object(manager, f"call_{method}", return_value=response):
        if method == "logout":
            account = Account("login")
            account.active_session = 123
            manager.active_accounts["login"] = account
            assert manager.logout(account) is False
        else:
            assert getattr(manager, method)("login", "password") is None

    exceptions = manager.get_exceptions()
    assert len(exceptions) == 1
    assert exceptions[0].response.code == OperationResponse.INCORRECT_RESPONSE
    assert exceptions[0].response.body is response
