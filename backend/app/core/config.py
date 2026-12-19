from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}

    APP_ENV: str = "development"
    DATABASE_URL: str = "postgresql://frostadmin:local_dev_password@localhost:5432/frostresponse"
    FRONTEND_ORIGIN: str = "http://localhost:5173"
    WEATHER_PROVIDER: str = "mock"
    AI_PROVIDER: str = "mock"
    AWS_REGION: str = "us-east-1"


get = Settings  # alias for compatibility