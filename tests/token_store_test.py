from unittest.mock import patch

import pytest
from pydantic import ValidationError

import src.my_ms_app_handler.token_store as token_store_module
from src.my_ms_app_handler.token_store import TokenStore


def test_token_store_success_properties_and_not_expired():
    payload = {
        "exp": 2000.0,
        "name": "John Doe",
        "given_name": "John",
        "unique_name": "john.doe@example.com",
        "tid": "tenant-123",
        "oid": "user-123",
    }

    with (
        patch.object(
            token_store_module.jwt,
            "decode",
            return_value=payload,
        ) as mocked_decode,
        patch.object(token_store_module, "now", return_value=1000.0),
    ):
        token = TokenStore(access_token="fake.jwt.token", refresh_token="refresh-token")

        mocked_decode.assert_called_once_with(
            "fake.jwt.token",
            options={
                "verify_signature": False,
                "verify_exp": False,
            },
        )
        assert token.user_id == "user-123"
        assert token.tenant_id == "tenant-123"
        assert token.name == "John Doe"
        assert token.given_name == "John"
        assert token.email == "john.doe@example.com"
        assert token.is_expired is False


def test_token_store_is_expired_true():
    payload = {
        "exp": 1000.0,
        "name": "Jane Doe",
        "given_name": "Jane",
        "unique_name": "jane.doe@example.com",
        "tid": "tenant-456",
        "oid": "user-456",
    }

    with (
        patch.object(token_store_module.jwt, "decode", return_value=payload),
        patch.object(token_store_module, "now", return_value=2000.0),
    ):
        token = TokenStore(access_token="fake.jwt.token", refresh_token="refresh-token")
        assert token.is_expired is True


def test_token_store_raises_assertion_when_expected_keys_missing():
    payload_missing_keys = {
        "exp": 1000.0,
        "name": "Missing Keys",
    }

    with patch.object(
        token_store_module.jwt,
        "decode",
        return_value=payload_missing_keys,
    ):
        with pytest.raises(
            ValidationError,
            match="Missing expected keys in token payload",
        ):
            TokenStore(access_token="fake.jwt.token", refresh_token="refresh-token")
