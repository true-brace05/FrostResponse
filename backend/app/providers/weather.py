from abc import ABC, abstractmethod
from typing import Optional, Dict, Any


class WeatherProviderABC(ABC):
    """Abstract base class for weather providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the name of the weather provider."""

    @abstractmethod
    def get_current_conditions(self) -> Dict[str, Any]:
        """Get current weather conditions.

        Returns a dict with keys: temperature, humidity, wind_speed,
        precipitation, frost_risk, source, note.
        """

    @abstractmethod
    def get_forecast(self, days: int = 3) -> Dict[str, Any]:
        """Get weather forecast for the specified number of days."""

    def get_status(self) -> Dict[str, Any]:
        """Get provider status information."""
        return {
            "provider": self.provider_name,
            "source": self.get_current_conditions().get("source", "unknown"),
        }


class MockWeatherProvider(WeatherProviderABC):
    """Mock weather provider for development and testing.

    Identifies itself as mock data. Does not connect to any live API.
    """

    @property
    def provider_name(self) -> str:
        return "mock"

    def get_current_conditions(self) -> Dict[str, Any]:
        return {
            "temperature": None,
            "humidity": None,
            "wind_speed": None,
            "precipitation": None,
            "frost_risk": None,
            "source": "mock",
            "note": "Weather data not yet available - using mock placeholder",
        }

    def get_forecast(self, days: int = 3) -> Dict[str, Any]:
        return {
            "source": "mock",
            "note": f"Forecast data not available - mock placeholder for {days} days",
            "forecast": [],
        }


class WeatherProviderFactory:
    """Factory for creating weather provider instances."""

    _providers = {
        "mock": MockWeatherProvider,
    }

    @classmethod
    def create_provider(cls, provider_type: str = "mock") -> WeatherProviderABC:
        """Create a weather provider instance of the given type.

        Args:
            provider_type: The type of provider to create. Defaults to "mock".

        Returns:
            An instance of the requested weather provider.

        Raises:
            ValueError: If the provider type is not recognized.
        """
        if provider_type not in cls._providers:
            raise ValueError(
                f"Unknown weather provider type: {provider_type}. "
                f"Available: {list(cls._providers.keys())}"
            )
        return cls._providers[provider_type]()