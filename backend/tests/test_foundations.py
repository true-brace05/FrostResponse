"""Backend tests for FrostResponse Phase 1."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client():
    """Create a test client for the FastAPI app."""
    from app.main import app
    yield TestClient(app)


def test_application_startup(client):
    """Test that the application starts up successfully."""
    from app.main import app as app_import
    assert app_import is not None


def test_health_endpoint(client):
    """Test the root health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data


def test_api_health_endpoint(client):
    """Test the API v1 health endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_api_health_database_endpoint(client):
    """Test the API v1 database health endpoint."""
    response = client.get("/api/v1/health/database")
    assert response.status_code in (200, 503)
    data = response.json()
    assert "status" in data


def test_provider_routes(client):
    """Test provider-related endpoints."""
    # Test weather provider info
    response = client.get("/api/v1/weather/provider")
    assert response.status_code == 200
    data = response.json()
    assert data["provider"] == "mock"

    # Test current weather
    response = client.get("/api/v1/weather/current")
    assert response.status_code == 200
    data = response.json()
    assert data["source"] == "mock"

    # Test AI provider info
    response = client.get("/api/v1/ai/provider")
    assert response.status_code == 200
    data = response.json()
    assert data["provider"] == "mock"


def test_configuration_validation():
    """Test that configuration values are properly set."""
    from app.core.config import Settings
    settings = Settings()
    assert settings.APP_ENV in ("development", "production", "staging")
    assert settings.DATABASE_URL is not None
    assert settings.FRONTEND_ORIGIN is not None
    assert settings.WEATHER_PROVIDER is not None
    assert settings.AI_PROVIDER is not None
    assert settings.AWS_REGION is not None


def test_provider_selection_weather():
    """Test weather provider selection."""
    from app.providers.weather import WeatherProviderFactory
    provider = WeatherProviderFactory.create_provider("mock")
    assert provider.provider_name == "mock"


def test_provider_selection_ai():
    """Test AI provider selection."""
    from app.providers.ai import AIProviderFactory
    provider = AIProviderFactory.create_provider("mock")
    assert provider.provider_name == "mock"


def test_mock_provider_identification_weather():
    """Test that mock weather provider identifies itself as mock."""
    from app.providers.weather import MockWeatherProvider
    provider = MockWeatherProvider()
    assert provider.provider_name == "mock"
    status = provider.get_status()
    assert status["provider"] == "mock"


def test_mock_provider_identification_ai():
    """Test that mock AI provider identifies itself as mock."""
    from app.providers.ai import MockAIProvider
    provider = MockAIProvider()
    assert provider.provider_name == "mock"
    explanation = provider.explain("test query", {})
    assert "[Mock AI]" in explanation


def test_env_variables_exist():
    """Test that environment variables are configured."""
    from app.core.config import Settings
    settings = Settings()
    assert hasattr(settings, "APP_ENV")
    assert hasattr(settings, "DATABASE_URL")
    assert hasattr(settings, "FRONTEND_ORIGIN")
    assert hasattr(settings, "WEATHER_PROVIDER")
    assert hasattr(settings, "AI_PROVIDER")
    assert hasattr(settings, "AWS_REGION")