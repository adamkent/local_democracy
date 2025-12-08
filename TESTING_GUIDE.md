# Testing Guide - Local Democracy Platform

## Complete End-to-End Voting Workflow

This guide walks you through testing the complete voting platform with mock authentication.

## Prerequisites

Ensure all services are running:
- ✅ PostgreSQL & Redis (Docker): `docker-compose up -d`
- ✅ Backend API: `uvicorn app.main:app --reload` (from `backend/`)
- ✅ Citizen Frontend: `npm run dev` (from `frontend/`)
- ✅ Admin Portal: `npm run dev` (from `admin-portal/`)

## Test Workflow

### 1. Admin: Create a Vote

**URL**: http://localhost:3001

1. Open admin portal
2. Click **"Create New Vote"**
3. Fill in the form:
   - **Title**: "Should we build a new community center?"
   - **Description**: "The council is considering building a new community center on Main Street. This would include a gym, library, and meeting rooms."
   - **Start Date**: Set to current time
   - **End Date**: Set to 1 hour from now
   - **Options**: Keep "Yes" and "No" or add custom options
4. Click **"Create Vote"**
5. You should see success message and redirect to dashboard

### 2. Admin: Publish the Vote

1. On the dashboard, you'll see your vote with status **"draft"**
2. Click **"Publish"** button
3. Status should change to **"published"** (green chip)
4. The vote is now live and visible to citizens

### 3. Citizen: View Available Votes

**URL**: http://localhost:3000

1. Open citizen frontend
2. Click **"Sign in with GOV.UK"** (uses mock auth)
3. You'll be redirected to `/dashboard` showing active votes
4. You should see the vote you just created

**Console logs to check:**
```
[HomePage] Redirecting to auth endpoint: http://localhost:8000/auth/mock-login
[VoteCardsPage] Fetching vote cards from: http://localhost:8000/vote-cards
[VoteCardsPage] Received vote cards: [...]
```

### 4. Citizen: Cast a Vote

1. Click **"View & Vote"** on a vote card
2. You'll see the full description and voting options
3. Select an option (e.g., "Yes")
4. Click **"Submit Vote"**
5. You should see: "Your vote has been recorded successfully!"
6. The vote button should now be disabled with "Already Voted"

**Console logs to check:**
```
[VoteDetail] Fetching vote card: <id>
[VoteDetail] Submitting vote: {vote_card_id: "...", option_id: "..."}
[VoteDetail] Vote submitted successfully
```

**Backend logs to check:**
```
INFO: POST /votes/cast
INFO: Vote cast successfully by user <user_id>
```

### 5. Admin: Monitor Participation

1. Return to admin portal (http://localhost:3001)
2. On the dashboard, you should see vote count updated
3. The "Votes: 1" should appear under the vote card

### 6. Test Vote Closing & Results

**Option A: Wait for vote to close naturally**
- Wait until the end time passes
- Refresh the citizen frontend
- Vote status should change to "closed"
- Results should be visible with percentages

**Option B: Manually close via database**
```bash
# From backend/ directory
python -c "
from app.core.database import SessionLocal
from app.models.vote_card import VoteCard
from datetime import datetime

db = SessionLocal()
vote = db.query(VoteCard).first()
vote.end_time = datetime.now()
vote.status = 'closed'
db.commit()
print('Vote closed')
"
```

### 7. Citizen: View Results

1. Go back to vote detail page
2. You should now see:
   - **Results** section instead of voting form
   - Progress bars showing vote distribution
   - Percentages and vote counts
   - Total votes cast

Example display:
```
Results

Yes
45 votes (75.0%)
[████████████████░░░░]

No
15 votes (25.0%)
[█████░░░░░░░░░░░░░░░]

Total votes: 60
```

## Testing Multiple Users

To test with multiple users, you need to simulate different sessions:

### Method 1: Incognito Windows
1. Open regular browser window (User 1)
2. Open incognito window (User 2)
3. Each will get separate sessions
4. Both can vote on the same issue

### Method 2: Different Browsers
1. Chrome (User 1)
2. Firefox (User 2)
3. Edge (User 3)

**Note**: With mock auth, all users are currently the same mock user (`test-user-123`). To test multiple distinct users, you'd need to:
- Modify mock-login to accept a query parameter for different user IDs
- Or manually create users in the database with different `one_login_sub` values

## Common Issues & Fixes

### Issue: "Mock council E08000015 not found"
**Fix**: Seed the council data
```bash
cd backend
python -c "
from app.core.database import SessionLocal
from app.models.council import Council
db = SessionLocal()
db.add(Council(id='E08000015', name='Wirral', display_name='Wirral Council', primary_colour='#1d70b8'))
db.commit()
"
```

### Issue: "You have already voted"
**Fix**: This is correct behavior! Each user can only vote once. To test again:
- Use a different browser/incognito
- Or delete the vote from database:
```bash
python -c "
from app.core.database import SessionLocal
from app.models.ballot import Ballot
db = SessionLocal()
db.query(Ballot).delete()
db.commit()
"
```

### Issue: Vote not appearing in citizen frontend
**Check**:
1. Is the vote **published**? (not draft)
2. Is the start time in the past?
3. Check browser console for API errors
4. Check backend logs for errors

### Issue: "Failed to create vote"
**Check**:
1. Are start/end times filled in?
2. Is end time after start time?
3. Check backend console for validation errors
4. Ensure you're logged in (admin endpoints require auth)

## API Testing (Optional)

You can also test the API directly using the Swagger docs:

**URL**: http://localhost:8000/docs

Key endpoints:
- `POST /admin/vote-cards` - Create vote
- `PUT /admin/vote-cards/{id}/publish` - Publish vote
- `GET /vote-cards` - List votes
- `GET /vote-cards/{id}` - Get vote details
- `POST /votes/cast` - Cast a vote
- `GET /auth/me` - Get current user

## Database Inspection

To inspect the database directly:

```bash
docker-compose exec db psql -U postgres -d local_democracy

# Useful queries:
SELECT * FROM councils;
SELECT * FROM users;
SELECT * FROM vote_cards;
SELECT * FROM vote_options;
SELECT * FROM ballots;

# Count votes per option:
SELECT vo.text, COUNT(b.id) as vote_count
FROM vote_options vo
LEFT JOIN ballots b ON b.option_id = vo.id
GROUP BY vo.id, vo.text;
```

## Success Criteria

✅ **Complete workflow works when:**
1. Admin can create and publish votes
2. Citizens can see published votes
3. Citizens can cast votes
4. System prevents duplicate voting
5. Results display correctly after closing
6. All console logs show successful API calls
7. No errors in browser or backend console

## Next Steps

After confirming the basic workflow works:
1. Test edge cases (voting after close time, invalid options, etc.)
2. Test with multiple concurrent votes
3. Test vote lifecycle (draft → published → closed)
4. Verify data persistence (restart services, data should remain)
5. Test error handling (disconnect backend, check error messages)
