# FrostResponse

## What is FrostResponse?

FrostResponse is a crop-specific agricultural decision-support platform designed initially for mustard (sarson) farmers in Rajasthan, India. Its purpose is to help farmers understand cold-wave and frost risks and receive evidence-backed agricultural actions.

### Current Pilot Geography
- **Country:** India
- **State:** Rajasthan
- **District:** Bharatpur
- **Crop:** Mustard

### Platform Principles
The application is designed around reliable evidence, traceability, transparent uncertainty, and deterministic risk assessment. It is NOT an unrestricted agricultural chatbot.

## Current Phase 1 Scope

Phase 1 establishes the foundation for the FrostResponse platform without pretending that agricultural intelligence is already available. Current objectives include:

1. **Repository structure** - Clean monorepo setup with frontend and backend
2. **Backend foundation** - FastAPI application with configuration, database, and health endpoints
3. **Frontend foundation** - React + TypeScript + Vite setup with Tailwind CSS v4
4. **Database integration** - PostgreSQL connectivity via SQLAlchemy 2.0 and Alembic migration infrastructure
5. **Provider abstractions** - Clean interfaces for weather and AI providers with mock implementations
6. **Automated tests** - Backend and frontend verification tests
7. **Documentation** - Comprehensive README, architecture, development setup, and decisions docs

### What is NOT Included (Phase 1)
- Verified agricultural datasets or validated mustard frost-risk thresholds
- Live IMD API credentials or actual weather data
- AWS Bedrock or LLM configuration
- Crop damage estimates or scientific references
- AI-assisted explanations or farmer notifications
- Real risk predictions or treatment recommendations

## Technology Stack

### Frontend
- React 19
- TypeScript
- Vite 8
- Tailwind CSS v4
- React Router DOM
- Axios
- Lucide React

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy 2.0
- Alembic
- Pydantic v2
- pydantic-settings
- PostgreSQL 16
- psycopg 3

### Testing
- Pytest
- HTTPX
- TypeScript compiler
- Frontend production build

### Future Infrastructure (planned)
- AWS Cognito (authentication)
- AWS S3 (file storage)
- AWS Bedrock (LLM explanations)
- AWS Lambda (serverless functions)
- API Gateway (API management)
- SNS (farmer notifications)
- IMD weather API

## Repository Structure

```
frostresponse/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── .env (local, not tracked)
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── db/
│   │   │   └── session.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── risk_engine/
│   │   ├── evidence/
│   │   └── main.py
│   ├── tests/
│   ├── alembic/
│   │   ├── versions/
│   │   └── env.py
│   ├── alembic.ini
│   └── requirements.txt
│
├── docs/
│   ├── architecture.md
│   ├── development_setup.md
│   ├── phase1_completion_report.md
│   └── decisions.md
│
├── data/
│   ├── sample/
│   └── reference/
│
├── .env.example  (tracked, placeholders only)
├── .gitignore    (tracked)
├── README.md
└── .github/
    └── workflows/
```

## Local Setup

### Prerequisites
- macOS Monterie or later
- Node.js 22.24.0
- npm 10.9.9
- Python 3.12
- Docker (with PostgreSQL 16 container)

### PostgreSQL Setup
The PostgreSQL container is already running:
- Container: frostresponse-db
- Database: frostresponse
- User: frostadmin
- Password: local_dev_password
- Port: 5432

### Backend Setup

1. Install Python dependencies:
   ```bash
   cd backend
   pip3 install -r requirements.txt
   ```

2. Start the FastAPI server:
   ```bash
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. The backend will be available at http://localhost:8000

### Frontend Setup

1. Install npm dependencies:
   ```bash
   cd frontend
   npm install
   ```

2. Start the Vite development server:
   ```bash
   cd frontend
   npm run dev
   ```

3. The frontend will be available at http://localhost:5173

### Environment Variables

The following environment variables are configured:

| Variable | Default | Description |
|---|---|---|
| `APP_ENV` | `development` | Application environment (development/production/staging) |
| `DATABASE_URL` | `postgresql://frostadmin:local_dev_password@localhost:5432/frostresponse` | PostgreSQL connection string |
| `FRONTEND_ORIGIN` | `http://localhost:5173` | Frontend origin for CORS |
| `WEATHER_PROVIDER` | `mock` | Weather provider type (mock/live) |
| `AI_PROVIDER` | `mock` | AI explanation provider type (mock/live) |
| `AWS_REGION` | `us-east-1` | AWS region for future infrastructure |

A `.env.example` file is tracked in the repository with placeholder values. A local `.env` file can be created to override these defaults. **Never commit a `.env` file with real credentials.**

### Running Tests

#### Backend Tests
```bash
cd backend
PYTHONPATH=/Users/admin/frostresponse/backend python3 -m pytest tests/
```

#### Frontend Verification
```bash
cd frontend
npm run typecheck    # TypeScript compilation check
npm run build        # Production build
```

### Current Limitations

1. **No validated agricultural thresholds** - Frost-risk thresholds are not yet validated for mustard crops
2. **Mock weather data** - Weather readings are placeholder/mock data, not live IMD data
3. **Mock AI explanations** - AI-generated advisories are placeholders, not real LLM output
4. **No real risk predictions** - The risk engine is not yet implemented with deterministic agricultural rules
5. **No IMD API integration** - Live weather data from India Meteorological Department is not yet connected
6. **No Bedrock/LLM integration** - AI explanation layer is not yet connected to AWS Bedrock
7. ** Pilot geography only** - The platform is configured for Rajasthan/Bharatpur mustard pilot only

### Future Development Phases

- **Phase 2:** IMD weather API integration, deterministic risk engine with agricultural rules, AI explanation layer with Bedrock
- **Phase 3:** Farmer notification system via SNS, Cognito authentication, S3 storage for data persistence
- **Phase 4:** Multi-crop support, historical weather analysis, farmer feedback loop, advisory evidence tracking

## Architecture Overview

### Frontend Architecture
The frontend is a React + TypeScript application using Vite as the build tool and Tailwind CSS v4 for styling. Key components:

- **App.tsx** - Main application component with React Router setup and page routing
- **FrostLayout** - Consistent layout with navigation bar and footer
- **DashboardPage** - Main dashboard showing weather data and risk assessment
- **WeatherPage** - Weather monitoring section
- **RiskPage** - Risk assessment section showing mock status
- **AdvisoryPage** - Advisory and evidence section
- **WeatherStatusBadge** - Badge indicating if weather data is mock or live
- **EmptyState** - Generic empty state component

Data flows through an API client (Axios-configured) that communicates with the FastAPI backend. All mock data clearly identifies itself as such.

### Backend Architecture
The backend is a FastAPI application with the following structure:

- **main.py** - Application factory with router inclusion and middleware
- **core/config.py** - pydantic-settings configuration with environment variables
- **db/session.py** - SQLAlchemy 2.0 engine, session management, health checks
- **providers/weather.py** - Weather provider ABC and MockWeatherProvider
- **providers/ai.py** - AI explanation provider ABC and MockAIProvider
- **api/routes/health.py** - Health endpoint definitions
- **alembic/** - Database migration infrastructure

The application uses dependency injection via FastAPI's `Depends` for provider selection. Mock providers always identify themselves as such.

### Database Architecture
PostgreSQL 16 is used via Docker with SQLAlchemy 2.0 ORM. Alembic manages database migrations. The initial migration establishes the foundation schema. Future migrations will add tables for farmers, fields, weather records, risk rules, risk assessments, knowledge documents, and more.

### Provider Abstraction
Clean abstract base classes define the interface for external providers:
- `WeatherProviderABC` - Interface for weather data providers
- `AIExplanationProviderABC` - Interface for AI explanation providers
- `WeatherProviderFactory` - Factory for creating weather provider instances
- `AIProviderFactory` - Factory for creating AI provider instances

Mock implementations identify themselves as such and are used for development and testing until live providers are integrated.

### Evidence-based Risk Engine (Future)
The risk engine will be deterministic and independently testable. It will:
- Use validated frost-risk thresholds for mustard crops
- Combine weather data, crop stage information, and field data
- Produce risk scores with clear traceability to rule versions
- Store historical assessment inputs and rule versions
- Never have the LLM independently determine risk scores or invent advice

### AI Explanation Layer (Future)
The AI explanation layer will:
- Use AWS Bedrock or similar LLM service
- Generate explanations that are traceable to documented research
- Never independently determine risk scores or invent agricultural advice
- Always identify itself and its limitations
- Provide explanations grounded in evidenced-based research

### Data Provenance and Uncertainty Principles

1. **Mock data must identify itself** - No mock data may silently appear as live data
2. **Uncertainty must be transparent** - All placeholders and mock data have clear labels
3. **Rule versions must be stored** - Historical assessment inputs and rule versions are preserved
4. **LLM cannot invent risk scores** - The LLM never independently determines risk scores or invents agricultural advice
5. **All advisories are traceable** - Eventually, all advisories will be traceable to documented research and rule versions
<tool_call>