from unittest.mock import Mock

import pytest

from ru.hse.client.AccountManager import AccountManager
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


@pytest.mark.parametrize("method", ["register", "login"])
def test_zero_is_a_valid_session_identifier(method):
    auth = Mock(spec=IAuthorizationSource)
    getattr(auth, method).return_value = OperationResponse(OperationResponse.SUCCEED, 0)
    auth.logout.return_value = OperationResponse(OperationResponse.SUCCEED)
    manager = AccountManager(auth, Mock(spec=IAccountDataSource))

    account = getattr(manager, method)("user", "test-credential")

    assert account is not None
    assert account.active_session == 0
    assert manager.logout(account) is True
    auth.logout.assert_called_once_with("user", 0)
