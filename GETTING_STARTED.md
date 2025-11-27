# Getting Started with Local Democracy Platform

## Quick Start (5 Minutes)

### 1. Prerequisites Check
Ensure you have Docker Desktop installed and running:
```bash
docker --version
docker-compose --version
```

### 2. Clone and Configure
```bash
cd /home/adamkent/projects/local_democracy

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
cp admin-portal/.env.example admin-portal/.env
```

### 3. Configure GOV.UK One Login (Optional for Local Testing)

For local development, you can use **mock authentication**:

Edit `backend/.env`:
```env
# Enable mock auth for local testing
MOCK_AUTH_ENABLED=true
MOCK_AUTH_USER_SUB=test-user-123
MOCK_AUTH_POSTCODE=CH46 1AA
MOCK_AUTH_COUNCIL_ID=E08000015
```

**Important**: For production, you must:
1. Register at [GOV.UK One Login](https://docs.sign-in.service.gov.uk/)
2. Get your `CLIENT_ID` and `CLIENT_SECRET`
3. Update `backend/.env` with real credentials
4. Set `MOCK_AUTH_ENABLED=false`

### 4. Start the Platform
```bash
# Start all services
docker-compose up -d

# Watch the logs
docker-compose logs -f
```

Wait for all services to start (2-3 minutes on first run).

### 5. Initialize the Database
```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Seed sample data (optional)
docker-compose exec backend python -c "
from app.core.database import SessionLocal
from app.models.council import Council

db = SessionLocal()

# Create sample councils
councils = [
    Council(id='E08000015', name='Wirral', display_name='Wirral Council', primary_colour='#1d70b8'),
    Council(id='E08000014', name='Sefton', display_name='Sefton Council', primary_colour='#00703c'),
]

for council in councils:
    existing = db.query(Council).filter(Council.id == council.id).first()
    if not existing:
        db.add(council)

db.commit()
print('Sample councils created!')
"
```

### 6. Access the Applications

- **Citizen Voting App**: http://localhost:3000
- **Council Admin Portal**: http://localhost:3001
- **API Documentation**: http://localhost:8000/docs

### 7. Test the Platform

#### With Mock Authentication:
1. Visit http://localhost:3000
2. Click "Sign in with GOV.UK"
3. You'll be redirected to `/auth/mock-login` (only works when `MOCK_AUTH_ENABLED=true`)
4. You'll be logged in as a test user from Wirral

#### With Real GOV.UK One Login:
1. Ensure you've configured real credentials in `backend/.env`
2. Set `MOCK_AUTH_ENABLED=false`
3. Visit http://localhost:3000
4. Click "Sign in with GOV.UK"
5. Complete the GOV.UK One Login flow
6. Your address will be verified and you'll be assigned to your council

## Understanding the Council Isolation Model

### How It Works

1. **User Signs In** → GOV.UK One Login authenticates
2. **Address Retrieved** → From Digital ID credential
3. **Postcode Extracted** → E.g., "CH46 1AA"
4. **Council Resolved** → Via ONS Postcode Directory API
5. **Session Created** → With `council_id` stored
6. **Access Restricted** → All API calls filtered by `council_id`

### Example Flow

```python
# User from Wirral (CH46 1AA)
postcode = "CH46 1AA"
council_id = resolve_council(postcode)  # Returns "E08000015" (Wirral)

# Session stores council_id
session["council_id"] = "E08000015"

# All vote cards filtered
vote_cards = db.query(VoteCard).filter(
    VoteCard.council_id == session["council_id"]
).all()

# User can ONLY see Wirral vote cards
# Cannot access Sefton, Liverpool, etc.
```

### Security Features

- ✅ Address verified via GOV.UK Digital ID
- ✅ Postcode matched to ONS official data
- ✅ Council assignment immutable per session
- ✅ All API endpoints enforce council filtering
- ✅ Audit log tracks all access attempts
- ✅ One vote per user per issue (database constraint)

## Project Structure Overview

```
local_democracy/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── api/               # API endpoints
│   │   │   ├── auth.py        # GOV.UK One Login integration
│   │   │   ├── councils.py    # Council endpoints
│   │   │   ├── vote_cards.py  # Vote card endpoints
│   │   │   ├── votes.py       # Voting endpoints
│   │   │   └── admin.py       # Admin endpoints
│   │   ├── core/              # Configuration
│   │   │   ├── config.py      # Settings
│   │   │   ├── database.py    # Database setup
│   │   │   └── logging_config.py
│   │   ├── models/            # Database models
│   │   │   ├── council.py     # Council model
│   │   │   ├── user.py        # User model
│   │   │   ├── vote_card.py   # Vote card & options
│   │   │   ├── ballot.py      # Ballot (votes cast)
│   │   │   └── audit_log.py   # Audit trail
│   │   ├── services/          # Business logic
│   │   │   └── auth_service.py # Auth & council resolution
│   │   └── main.py            # Application entry point
│   ├── alembic/               # Database migrations
│   ├── requirements.txt       # Python dependencies
│   └── Dockerfile
│
├── frontend/                  # Citizen voting app (React/TS)
│   ├── src/
│   │   ├── components/        # Reusable components
│   │   │   └── Layout.tsx
│   │   ├── pages/             # Page components
│   │   │   ├── HomePage.tsx
│   │   │   ├── VoteCardsPage.tsx
│   │   │   ├── VoteCardDetailPage.tsx
│   │   │   └── AuthSuccessPage.tsx
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── Dockerfile
│
├── admin-portal/              # Council admin dashboard (React/TS)
│   ├── src/
│   │   ├── pages/
│   │   │   ├── DashboardPage.tsx
│   │   │   └── CreateVotePage.tsx
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── Dockerfile
│
├── docker-compose.yml         # Orchestration
├── README.md                  # Project overview
├── LOCAL_DEPLOYMENT.md        # Detailed deployment guide
└── GETTING_STARTED.md         # This file
```

## Common Development Tasks

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Restart a Service
```bash
docker-compose restart backend
```

### Access Database
```bash
docker-compose exec db psql -U postgres -d local_democracy

# Useful queries
SELECT * FROM councils;
SELECT id, email, council_id, role FROM users;
SELECT id, title, council_id, status FROM vote_cards;
```

### Run Backend Tests
```bash
docker-compose exec backend pytest
```

### Create Database Migration
```bash
# After modifying models
docker-compose exec backend alembic revision --autogenerate -m "Add new field"
docker-compose exec backend alembic upgrade head
```

### Stop Everything
```bash
docker-compose down

# Also remove volumes (deletes data)
docker-compose down -v
```

## Next Steps

1. **Read the Architecture**: See [README.md](./README.md) for detailed architecture
2. **Deployment Guide**: See [LOCAL_DEPLOYMENT.md](./LOCAL_DEPLOYMENT.md) for troubleshooting
3. **Create Sample Vote Cards**: Use the admin portal at http://localhost:3001
4. **Test Voting Flow**: Cast votes as a citizen at http://localhost:3000
5. **Review API**: Explore http://localhost:8000/docs

## Troubleshooting

### "Port already in use"
```bash
# Find what's using port 8000
lsof -i :8000

# Change port in docker-compose.yml if needed
```

### "Database connection failed"
```bash
# Restart database
docker-compose restart db

# Check database logs
docker-compose logs db
```

### "Frontend won't load"
```bash
# Rebuild frontend
docker-compose build frontend
docker-compose up -d frontend
```

### TypeScript Errors in IDE
These are expected before running `docker-compose up`. The errors will resolve once Docker installs the npm packages. The code is correct and will work when running in containers.

## Support

- Check [LOCAL_DEPLOYMENT.md](./LOCAL_DEPLOYMENT.md) for detailed troubleshooting
- Review API docs at http://localhost:8000/docs
- Examine logs with `docker-compose logs -f`

---

**Ready to build?** Run `docker-compose up -d` and start developing!
