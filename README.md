# Local Democracy Platform

A multi-tenant direct democracy voting platform enabling UK citizens to vote on local council matters using GOV.UK Digital ID for authentication.

## Overview

This platform allows local councils to create voting matters (spending plans, consultations, etc.) and enables verified citizens to cast votes on issues relevant to their council area. Each council gets a branded instance whilst sharing a common backend infrastructure.

### Key Features

- **GOV.UK One Login Integration**: Secure authentication using the government's digital identity service
- **Electoral Register Matching**: Strict address verification to ensure users only access their council's content
- **Multi-tenant Architecture**: Single codebase supporting multiple councils with custom branding
- **Council Admin Portal**: Dashboard for council staff to create votes and view analytics
- **Citizen Voting Interface**: Clean, accessible UI for viewing and voting on local matters
- **Audit Trail**: Complete logging of all voting actions for transparency and compliance

## Architecture

### Frontend (TypeScript/React)
- **Citizen App**: Public-facing voting interface
- **Admin Portal**: Council staff dashboard
- Modern React with TypeScript, Material-UI components
- Progressive Web App (PWA) ready

### Backend (Python/FastAPI)
- RESTful API with FastAPI
- OAuth2/OIDC integration with GOV.UK One Login
- Address verification via ONS Postcode Directory
- PostgreSQL database with strict council isolation

### Infrastructure
- Docker Compose for local development
- PostgreSQL database
- Redis for caching (optional)
- AWS-ready architecture (deployment guide separate)

## Technology Stack

- **Frontend**: React 18, TypeScript, Material-UI, Vite
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Alembic
- **Database**: PostgreSQL 15
- **Authentication**: GOV.UK One Login (OIDC)
- **Containerisation**: Docker & Docker Compose

## Quick Start

See [LOCAL_DEPLOYMENT.md](./LOCAL_DEPLOYMENT.md) for detailed setup instructions.

```bash
# 1. Start database (Docker)
docker-compose up -d

# 2. Set up backend (Python)
cd backend
pip install -r requirements.txt --break-system-packages  # For Ubuntu/Debian
cp .env.example .env
mkdir -p alembic/versions
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
# Seed councils (required for mock auth)
python -c "from app.core.database import SessionLocal; from app.models.council import Council; db = SessionLocal(); db.add(Council(id='E08000015', name='Wirral', display_name='Wirral Council', primary_colour='#1d70b8')); db.commit()"
uvicorn app.main:app --reload

# 3. Set up frontend (new terminal)
cd frontend
npm install
cp .env.example .env
npm run dev

# 4. Set up admin portal (new terminal)
cd admin-portal
npm install
cp .env.example .env
npm run dev

# Access the applications:
# Citizen app: http://localhost:3000
# Admin portal: http://localhost:3001
# API docs: http://localhost:8000/docs
```

## Project Structure

```
local_democracy/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Configuration & security
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── main.py         # Application entry point
│   ├── alembic/            # Database migrations
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile
├── frontend/               # Citizen voting app
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API clients
│   │   ├── hooks/          # Custom React hooks
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── admin-portal/           # Council admin dashboard
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml      # Local development setup
├── LOCAL_DEPLOYMENT.md     # Detailed setup guide
└── README.md              # This file
```

## Security & Compliance

- **GDPR Compliant**: Minimal data storage, encryption at rest and in transit
- **Electoral Register Matching**: Strict address verification prevents cross-council access
- **Audit Logging**: Immutable audit trail of all voting actions
- **HTTPS Only**: All communications encrypted
- **WCAG 2.1 AA**: Accessible to all citizens

## Council Isolation Model

The platform enforces strict separation between councils:

1. **Address Verification**: User's postcode from Digital ID is matched against ONS Postcode Directory
2. **Council Assignment**: Each user is assigned exactly one council based on verified address
3. **Session Enforcement**: All API requests filtered by user's council_id
4. **Admin Scoping**: Council staff can only access their own council's data
5. **Audit Trail**: All council assignments and access attempts logged

## Development

### Prerequisites
- Docker Desktop (Windows/Mac) or Docker Engine + Docker Compose (Linux)
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)
- Git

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

### Database Migrations

```bash
# From backend/ directory:

# Create a new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Documentation

- [Local Deployment Guide](./LOCAL_DEPLOYMENT.md) - Local setup with mock authentication
- [Production Deployment Guide](./DEPLOYMENT_WITH_GOVUK_ONE_LOGIN.md) - Deploy with real GOV.UK One Login
- [Project Summary](./PROJECT_SUMMARY.md) - Complete feature list and architecture
- [API Documentation](http://localhost:8000/docs) - Interactive API docs (when running)

## Contributing

This is a prototype for UK local democracy. Contributions welcome following these principles:

1. **Security First**: All changes must maintain strict council isolation
2. **Accessibility**: WCAG 2.1 AA compliance mandatory
3. **Testing**: All features must include tests
4. **Documentation**: Update docs with any changes

## Licence

[To be determined - likely Open Government Licence or similar]

## Support

For issues or questions:
- Open an issue on GitHub
- Contact: [To be determined]

## Roadmap

- [ ] Phase 1: Core voting functionality (current)
- [ ] Phase 2: SMS notifications for new votes
- [ ] Phase 3: GOV.UK Wallet integration for Digital ID credentials
- [ ] Phase 4: Advanced analytics and reporting
- [ ] Phase 5: Mobile native apps (iOS/Android)
- [ ] Phase 6: Integration with council case management systems

---

**Note**: This platform is designed to work with the UK Government's Digital ID scheme announced in 2025. It requires integration with GOV.UK One Login and will support GOV.UK Wallet credentials when available.
