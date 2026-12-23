import json
from pathlib import Path

import pytest

from src.my_ms_app_handler.config import (
    APPConfig,
    get_app_config,
)


class TestBase:
    """Test cases for the Base configuration model."""

    def test_creation_with_required_fields(self):
        """Test creating a Base instance with required fields."""
        base = APPConfig(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            base_url="https://example.com",
            authorize_endpoint="https://another.com/authorize",
            token_endpoint="https://another.com/token",
        )
        assert base.model_dump() == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "base_url": "https://example.com",
            "authorize_endpoint": "https://another.com/authorize",
            "token_endpoint": "https://another.com/token",
        }

    def test_creation_with_keywords(self):
        """Test creating a Base instance with additional keywords."""
        base = APPConfig(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            base_url="https://example.com",
            environment="production",
        )
        assert base.model_dump() == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "environment": "production",
            "base_url": "https://example.com",
            "authorize_endpoint": "https://example.com/authorize",
            "token_endpoint": "https://example.com/token",
        }

    def test_model_dump(self):
        """Test model_dump method returns all required fields plus keywords."""
        base = APPConfig(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            custom_field="custom_value",
            base_url="https://example.com",
        )
        result = base.model_dump()

        assert result == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "custom_field": "custom_value",
            "base_url": "https://example.com",
            "authorize_endpoint": "https://example.com/authorize",
            "token_endpoint": "https://example.com/token",
        }

    def test_missing_required_field_client_id(self):
        """Test that Base raises error when client_id is missing."""
        with pytest.raises(ValueError):
            APPConfig(
                redirect_uri="https://example.com/callback",
                scope="openid profile email",
            )

    def test_missing_required_field_redirect_uri(self):
        """Test that Base raises error when redirect_uri is missing."""
        with pytest.raises(ValueError):
            APPConfig(client_id="test-client-id", scope="openid profile email")

    def test_missing_required_field_scope(self):
        """Test that Base raises error when scope is missing."""
        with pytest.raises(ValueError):
            APPConfig(
                client_id="test-client-id", redirect_uri="https://example.com/callback"
            )


def test_get_app_config(tmp_path: Path):
    """Test retrieving the app configuration."""
    file = tmp_path / "App1.txt"
    config_file = tmp_path / "app_config.json"
    data = {
        "name": "App1",
        "client_id": "app1-client-id",
        "redirect_uri": "https://app1.example.com/callback",
        "scope": "openid profile email",
        "base_url": "https://app1.example.com",
        "tenant_id": "tenant-1",
    }
    file.write_text(
        str(config_file)
    )  # Save the path to the config file in the token handler file
    config_file.write_text(
        json.dumps(data)
    )  # Create the actual JSON file for the configuration
    config = get_app_config(app_name="App1", config_handler_folder=tmp_path)
    assert isinstance(config, APPConfig)
    assert config.model_dump() == {
        "name": "App1",
        "client_id": "app1-client-id",
        "redirect_uri": "https://app1.example.com/callback",
        "scope": "openid profile email",
        "base_url": "https://app1.example.com",
        "tenant_id": "tenant-1",
        "authorize_endpoint": "https://app1.example.com/authorize",
        "token_endpoint": "https://app1.example.com/token",
    }


def test_get_app_config_file_path(tmp_path: Path):
    """Test retrieving the app configuration file path."""
    file = tmp_path / "App1.txt"
    file.write_text("any_path")
    path = get_app_config(
        app_name="App1", config_handler_folder=tmp_path, return_file_path=True
    )
    assert path == "any_path"
