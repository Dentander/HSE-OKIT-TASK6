from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str):
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def withdraw(self, amount):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, self.active_session, amount)
        session_error = OperationResponse.INCORRECT_SESSION_RESPONSE
        return self._normalize_response(
            response,
            {OperationResponse.INCORRECT_SESSION: session_error},
            (OperationResponse.SUCCEED, OperationResponse.NO_MONEY),
        )

    def deposit(self, amount):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._normalize_response(response, {}, (OperationResponse.SUCCEED,))

    def get_balance(self):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)
        return self._normalize_response(
            response,
            {
                OperationResponse.INCORRECT_SESSION: OperationResponse(
                    OperationResponse.INCORRECT_SESSION
                )
            },
            (OperationResponse.SUCCEED,),
        )

    @staticmethod
    def _normalize_response(response, extra_errors, balance_codes):
        connection_error = OperationResponse.CONNECTION_ERROR_RESPONSE
        error_responses = {
            OperationResponse.CONNECTION_ERROR: connection_error,
            OperationResponse.NOT_LOGGED: OperationResponse.NOT_LOGGED_RESPONSE,
        }
        error_responses.update(extra_errors)
        if response.code in error_responses:
            return error_responses[response.code]
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in balance_codes and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data):
        self.storage = accounts_data
