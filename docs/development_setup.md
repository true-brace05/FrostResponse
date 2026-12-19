# FrostResponse Development Setup

## macOS Intel Environment Setup

This guide covers the setup for the macOS Intel (x86_64) environment as used by the developer.

### System Requirements
- macOS Monterey or later
- Python 3.12
- Node.js 22.24.0
- npm 10.9.9
- Docker Desktop

### 1. PostgreSQL Setup (Docker)

The PostgreSQL database is containerized and already configured:

```bash
# Start the PostgreSQL container (if not already running)
docker start frostresponse-db

# Or check status
docker ps -a | grep frostresponse-db

# The container maps port 5432 locally
# Database: frostresponse
# User: frostadmin
# Password: local_dev_password
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd frostresponse/backend

# Install Python dependencies
pip3 install -r requirements.txt

# Verify PostgreSQL connectivity
python3 -c "
import psycopg
conn = psycopg.connect('host=localhost dbname=frostresponse user=frostadmin password=local_dev_password')
cur = conn.cursor()
cur.execute('SELECT 1')
print('Database connectivity: OK')
conn.close()
"
```

### 3. Backend Environment Configuration

The backend uses pydantic-settings with a `.env.example` file for configuration. A local `.env` file can be created:

```bash
# Copy the example and adjust as needed
cp .env.example .env

# The .env file is NOT tracked in Git (see .gitignore)
# Real credentials should never be committed
```

### 4. Running the Backend

```bash
# Start the FastAPI development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at:
- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health
- API v1 health: http://localhost:8000/api/v1/health
- API v1 database health: http://localhost:8000/api/v1/health/database

### 5. Alembic Migration Management

```bash
# Check current migration version
cd frostresponse/backend
PYTHONPATH=/Users/admin/frostresponse/backend python3 -m alembic -c alembic.ini current

# Create a new migration
PYTHONPATH=/Users/admin/frostresponse/backend python3 -m alembic -c alembic.ini revision -m "descriptive message"

# Run migrations to upgrade database
PYTHONPATH=/Users/admin/frostresponse/backend python3 -m alembic -c alembic.ini upgrade head

# Create autogeneration migration (when models are defined)
PYTHONPATH=/Users/admin/frostresponse/backend python3 -m alembic -c alembic.ini revision --autogenerate -m "descriptive message"
```

### 6. Frontend Setup

```bash
# Navigate to frontend directory
cd frostresponse/frontend

# Install npm dependencies
npm install

# Start the Vite development server
npm run dev
```

The frontend will be available at http://localhost:5173

### 7. Environment Variables

The following environment variables can be configured:

| Variable | Description |
|---|---|
| `VITE_API_BASE_URL` | Backend API base URL (default: http://localhost:8000/api/v1) |
| `VITE_APP_NAME` | Application name (default: FrostResponse) |
| `VITE_APP_ENV` | Application environment (default: development) |

These are set in the frontend `.env` file (local, not tracked).

### 9. Running Tests

#### Backend Tests
```bash
cd frostresponse/backend
PYTHONPATH=/Users/admin/frostresponse/backend python3 -m pytest tests/
```

#### Frontend Verification
```bash
cd frostresponse/frontend
npm run typecheck    # TypeScript compilation check
npm run build        # Production build verification
```

### 10. Verify Everything Works

```bash
# Check the backend is running
curl http://localhost:8000/health
# Expected: {"status":"healthy","database":"connected","env":"development"}

# Check the API v1 health
curl http://localhost:8000/api/v1/health
# Expected: {"status":"healthy","message":"FrostResponse API is running"}

# Check API v1 database health
curl http://localhost:8000/api/v1/health/database
# Expected: {"status":"healthy","database":"connected"}

# Check provider routes
curl http://localhost:8000/api/v1/weather/provider
# Expected: {"provider":"mock"}

curl http://localhost:8000/api/v1/weather/current
# Expected: mock weather data

curl http://localhost:8000/api/v1/ai/provider
# Expected: {"provider":"mock"}

# Check frontend build
cd frostresponse/frontend
npm run build
```