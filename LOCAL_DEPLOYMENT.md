# Local Deployment Guide

This guide will help you set up the Local Democracy Platform on your local machine for development and testing.

## Prerequisites

### Required Software

1. **Docker Desktop** (Windows/Mac) or **Docker Engine + Docker Compose** (Linux)
   - Windows: [Download Docker Desktop](https://www.docker.com/products/docker-desktop)
   - Mac: [Download Docker Desktop](https://www.docker.com/products/docker-desktop)
   - Linux: Install Docker Engine and Docker Compose via your package manager

2. **Git**
   - Windows: [Download Git](https://git-scm.com/download/win)
   - Mac: `brew install git` or use Xcode Command Line Tools
   - Linux: `sudo apt-get install git` (Debian/Ubuntu) or equivalent

3. **Node.js 18+** (optional, for local frontend development without Docker)
   - [Download Node.js](https://nodejs.org/)

4. **Python 3.11+** (optional, for local backend development without Docker)
   - [Download Python](https://www.python.org/downloads/)

### System Requirements

- **RAM**: Minimum 8GB (16GB recommended)
- **Disk Space**: At least 5GB free
- **OS**: Windows 10/11, macOS 11+, or modern Linux distribution

## Step-by-Step Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd local_democracy
```

### 2. Configure Environment Variables

#### Backend Configuration

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` with your settings:

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@db:5432/local_democracy
DATABASE_TEST_URL=postgresql://postgres:postgres@db:5432/local_democracy_test

# Security
SECRET_KEY=your-secret-key-change-this-in-production-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# GOV.UK One Login (Integration Environment)
GOVUK_CLIENT_ID=your_client_id_from_govuk_one_login
GOVUK_CLIENT_SECRET=your_client_secret
GOVUK_ISSUER=https://oidc.integration.account.gov.uk/
GOVUK_REDIRECT_URI=http://localhost:8000/auth/callback
GOVUK_SCOPES=openid email phone address

# Postcode Lookup
# For local development, we use the free postcodes.io API
# In production, use your own ONSPD dataset or OS Places API
POSTCODE_API_URL=https://api.postcodes.io

# CORS (allow frontend origins)
CORS_ORIGINS=http://localhost:3000,http://localhost:3001

# Logging
LOG_LEVEL=INFO
```

**Important**: To get GOV.UK One Login credentials:
1. Visit [GOV.UK One Login Integration Environment](https://docs.sign-in.service.gov.uk/)
2. Register your service
3. Obtain your `CLIENT_ID` and `CLIENT_SECRET`
4. For local testing, you can use the GOV.UK One Login Simulator (see below)

#### Frontend Configuration

```bash
cd ../frontend
cp .env.example .env
```

Edit `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=Local Democracy Platform
```

#### Admin Portal Configuration

```bash
cd ../admin-portal
cp .env.example .env
```

Edit `admin-portal/.env`:

```env
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=Council Admin Portal
```

### 3. Start the Services

From the project root:

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Backend API (port 8000)
- Frontend citizen app (port 3000)
- Admin portal (port 3001)
- Redis cache (port 6379)

**First-time startup**: The initial build may take 5-10 minutes as Docker downloads base images and installs dependencies.

### 4. Verify Services are Running

```bash
docker-compose ps
```

You should see all services with status "Up":

```
NAME                    STATUS
local_democracy_db      Up
local_democracy_backend Up
local_democracy_frontend Up
local_democracy_admin   Up
local_democracy_redis   Up
```

### 5. Run Database Migrations

```bash
docker-compose exec backend alembic upgrade head
```

This creates all necessary database tables.

### 6. Seed Initial Data (Optional)

Load sample councils and test data:

```bash
docker-compose exec backend python -m app.scripts.seed_data
```

This creates:
- Sample councils (Wirral, Sefton, Liverpool, Manchester)
- Test admin users
- Sample vote cards

### 7. Access the Applications

- **Citizen Voting App**: [http://localhost:3000](http://localhost:3000)
- **Council Admin Portal**: [http://localhost:3001](http://localhost:3001)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **API Alternative Docs**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## Using the GOV.UK One Login Simulator

For local development without real GOV.UK credentials, use the simulator:

### Option 1: Use the Official Simulator

```bash
# Clone the GOV.UK One Login examples
git clone https://github.com/govuk-one-login/onboarding-examples.git
cd onboarding-examples/clients/nodejs

# Start the simulator
docker-compose up
```

The simulator runs on `http://localhost:3000` and provides a mock OIDC provider.

Update your `backend/.env`:

```env
GOVUK_ISSUER=http://localhost:3000/
GOVUK_CLIENT_ID=test-client
GOVUK_CLIENT_SECRET=test-secret
```

### Option 2: Mock Authentication (Development Only)

For rapid local testing, the backend includes a mock auth mode:

In `backend/.env`:

```env
MOCK_AUTH_ENABLED=true
MOCK_AUTH_USER_SUB=test-user-123
MOCK_AUTH_POSTCODE=CH46 1AA
```

**Warning**: Never enable mock auth in production!

## Development Workflow

### Making Code Changes

#### Backend Changes

The backend uses volume mounts, so changes are reflected immediately with hot-reload:

1. Edit files in `backend/app/`
2. Save the file
3. FastAPI automatically reloads
4. Check logs: `docker-compose logs -f backend`

#### Frontend Changes

Frontend also uses hot-reload:

1. Edit files in `frontend/src/` or `admin-portal/src/`
2. Save the file
3. Vite automatically rebuilds
4. Browser refreshes automatically
5. Check logs: `docker-compose logs -f frontend`

### Running Tests

#### Backend Tests

```bash
# Run all tests
docker-compose exec backend pytest

# Run with coverage
docker-compose exec backend pytest --cov=app --cov-report=html

# Run specific test file
docker-compose exec backend pytest tests/test_auth.py

# Run with verbose output
docker-compose exec backend pytest -v
```

#### Frontend Tests

```bash
# Citizen app tests
docker-compose exec frontend npm test

# Admin portal tests
docker-compose exec admin npm test

# Run with coverage
docker-compose exec frontend npm test -- --coverage
```

### Database Management

#### Create a New Migration

After modifying models in `backend/app/models/`:

```bash
docker-compose exec backend alembic revision --autogenerate -m "Add new field to vote_cards"
```

Review the generated migration in `backend/alembic/versions/` before applying.

#### Apply Migrations

```bash
docker-compose exec backend alembic upgrade head
```

#### Rollback Migration

```bash
# Rollback one migration
docker-compose exec backend alembic downgrade -1

# Rollback to specific version
docker-compose exec backend alembic downgrade <revision_id>
```

#### Access Database Directly

```bash
docker-compose exec db psql -U postgres -d local_democracy
```

Useful SQL commands:

```sql
-- List all tables
\dt

-- Describe a table
\d vote_cards

-- View councils
SELECT * FROM councils;

-- View users
SELECT id, email, council_id, role FROM users;

-- Exit
\q
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100 backend
```

## Troubleshooting

### Port Already in Use

If you see "port is already allocated":

```bash
# Find what's using the port (example for port 8000)
# Windows
netstat -ano | findstr :8000

# Mac/Linux
lsof -i :8000

# Kill the process or change the port in docker-compose.yml
```

### Database Connection Errors

```bash
# Restart the database
docker-compose restart db

# Check database logs
docker-compose logs db

# Recreate the database container
docker-compose down
docker-compose up -d db
```

### Frontend Won't Load

```bash
# Rebuild frontend container
docker-compose build frontend
docker-compose up -d frontend

# Check for errors
docker-compose logs frontend
```

### Backend API Errors

```bash
# Check backend logs
docker-compose logs backend

# Restart backend
docker-compose restart backend

# Rebuild if dependencies changed
docker-compose build backend
docker-compose up -d backend
```

### Clear Everything and Start Fresh

```bash
# Stop all containers
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Rebuild and restart
docker-compose up -d --build
```

## Testing the Authentication Flow

### With Real GOV.UK One Login

1. Register your service at [GOV.UK One Login](https://docs.sign-in.service.gov.uk/)
2. Add your credentials to `backend/.env`
3. Visit `http://localhost:3000`
4. Click "Sign in with GOV.UK One Login"
5. Complete the authentication flow
6. You'll be redirected back with your council assigned

### With Mock Authentication

1. Enable mock auth in `backend/.env`
2. Visit `http://localhost:3000`
3. Click "Sign in" (bypasses real auth)
4. You'll be logged in as the mock user with the specified postcode

## Testing Council Isolation

1. Create two test users with different postcodes:
   - User A: Postcode `CH46 1AA` (Wirral)
   - User B: Postcode `L20 1AA` (Sefton)

2. Log in as User A:
   - Should see only Wirral vote cards
   - Cannot access Sefton endpoints

3. Log in as User B:
   - Should see only Sefton vote cards
   - Cannot access Wirral endpoints

4. Check audit logs:
   ```bash
   docker-compose exec db psql -U postgres -d local_democracy -c "SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 10;"
   ```

## Performance Testing

### Load Testing with Locust

```bash
# Install locust
pip install locust

# Run load test
cd backend/tests
locust -f load_test.py --host=http://localhost:8000
```

Visit `http://localhost:8089` to configure and run the load test.

## Next Steps

Once you have the platform running locally:

1. **Explore the API**: Visit `http://localhost:8000/docs` for interactive API documentation
2. **Create a Vote**: Log into the admin portal and create your first vote card
3. **Cast a Vote**: Use the citizen app to vote on the issue
4. **View Analytics**: Check the admin dashboard for participation metrics
5. **Review Code**: Familiarize yourself with the codebase structure
6. **Run Tests**: Ensure all tests pass before making changes

## Getting Help

If you encounter issues:

1. Check the logs: `docker-compose logs -f`
2. Verify environment variables are set correctly
3. Ensure Docker has enough resources (Settings → Resources)
4. Review the [Troubleshooting](#troubleshooting) section above
5. Open an issue on GitHub with:
   - Error messages
   - Docker logs
   - Steps to reproduce

## Development Tips

- **Use Docker Compose profiles** for running only specific services
- **Enable debug logging** in development: `LOG_LEVEL=DEBUG`
- **Use the API docs** at `/docs` for testing endpoints
- **Install pre-commit hooks** to catch issues early
- **Keep dependencies updated** regularly
- **Write tests** for all new features
- **Follow UK English** in all user-facing text

---

**Ready to contribute?** Check out the main [README.md](./README.md) for architecture details and contribution guidelines.
