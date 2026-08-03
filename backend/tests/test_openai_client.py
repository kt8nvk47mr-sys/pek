"""Tests for openai_client module."""
import os
from unittest.mock import patch, MagicMock
import pytest

from backend.services.openai_client import get_client, get_model, reset_client


@pytest.fixture(autouse=True)
def _reset():
    reset_client()
    yield
    reset_client()


class TestGetClient:
    def test_singleton_returns_same_instance(self):
        c1 = get_client(api_key="test-key")
        c2 = get_client(api_key="test-key")
        assert c1 is c2

    def test_respects_env_key(self):
        with patch.dict("os.environ", {"OPENAI_API_KEY": "env-key"}):
            client = get_client()
            assert client.api_key == "env-key"

    def test_explicit_key_overrides_env(self):
        with patch.dict("os.environ", {"OPENAI_API_KEY": "env-key"}):
            client = get_client(api_key="explicit-key")
            assert client.api_key == "explicit-key"

    def test_timeout_is_configurable(self):
        c1 = get_client(api_key="k", timeout=10.0)
        assert c1.timeout == 10.0
        reset_client()
        c2 = get_client(api_key="k", timeout=60.0)
        assert c2.timeout == 60.0

    def test_max_retries_is_configurable(self):
        c1 = get_client(api_key="k", max_retries=0)
        assert c1.max_retries == 0
        reset_client()
        c2 = get_client(api_key="k", max_retries=5)
        assert c2.max_retries == 5


class TestRetryConfig:
    def test_retry_configured_on_client(self):
        client = get_client(api_key="test-key", max_retries=3)
        assert client.max_retries == 3

    def test_retry_default_is_two(self):
        client = get_client(api_key="test-key")
        assert client.max_retries == 2

    def test_no_retry_when_set_to_zero(self):
        client = get_client(api_key="test-key", max_retries=0)
        assert client.max_retries == 0


class TestMockFriendly:
    def test_client_can_be_replaced_with_mock(self):
        original = get_client(api_key="real-key")
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content="mocked"))]
        )

        with patch("backend.services.openai_client._client", mock_client):
            client = get_client()
            result = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": "test"}],
            )
            assert result.choices[0].message.content == "mocked"


class TestGetModel:
    def test_default_model(self):
        with patch.dict("os.environ", {}, clear=True):
            assert get_model() == "gpt-4o"

    def test_env_override(self):
        with patch.dict("os.environ", {"OPENAI_MODEL": "gpt-4o-mini"}):
            assert get_model() == "gpt-4o-mini"


class TestResetClient:
    def test_reset_creates_new_client(self):
        c1 = get_client(api_key="k1")
        reset_client()
        c2 = get_client(api_key="k2")
        assert c1 is not c2


class TestBaseUrl:
    def test_base_url_from_env(self):
        with patch.dict("os.environ", {"OPENAI_API_KEY": "k", "OPENAI_BASE_URL": "http://localhost:11434/v1"}, clear=True):
            client = get_client()
            assert "localhost:11434/v1" in str(client.base_url)

    def test_base_url_default_is_openai(self):
        with patch.dict("os.environ", {"OPENAI_API_KEY": "k"}, clear=True):
            client = get_client()
            assert "api.openai.com" in str(client.base_url)

    def test_base_url_not_passed_when_absent(self):
        with patch.dict("os.environ", {"OPENAI_API_KEY": "k"}, clear=True):
            client = get_client()
            assert str(client.base_url) == "https://api.openai.com/v1/"
