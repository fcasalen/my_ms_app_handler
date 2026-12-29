import pytest

from src.my_ms_app_handler.config import Config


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
