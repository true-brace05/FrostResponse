from fastapi import FastAPI, APIRouter, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings
from app.db.session import engine, get_session_context, check_database_health, Base
from app.providers.weather import WeatherProviderFactory, MockWeatherProvider
from app.providers.ai import AIProviderFactory, MockAIProvider

from app.api.routes.health import router as health_router

# Create settings instance
settings = Settings()

# API v1 router with prefix /api/v1
api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health_router)

# Provider routes - no prefix here since api_router already has /api/v1
provider_router = APIRouter(tags=["providers"])


@provider_router.get("/weather/provider", summary="Get weather provider info")
async def get_weather_provider():
    """Get the current weather provider information."""
    provider = WeatherProviderFactory.create_provider(settings.WEATHER_PROVIDER)
    status = provider.get_status()
    return {"provider": status["provider"], "source": status["source"]}


@provider_router.get("/weather/current", summary="Get current weather conditions")
async def get_current_weather():
    """Get current weather conditions from the configured provider.

    The provider source is always clearly identified. Mock data will
    explicitly label itself as such.
    """
    provider = WeatherProviderFactory.create_provider(settings.WEATHER_PROVIDER)
    return provider.get_current_conditions()


@provider_router.get("/weather/forecast", summary="Get weather forecast")
async def get_weather_forecast(days: int = 3):
    """Get weather forecast from the configured provider."""
    provider = WeatherProviderFactory.create_provider(settings.WEATHER_PROVIDER)
    return provider.get_forecast(days=days)


@provider_router.get("/ai/provider", summary="Get AI provider info")
async def get_ai_provider():
    """Get the current AI explanation provider information."""
    provider = AIProviderFactory.create_provider(settings.AI_PROVIDER)
    return {"provider": provider.provider_name}


@provider_router.get("/ai/explain", summary="Get AI explanation")
async def get_ai_explanation(query: str):
    """Get an AI-powered explanation from the configured provider.

    The provider always identifies itself. Mock data explicitly labels
    itself as such and never pretends to be live.
    """
    provider = AIProviderFactory.create_provider(settings.AI_PROVIDER)
    return provider.explain(query, {"source": provider.provider_name})


# Include routers
api_router.include_router(provider_router)

# Include the api router in the app
app = FastAPI(
    title="FrostResponse API",
    version="0.1.0",
    description="""
    FrostResponse API - Crop-specific agricultural decision support platform.
    
    Phase 1 foundation endpoint for the FrostResponse platform.
    This API supports the mustard frost-risk assessment system for Rajasthan, India pilots.
    
    ## Current Phase 1 Scope:
    - Database connectivity and session management
    - Health check endpoints
    - Configuration management
    - Provider abstraction layer with mock providers
    - Dependency injection for provider selection
    
    ## Future Phases:
    - Weather provider integration (IMD API)
    - AI explanation layer (Bedrock/LLM)
    - Risk engine with deterministic agricultural rules
    - Farmer notifications
    - Advisory system
    """,
    terms_of_service="",
    contact={"name": "FrostResponse Team", "email": "admin@frostresponse.local"},
    license_info={"name": "MIT", "identifier": "MIT"},
)

# Set CORS origins from settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_ORIGIN,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the API router
app.include_router(api_router)


@app.get("/health", include_in_schema=False)
async def app_health():
    """Returns application health status."""
    db_healthy = await check_database_health()
    return {
        "status": "healthy" if db_healthy else "degraded",
        "database": "connected" if db_healthy else "disconnected",
        "env": settings.APP_ENV,
    }


async def get_db_health() -> bool:
    """Check database health from request context."""
    return await check_database_health()