"""Исключения Vulture. Обоснования: reports/vulture-analysis.txt."""

from ru.hse.client.Client import Client
from ru.hse.client.ApiClient import ApiClient

# Client используется в тестах.
Client

# ping входит в интерфейс авторизации.
ApiClient.ping
# Эти атрибуты читает unittest.mock.
_.return_value
_.side_effect

# pytest запускает фикстуру через autouse=True.
_.server_for_tests
