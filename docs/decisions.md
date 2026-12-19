# FrostResponse Architectural Decisions

## D1: Monorepo Structure with Separate Frontend/Backend

**Decision:** Use a monorepo structure with separate `frontend/` and `backend/` directories.

**Why:** Keeps related code together while maintaining clear separation between the React frontend and FastAPI backend. Enables shared configurations and easier dependency management. Avoids unnecessary infrastructure complexity for Phase 1.

**Alternatives considered:** Separate repositories for frontend and backend. chosen against due to increased operational overhead and reduced visibility for a small team.

---

## D2: Tailwind CSS v4 with @tailwindcss/vite

**Decision:** Use Tailwind CSS v4 with the @tailwindcss/vite Vite plugin.

**Why:** Tailwind CSS v4 is the latest stable version, and @tailwindcss/vite provides the correct Vite integration. This avoids the complex configuration required by tailwindcss v3 with postcss.

**Alternatives considered:** CSS modules, styled-components, Emotion. Chosen against due to additional dependencies and learning curve for a simple agricultural UI.

---

## D3: FastAPI with SQLAlchemy 2.0 and psycopg 3

**Decision:** Use FastAPI with SQLAlchemy 2.0 ORM and psycopg 3 async driver for PostgreSQL.

**Why:** FastAPI provides automatic OpenAPI docs, type validation, and async support. SQLAlchemy 2.0 is the latest stable ORM. psycopg 3 provides reliable PostgreSQL connectivity.

**Alternatives considered:** 
- Django ORM (too heavy for this use case)
- Peewee (lacks some needed features)
- Raw psycopg queries (no type safety, more error-prone)
- AsyncPG (compatible but psycopg 3 was chosen for sync/async flexibility)

---

## D4: Alembic for Database Migrations

**Decision:** Use Alembic for database migration management.

**Why:** Alembic is the standard migration tool for SQLAlchemy applications. It provides versioned migrations and supports both offline and online modes.

**Alternatives considered:** 
- No migrations (direct SQL) - rejected because the spec requires "store historical assessment inputs and rule versions rather than overwriting previous assessments"
- Flyway - rejected due to lack of Python integration and extra setup
- SQLModel - would be nice but Phase 1 requires establishing infrastructure gradually

---

## D5: pydantic-settings for Configuration

**Decision:** Use pydantic-settings for centralized configuration management.

**Why:** pydantic-settings provides typed environment variable configuration with Pydantic v2 validation. It supports env_file loading and extra="ignore" for flexibility.

**Alternatives considered:** 
- python-dotenv + manual os.environ handling - rejected because pydantic-settings provides type safety and centralization
- OS environment variables only - rejected because the spec requires .env.example for documentation

---

## D5: Mock Providers with Explicit Identification

**Decision:** Mock weather and AI providers explicitly identify themselves as mock data.

**Why:** The spec Principle 5 states: "Clearly distinguish mock, live, historical, stale, and missing data." Principle 8 states: "The LLM must never independently determine risk scores or invent agricultural advice." Mock provider identification ensures transparency.

**Implementation:** 
- `MockWeatherProvider.provider_name` returns `"mock"`
- `MockAIProvider.provider_name` returns `"mock"` 
- `WeatherStatusBadge` component shows "Mock" vs "Live" badge
- API responses always include source information

**Alternatives considered:** 
- Mock data that looks like live data - rejected per development principles
- No identification of mock status - rejected per principle 5

---

## D6: Dependency Injection for Provider Selection

**Decision:** Use FastAPI's `Depends` mechanism for provider selection, configured via settings.

**Why:** Clean separation of configuration and implementation. The provider type (mock/live) is set once in the environment and consistently applied throughout the application.

**Implementation:** 
- `WEATHER_PROVIDER` and `AI_PROVIDER` settings in pydantic-settings
- `WeatherProviderFactory.create_provider(settings.WEATHER_PROVIDER)`
- `AIProviderFactory.create_provider(settings.AI_PROVIDER)`

**Alternatives considered:** 
- Hardcoded mock data everywhere - rejected for flexibility
- Command-line provider selection - rejected for operational simplicity
- Runtime provider switching - overengineering for Phase 1

---

## D7: Health Endpoints with Progressive Disclosure

**Decision:** Three tiers of health endpoints:
- `GET /health` - Application health (simple, no deps)
- `GET /api/v1/health` - API health with status
- `GET /api/v1/health/database` - Actual PostgreSQL connectivity check

**Why:** Provides multiple levels of health checking for different audiences. The database health endpoint must return False (not a false success) if the database is disconnected, per the spec.

**Alternatives considered:** 
- Single health endpoint - insufficient for distinguishing app vs database issues
- Only database health - insufficient for application-level monitoring

---

## D8: Initial Alembic Migration Without Model Tables

**Decision:** Create an initial Alembic migration that establishes the infrastructure but does not create application tables yet.

**Why:** The spec says "Prepare architecture for future tables" and "Do not create the entire final agricultural schema prematurely." Phase 1 is about establishing the foundation, not the full schema.

**Implementation:** The migration creates the alembic_version table and establishes Base.metadata, but no application tables are created until Phase 2.

**Alternatives considered:** 
- Full initial migration with all tables - rejected as premature
- No migration - rejected per spec requirement

---

## D9: Environment Variable .env.example Tracked in Git

**Decision:** The .env.example file is tracked in Git with documented placeholders.

**Why:** The spec requires ".env.example remains tracked" and "Update .gitignore to exclude: .env, .env.*". This ensures developers can see the expected variables without exposing real secrets.

**Content:** Placeholder values only, no real passwords or secrets.

**Alternatives considered:** 
- .env.example not tracked - rejected per spec
- Real values in .env.example - rejected for security

---

## D10: Frontend Uses Relative API Paths

**Decision:** The frontend API base URL uses environment variables (VITE_API_BASE_URL) defaulting to localhost.

**Why:** Enables easy switching between development, staging, and production environments without code changes.

**Alternatives considered:** 
- Hardcoded development URL - too inflexible
- Manual proxy configuration - added complexity not needed for Phase 1

---

## D11: No AWS Infrastructure Provisioned in Phase 1

**Decision:** No AWS Cognito, S3, Bedrock, Lambda, or API Gateway infrastructure is provisioned during Phase 1.

**Why:** The spec explicitly states "Do not provision AWS infrastructure during Phase 1." All AWS references are configured via environment variables for future use.

**Alternatives considered:** 
- Provisioning AWS infrastructure - explicitly prohibited
- Mock AWS services - overengineering for Phase 1

---

## D12: Clear Mock Data Labeling

**Decision:** All mock data displays clear "Mock" labels and notes explaining the data is not real.

**Why:** Per spec principles 5 and 8, mock data must be distinguishable from live data, and the LLM must never invent agricultural advice.

**Implementation:** 
- `WeatherStatusBadge` component shows "Mock" or "Live"
- API response `source` field
- UI notes like "Weather data not yet available - using mock placeholder"
- Risk assessment notes like "Validated risk assessment is not yet available"