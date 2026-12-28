import json
from pathlib import Path

import pytest

from src.my_ms_app_handler.config import (
    Config,
    get_config,
)


class TestBase:
    """Test cases for the Base configuration model."""

    def test_no_required_endpoints(self):
        """Test that Base raises error when required endpoints are missing."""
        with pytest.raises(ValueError, match="Missing required endpoints"):
            Config(
                name="MyApp",
                client_id="test-client-id",
                redirect_uri="https://example.com/callback",
                scope="openid profile email",
                endpoints={},
            )

    def test_creation_with_required_fields(self):
        """Test creating a Base instance with required fields."""
        base = Config(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            endpoints={
                "ms_login": {"method": "GET", "url": "https://example.com"},
                "authorize": {"method": "GET", "url": "https://another.com/authorize"},
                "token": {"method": "POST", "url": "https://another.com/token"},
            },
        )
        assert base.model_dump() == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "endpoints": {
                "ms_login": {"method": "GET", "url": "https://example.com", "desc": ""},
                "authorize": {
                    "method": "GET",
                    "url": "https://another.com/authorize",
                    "desc": "",
                },
                "token": {
                    "method": "POST",
                    "url": "https://another.com/token",
                    "desc": "",
                },
            },
        }

    def test_creation_with_keywords(self):
        """Test creating a Base instance with additional keywords."""
        base = Config(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            environment="production",
            endpoints={
                "ms_login": {"method": "GET", "url": "https://example.com"},
                "authorize": {"method": "GET", "url": "authorize"},
                "token": {"method": "POST", "url": "token"},
            },
        )
        assert base.model_dump() == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "environment": "production",
            "endpoints": {
                "ms_login": {"method": "GET", "url": "https://example.com", "desc": ""},
                "authorize": {
                    "method": "GET",
                    "url": "https://example.com/authorize",
                    "desc": "",
                },
                "token": {
                    "method": "POST",
                    "url": "https://example.com/token",
                    "desc": "",
                },
            },
        }

    def test_model_dump(self):
        """Test model_dump method returns all required fields plus keywords."""
        base = Config(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            custom_field="custom_value",
            endpoints={
                "ms_login": {"method": "GET", "url": "https://example.com"},
                "authorize": {"method": "GET", "url": "https://example.com/authorize"},
                "token": {"method": "POST", "url": "https://example.com/token"},
            },
        )
        result = base.model_dump()

        assert result == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "custom_field": "custom_value",
            "endpoints": {
                "ms_login": {"method": "GET", "url": "https://example.com", "desc": ""},
                "authorize": {
                    "method": "GET",
                    "url": "https://example.com/authorize",
                    "desc": "",
                },
                "token": {
                    "method": "POST",
                    "url": "https://example.com/token",
                    "desc": "",
                },
            },
        }

    def test_missing_required_field_client_id(self):
        """Test that Base raises error when client_id is missing."""
        with pytest.raises(ValueError):
            Config(
                redirect_uri="https://example.com/callback",
                scope="openid profile email",
            )

    def test_missing_required_field_redirect_uri(self):
        """Test that Base raises error when redirect_uri is missing."""
        with pytest.raises(ValueError):
            Config(client_id="test-client-id", scope="openid profile email")

    def test_missing_required_field_scope(self):
        """Test that Base raises error when scope is missing."""
        with pytest.raises(ValueError):
            Config(
                client_id="test-client-id", redirect_uri="https://example.com/callback"
            )


class TestGetConfig:
    def test_get_config(self, tmp_path: Path):
        """Test retrieving the app configuration."""
        file = tmp_path / "App1.txt"
        config_file = tmp_path / "app_config.json"
        data = {
            "name": "App1",
            "client_id": "app1-client-id",
            "redirect_uri": "https://app1.example.com/callback",
            "scope": "openid profile email",
            "tenant_id": "tenant-1",
            "endpoints": {
                "ms_login": {"method": "GET", "url": "https://app1.example.com"},
                "authorize": {"method": "GET", "url": "authorize"},
                "token": {"method": "POST", "url": "token"},
            },
        }
        file.write_text(
            str(config_file)
        )  # Save the path to the config file in the token handler file
        config_file.write_text(
            json.dumps(data)
        )  # Create the actual JSON file for the configuration
        config = get_config(app_name="App1", config_handler_folder=tmp_path)
        assert isinstance(config, Config)
        assert config.model_dump() == {
            "name": "App1",
            "client_id": "app1-client-id",
            "redirect_uri": "https://app1.example.com/callback",
            "scope": "openid profile email",
            "tenant_id": "tenant-1",
            "endpoints": {
                "ms_login": {
                    "method": "GET",
                    "url": "https://app1.example.com",
                    "desc": "",
                },
                "authorize": {
                    "method": "GET",
                    "url": "https://app1.example.com/authorize",
                    "desc": "",
                },
                "token": {
                    "method": "POST",
                    "url": "https://app1.example.com/token",
                    "desc": "",
                },
            },
        }

    def test_get_config_file_path(self, tmp_path: Path):
        """Test retrieving the app configuration file path."""
        file = tmp_path / "App1.txt"
        file.write_text("any_path")
        path = get_config(
            app_name="App1", config_handler_folder=tmp_path, return_file_path=True
        )
        assert path == "any_path"
