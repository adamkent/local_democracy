# Deployment with GOV.UK One Login

Guide for deploying the Local Democracy Platform with real GOV.UK One Login authentication (production/integration environments).

> **Note**: For local development with mock authentication, see [LOCAL_DEPLOYMENT.md](./LOCAL_DEPLOYMENT.md).

## Overview

This guide covers:
- Registering with GOV.UK One Login
- Configuring the integration environment
- Testing with real OAuth2/OIDC flow
- Understanding the authentication process
- Preparing for production deployment

## Prerequisites

1. **GOV.UK One Login Account**
   - Register at: https://docs.sign-in.service.gov.uk/
   - Complete the onboarding process
   - Obtain integration environment credentials

2. **Running Local Platform**
   - Follow [LOCAL_DEPLOYMENT.md](./LOCAL_DEPLOYMENT.md) first
   - Ensure all services are running
   - Database migrations completed

## Step 1: Register with GOV.UK One Login

### Integration Environment

1. Visit https://docs.sign-in.service.gov.uk/
2. Click "Get started" or "Register your service"
3. Complete the registration form:
   - Service name: "Local Democracy Platform"
   - Service description: "Direct democracy voting for local councils"
   - Redirect URIs: `http://localhost:8000/auth/callback`
   - Scopes required: `openid`, `email`, `phone`, `address`

4. You'll receive:
   - `CLIENT_ID` - Your application identifier
   - `CLIENT_SECRET` - Your application secret (keep secure!)
   - Integration environment URL: `https://oidc.integration.account.gov.uk/`

### Understanding Scopes

- `openid` - Required for OIDC authentication
- `email` - User's email address
- `phone` - User's phone number (optional)
- `address` - **Critical** - Contains postcode for council resolution

## Step 2: Configure Backend

Edit `backend/.env`:

```env
# Disable mock authentication
MOCK_AUTH_ENABLED=false

# GOV.UK One Login Integration Environment
GOVUK_CLIENT_ID=your_actual_client_id_from_govuk
GOVUK_CLIENT_SECRET=your_actual_client_secret
GOVUK_ISSUER=https://oidc.integration.account.gov.uk/
GOVUK_REDIRECT_URI=http://localhost:8000/auth/callback
GOVUK_SCOPES=openid email phone address

# Postcode API (for council resolution)
POSTCODE_API_URL=https://api.postcodes.io

# Security keys (generate strong random keys)
SECRET_KEY=generate-a-strong-random-key-min-32-chars
SESSION_SECRET_KEY=generate-another-strong-random-key
```

**Generate secure keys:**
```bash
# On Linux/Mac/WSL
openssl rand -hex 32
```

## Step 3: Restart Backend

```bash
cd /home/adamkent/projects/local_democracy
docker-compose restart backend
```

Check logs to ensure no errors:
```bash
docker-compose logs -f backend
```

## Step 4: Test Authentication Flow

### Complete OAuth2 Flow

1. Visit `http://localhost:3000`
2. Click "Sign in with GOV.UK"
3. You'll be redirected to GOV.UK One Login
4. In the integration environment:
   - Create a test account or use existing credentials
   - Complete identity verification (test mode)
   - Provide a test UK address with postcode
5. Grant permissions to the app
6. You'll be redirected back to `http://localhost:3000/auth/success`
7. Your council will be automatically assigned based on your postcode

### What Happens Behind the Scenes

```
1. User clicks "Sign in"
   ↓
2. Backend generates authorisation URL
   GET https://oidc.integration.account.gov.uk/authorize?
       client_id=YOUR_CLIENT_ID&
       redirect_uri=http://localhost:8000/auth/callback&
       response_type=code&
       scope=openid email phone address
   ↓
3. User authenticates with GOV.UK One Login
   ↓
4. GOV.UK redirects back with authorisation code
   GET http://localhost:8000/auth/callback?code=AUTHORIZATION_CODE
   ↓
5. Backend exchanges code for tokens
   POST https://oidc.integration.account.gov.uk/token
   Response: { access_token, id_token, refresh_token }
   ↓
6. Backend verifies ID token (JWT signature)
   ↓
7. Backend calls /userinfo endpoint
   GET https://oidc.integration.account.gov.uk/userinfo
   Response: { sub, email, phone, address: { postal_code: "CH46 1AA" } }
   ↓
8. Backend extracts postcode from address claim
   ↓
9. Backend calls postcodes.io API
   GET https://api.postcodes.io/postcodes/CH46%201AA
   Response: { admin_district: "Wirral", codes: { admin_district: "E08000015" } }
   ↓
10. Backend creates/updates user with council_id
    ↓
11. Backend creates session with council_id
    ↓
12. User redirected to frontend with session cookie
```

## Step 5: Verify Council Assignment

Check the database to see the user was created correctly:

```bash
docker-compose exec db psql -U postgres -d local_democracy -c "SELECT id, email, council_id, postcode FROM users;"
```

You should see your user with:
- Email from GOV.UK One Login
- Council ID resolved from postcode
- Postcode from address claim

## Understanding the Address Claim

### Integration Environment

In the integration environment, the address claim structure is:

```json
{
  "address": {
    "formatted": "123 Test Street\nWirral\nCH46 1AA",
    "street_address": "123 Test Street",
    "locality": "Wirral",
    "postal_code": "CH46 1AA",
    "country": "GB"
  }
}
```

### Production Environment

In production with GOV.UK Wallet and Digital ID:

```json
{
  "address": {
    "formatted": "Verified address from electoral register",
    "postal_code": "Verified postcode",
    "verified": true,
    "verification_method": "electoral_register"
  }
}
```

## Council Resolution Logic

The backend resolves council from postcode:

```python
# 1. Extract postcode from address claim
postcode = user_info["address"]["postal_code"]  # "CH46 1AA"

# 2. Call postcodes.io API
response = requests.get(f"https://api.postcodes.io/postcodes/{postcode}")
data = response.json()

# 3. Extract council code (ONS GSS code)
council_id = data["result"]["codes"]["admin_district"]  # "E08000015"

# 4. Verify council exists in database
council = db.query(Council).filter(Council.id == council_id).first()

# 5. Assign user to council
user.council_id = council_id
```

## Troubleshooting

### "Invalid redirect URI"

Ensure your redirect URI in GOV.UK One Login settings exactly matches:
```
http://localhost:8000/auth/callback
```

No trailing slash, correct port, correct path.

### "Invalid client credentials"

- Check `GOVUK_CLIENT_ID` and `GOVUK_CLIENT_SECRET` are correct
- Ensure no extra spaces or quotes in `.env` file
- Restart backend after changing credentials

### "Address claim missing"

- Ensure you requested the `address` scope
- Check GOV.UK One Login configuration includes address scope
- Verify user completed address verification in test flow

### "Council not found"

- The postcode's council doesn't exist in your database
- Create the council first:
  ```bash
  # From backend/ directory:
  python -c "
  from app.core.database import SessionLocal
  from app.models.council import Council
  db = SessionLocal()
  council = Council(
      id='E08000015',  # ONS code from postcodes.io
      name='Wirral',
      display_name='Wirral Council',
      primary_colour='#1d70b8'
  )
  db.add(council)
  db.commit()
  "
  ```

### "Postcode API error"

- Check internet connection
- Verify `POSTCODE_API_URL=https://api.postcodes.io` in `.env`
- Test manually: `curl https://api.postcodes.io/postcodes/CH461AA`

## Production Deployment Considerations

### 1. HTTPS Required

GOV.UK One Login requires HTTPS in production:
- Obtain SSL certificate
- Configure reverse proxy (nginx, Caddy)
- Update redirect URI to `https://yourdomain.com/auth/callback`

### 2. Production Credentials

- Register for production environment at GOV.UK One Login
- Different `CLIENT_ID` and `CLIENT_SECRET` for production
- Production issuer: `https://oidc.account.gov.uk/` (no "integration")

### 3. Electoral Register Integration

For production, you need verified address data:
- Integrate with GOV.UK Wallet for Digital ID credentials
- Verify addresses against electoral register
- Implement address verification workflow

### 4. Security Hardening

```env
# Production .env
MOCK_AUTH_ENABLED=false  # Critical!
SECRET_KEY=<strong-random-key-64-chars>
SESSION_SECRET_KEY=<different-strong-random-key>
CORS_ORIGINS=https://yourdomain.com
LOG_LEVEL=WARNING
```

### 5. Database

- Use managed PostgreSQL (AWS RDS, Azure Database)
- Enable SSL connections
- Regular backups
- Connection pooling

### 6. Monitoring

- Log all authentication attempts
- Monitor audit_log table
- Alert on failed authentications
- Track council assignment errors

## Testing Checklist

Before going to production:

- [ ] Successfully authenticate with GOV.UK One Login integration environment
- [ ] Verify address claim is received
- [ ] Confirm postcode extraction works
- [ ] Test council resolution for multiple postcodes
- [ ] Verify users can only see their council's vote cards
- [ ] Test voting flow end-to-end
- [ ] Check audit logs are created
- [ ] Verify session persistence
- [ ] Test logout functionality
- [ ] Confirm HTTPS works in staging environment

## Next Steps

1. **Test thoroughly** in integration environment
2. **Load all UK councils** into database (all ONS GSS codes)
3. **Apply for production access** to GOV.UK One Login
4. **Set up staging environment** with HTTPS
5. **Security audit** before production launch
6. **GDPR compliance review**
7. **Accessibility testing** (WCAG 2.1 AA)

## Support

- GOV.UK One Login docs: https://docs.sign-in.service.gov.uk/
- Postcodes.io API: https://postcodes.io/docs
- ONS GSS codes: https://geoportal.statistics.gov.uk/

---

**Ready for production?** Ensure you've completed all testing and security reviews before enabling real user access.
