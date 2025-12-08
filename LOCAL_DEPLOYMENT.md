# Local Deployment Guide

Complete guide for running the Local Democracy Platform locally on your machine.

**Architecture**: Only the database (PostgreSQL) and Redis run in Docker containers. The backend (FastAPI) and frontends (React) run directly on your host machine.

> **Note**: This guide uses mock authentication for local testing. For production deployment with real GOV.UK One Login, see [DEPLOYMENT_WITH_GOVUK_ONE_LOGIN.md](./DEPLOYMENT_WITH_GOVUK_ONE_LOGIN.md).

## Prerequisites

### Required Software

1. **Docker Desktop** (Windows/Mac) or **Docker Engine + Docker Compose** (Linux)
   - Windows: [Download Docker Desktop](https://www.docker.com/products/docker-desktop)
   - Mac: [Download Docker Desktop](https://www.docker.com/products/docker-desktop)
   - Linux: Install Docker Engine and Docker Compose via your package manager
   - **Purpose**: Runs PostgreSQL and Redis containers only

2. **Python 3.11+**
   - Windows: [Download Python](https://www.python.org/downloads/)
   - Mac: `brew install python@3.11`
   - Linux: `sudo apt-get install python3.11 python3-pip`
   - **Purpose**: Runs the FastAPI backend

3. **Node.js 18+**
   - [Download Node.js](https://nodejs.org/)
   - **Purpose**: Runs the React frontends (citizen app + admin portal)

4. **Git**
   - Windows: [Download Git](https://git-scm.com/download/win)
   - Mac: `brew install git` or use Xcode Command Line Tools
   - Linux: `sudo apt-get install git`

### System Requirements

- **RAM**: Minimum 8GB (16GB recommended)
- **Disk Space**: At least 2GB free
- **OS**: Windows 10/11, macOS 11+, or modern Linux distribution

## Step-by-Step Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd local_democracy
```

### 2. Start Database & Redis (Docker)

```bash
# Start PostgreSQL and Redis containers
docker-compose up -d

# Verify they're running
docker-compose ps
```

You should see:
```
NAME                        STATUS
local_democracy_db          Up (healthy)
local_democracy_redis       Up (healthy)
```

### 3. Set Up Backend (Python/FastAPI)

#### Install Python Dependencies

```bash
cd backend

# Install dependencies directly
# Note: Ubuntu/Debian requires --break-system-packages flag
pip install -r requirements.txt --break-system-packages
```

#### Configure Backend Environment

```bash
cp .env.example .env
```

Edit `backend/.env`:

```env
# Database (connects to Docker container on localhost)
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/local_democracy
DATABASE_TEST_URL=postgresql://postgres:postgres@localhost:5432/local_democracy_test

# Redis (connects to Docker container on localhost)
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=dev-secret-key-change-in-production-min-32-chars
SESSION_SECRET_KEY=dev-session-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Mock Authentication (LOCAL DEVELOPMENT ONLY)
MOCK_AUTH_ENABLED=true
MOCK_AUTH_USER_SUB=test-user-123
MOCK_AUTH_EMAIL=test@example.com
MOCK_AUTH_POSTCODE=CH46 1AA
MOCK_AUTH_COUNCIL_ID=E08000015

# GOV.UK One Login (not used with mock auth)
GOVUK_CLIENT_ID=not-used-with-mock-auth
GOVUK_CLIENT_SECRET=not-used-with-mock-auth
GOVUK_ISSUER=https://oidc.integration.account.gov.uk/
GOVUK_REDIRECT_URI=http://localhost:8000/auth/callback
GOVUK_SCOPES=openid email phone address

# Postcode Lookup (not called when mock auth is enabled)
POSTCODE_API_URL=https://api.postcodes.io

# CORS (allow frontend origins - must be JSON arrays)
CORS_ORIGINS=["http://localhost:3000","http://localhost:3001"]

# Logging
LOG_LEVEL=INFO
```

**Important**: With `MOCK_AUTH_ENABLED=true`, you don't need any external services. The mock user will be automatically logged in. No GOV.UK One Login credentials required.

#### Run Database Migrations

```bash
# Still in backend/ directory

# Create migrations directory if it doesn't exist
mkdir -p alembic/versions

# Generate initial migration
alembic revision --autogenerate -m "Initial schema"

# Apply migrations
alembic upgrade head
```

#### Seed Sample Data

Create sample councils:

```bash
python -c "
from app.core.database import SessionLocal
from app.models.council import Council

db = SessionLocal()

councils = [
    Council(id='E08000015', name='Wirral', display_name='Wirral Council', primary_colour='#1d70b8'),
    Council(id='E08000014', name='Sefton', display_name='Sefton Council', primary_colour='#00703c'),
    Council(id='E08000012', name='Liverpool', display_name='Liverpool City Council', primary_colour='#912b88'),
]

for council in councils:
    existing = db.query(Council).filter(Council.id == council.id).first()
    if not existing:
        db.add(council)

db.commit()
print('Sample councils created!')
"
```

#### Start the Backend Server

```bash
# Still in backend/ directory
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Leave this terminal running.** The backend is now live at http://localhost:8000

Test it: http://localhost:8000/docs

### 4. Set Up Frontend (React/Vite) - Citizen App

Open a **new terminal** (keep backend running):

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
```

Edit `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=Local Democracy Platform
```

#### Start the Frontend Dev Server

```bash
npm run dev
```

You should see:
```
VITE v5.0.8  ready in 500 ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
```

**Leave this terminal running.** The citizen app is now live at http://localhost:3000

### 5. Set Up Admin Portal (React/Vite)

Open **another new terminal** (keep backend and frontend running):

```bash
cd admin-portal

# Install dependencies
npm install

# Configure environment
cp .env.example .env
```

Edit `admin-portal/.env`:

```env
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=Local Democracy Admin Portal
```

#### Start the Admin Portal Dev Server

```bash
npm run dev
```

You should see:
```
VITE v5.0.8  ready in 500 ms

➜  Local:   http://localhost:3001/
➜  Network: use --host to expose
```

**Leave this terminal running.** The admin portal is now live at http://localhost:3001

### 6. Access the Applications

You now have everything running:

- **Database**: Docker container (postgres:5432)
- **Redis**: Docker container (redis:6379)
- **Backend API**: http://localhost:8000 (Python/FastAPI)
- **Citizen App**: http://localhost:3000 (React/Vite)
- **Admin Portal**: http://localhost:3001 (React/Vite)
- **API Docs**: http://localhost:8000/docs (Swagger UI)

## Development Workflow

### Making Code Changes

All services use hot-reload - changes are reflected immediately:

#### Backend Changes

1. Edit files in `backend/app/`
2. Save the file
3. Uvicorn automatically reloads
4. Check terminal for any errors

#### Frontend Changes

1. Edit files in `frontend/src/` or `admin-portal/src/`
2. Save the file
3. Vite automatically rebuilds
4. Browser refreshes automatically

### Running Tests

**Note**: Test files are not yet implemented. Testing frameworks (pytest, vitest) are installed and ready to use.

To add tests, create:
- `backend/tests/` directory for backend tests
- `frontend/src/__tests__/` directory for frontend tests

Once tests exist:
```bash
# Backend tests (from backend/ directory)
pytest

# Frontend tests
cd frontend && npm test
```

### Database Management

#### Create a New Migration

After modifying models in `backend/app/models/`:

```bash
cd backend
alembic revision --autogenerate -m "Add new field to vote_cards"
```

#### Apply Migrations

```bash
alembic upgrade head
```

#### Rollback Migration

```bash
alembic downgrade -1
```

#### View Migration History

```bash
alembic history
```

#### Access Database Directly

```bash
# Connect to PostgreSQL
docker-compose exec db psql -U postgres -d local_democracy

# Run SQL queries
SELECT * FROM councils;
SELECT * FROM users;
```

## How Mock Authentication Works

With `MOCK_AUTH_ENABLED=true`, the backend bypasses all external authentication:

1. No calls to GOV.UK One Login
2. No calls to postcodes.io API
3. User is automatically logged in with the configured postcode and council
4. Perfect for local development - works completely offline

**Warning**: Never enable mock auth in production! For production deployment with real GOV.UK One Login, see [DEPLOYMENT_WITH_GOVUK_ONE_LOGIN.md](./DEPLOYMENT_WITH_GOVUK_ONE_LOGIN.md).

## Testing the Authentication Flow

1. Ensure `MOCK_AUTH_ENABLED=true` in `backend/.env`
2. Visit http://localhost:3000
3. Click "Sign in" 
4. You'll be automatically logged in as the mock user with the specified postcode and council
5. No external services are called - works completely offline

## Testing Council Isolation

To test that users can only see their council's data:

1. Change `MOCK_AUTH_COUNCIL_ID` in `backend/.env` to a different council (e.g., `E08000014` for Sefton)
2. Stop uvicorn (CTRL+C) and restart: `uvicorn app.main:app --reload`
3. Clear your browser cookies
4. Sign in again
5. You should only see vote cards for the new council

Check audit logs:
```bash
docker-compose exec db psql -U postgres -d local_democracy -c "SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 10;"
```

## Troubleshooting

### Backend Won't Start

**Error**: `ModuleNotFoundError: No module named 'fastapi'`
- **Fix**: Install dependencies:
  ```bash
  cd backend
  pip install -r requirements.txt --break-system-packages
  ```

**Error**: `sqlalchemy.exc.OperationalError: could not connect to server`
- **Fix**: Database container not running:
  ```bash
  docker-compose up -d
  docker-compose ps  # Check status
  ```

### Frontend Won't Start

**Error**: `command not found: npm`
- **Fix**: Install Node.js from https://nodejs.org/

**Error**: `EADDRINUSE: address already in use :::3000`
- **Fix**: Port 3000 is already in use. Either:
  - Stop the other process using port 3000
  - Or run on different port: `npm run dev -- --port 3002`

### Database Connection Issues

**Error**: `FATAL: password authentication failed`
- **Fix**: Check `DATABASE_URL` in `backend/.env` matches docker-compose.yml credentials

**Error**: `Connection refused`
- **Fix**: Ensure Docker containers are running:
  ```bash
  docker-compose ps
  docker-compose logs db
  ```

### Clean Restart

If things get messy:

```bash
# Stop all services
# CTRL+C in all terminal windows running uvicorn/npm

# Stop and remove Docker containers
docker-compose down

# Remove database volume (WARNING: deletes all data)
docker-compose down -v

# Start fresh
docker-compose up -d
cd backend && alembic upgrade head
# Then start backend, frontend, admin again
```

## Next Steps

Once you have the platform running locally:

1. **Explore the API**: Visit http://localhost:8000/docs for interactive API documentation
2. **Create a Vote**: Log into the admin portal and create your first vote card
3. **Cast a Vote**: Use the citizen app to vote on the issue
4. **View Analytics**: Check the admin dashboard for participation metrics
5. **Review Code**: Familiarise yourself with the codebase structure
6. **Add Tests**: Create test files for new features you develop

## Getting Help

If you encounter issues:

1. Check the logs:
   - Backend: Look at the uvicorn terminal output
   - Frontend: Look at the npm terminal output
   - Database: `docker-compose logs db`
2. Verify environment variables are set correctly in `.env` files
3. Ensure Docker has enough resources (Settings → Resources)
4. Review the [Troubleshooting](#troubleshooting) section above

## Development Tips

- **Use separate terminals** for backend, frontend, and admin - easier to see logs
- **Enable debug logging** in development: `LOG_LEVEL=DEBUG` in backend/.env
- **Use the API docs** at `/docs` for testing endpoints
- **Keep dependencies updated** regularly
- **Write tests** for all new features
- **Follow British English** in all user-facing text

---

**Ready to contribute?** Check out the main [README.md](./README.md) for architecture details and contribution guidelines.