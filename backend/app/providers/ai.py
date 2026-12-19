from abc import ABC, abstractmethod
from typing import Optional, Dict, Any


class AIExplanationProviderABC(ABC):
    """Abstract base class for AI explanation providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the name of the AI provider."""

    @abstractmethod
    def explain(self, query: str, context: Dict[str, Any]) -> str:
        """Generate an AI-powered explanation for the given query and context."""

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is available."""


class MockAIProvider(AIExplanationProviderABC):
    """Mock AI explanation provider for development and testing.

    Identifies itself as mock data. Does not connect to any LLM service.
    """

    @property
    def provider_name(self) -> str:
        return "mock"

    def explain(self, query: str, context: Dict[str, Any]) -> str:
        return (
            f"[Mock AI] Explanation for: '{query}'\\n"
            f"Context: {context.get('source', 'unknown source')}\\n"
            f"Note: No actual LLM call was made. "
            f"Validated agricultural explanations will be available "
            f"when the AI explanation layer is implemented."
        )

    def is_available(self) -> bool:
        return True


class AIProviderFactory:
    """Factory for creating AI explanation provider instances."""

    _providers = {
        "mock": MockAIProvider,
    }

    @classmethod
    def create_provider(cls, provider_type: str = "mock") -> AIExplanationProviderABC:
        """Create an AI explanation provider instance of the given type.

        Args:
            provider_type: The type of provider to create. Defaults to "mock".

        Returns:
            An instance of the requested AI explanation provider.

        Raises:
            ValueError: If the provider type is not recognized.
        """
        if provider_type not in cls._providers:
            raise ValueError(
                f"Unknown AI provider type: {provider_type}. "
                f"Available: {list(cls._providers.keys())}"
            )
        return cls._providers[provider_type]()