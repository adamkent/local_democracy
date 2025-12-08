"""
Authentication API Endpoints
Handles GOV.UK One Login OAuth2 flow
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import secrets
import logging

from app.core.database import get_db
from app.core.config import settings
from app.services.auth_service import AuthService
from app.models.audit_log import AuditLog
from app.models.council import Council

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/login")
async def login(request: Request):
    """
    Initiate GOV.UK One Login authentication flow
    
    Redirects user to GOV.UK One Login authorization endpoint
    """
    # Generate random state for CSRF protection
    state = secrets.token_urlsafe(32)
    request.session["oauth_state"] = state
    
    # Get authorization URL
    auth_url = AuthService.get_authorization_url(state)
    
    logger.info("Redirecting user to GOV.UK One Login")
    return RedirectResponse(url=auth_url)


@router.get("/callback")
async def callback(
    request: Request,
    code: str = None,
    state: str = None,
    error: str = None,
    db: Session = Depends(get_db)
):
    """
    OAuth2 callback endpoint
    
    Handles the redirect from GOV.UK One Login after authentication
    """
    # Check for errors
    if error:
        logger.error(f"OAuth error: {error}")
        AuditLog.log_event(
            db=db,
            event_type="auth_failed",
            success="failure",
            message=f"OAuth error: {error}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Authentication failed: {error}"
        )
    
    # Verify state (CSRF protection)
    stored_state = request.session.get("oauth_state")
    if not stored_state or stored_state != state:
        logger.error("State mismatch in OAuth callback")
        AuditLog.log_event(
            db=db,
            event_type="auth_failed",
            success="failure",
            message="State mismatch - possible CSRF attack"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid state parameter"
        )
    
    # Clear state from session
    request.session.pop("oauth_state", None)
    
    if not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No authorization code provided"
        )
    
    try:
        # Exchange code for tokens
        tokens = AuthService.exchange_code_for_token(code)
        id_token = tokens.get("id_token")
        access_token = tokens.get("access_token")
        
        if not id_token or not access_token:
            raise Exception("Missing tokens in response")
        
        # Verify ID token
        id_payload = AuthService.verify_id_token(id_token)
        user_sub = id_payload.get("sub")
        
        if not user_sub:
            raise Exception("No subject in ID token")
        
        # Get user info (including address)
        userinfo = AuthService.get_user_info(access_token)
        email = userinfo.get("email")
        
        if not email:
            raise Exception("No email in user info")
        
        # Extract and verify address
        address_data = AuthService.extract_address_from_userinfo(userinfo)
        postcode = address_data["postcode"]
        
        # Resolve council from postcode
        council_id = AuthService.resolve_council_from_postcode(postcode)
        
        if not council_id:
            logger.error(f"Could not resolve council for postcode: {postcode}")
            AuditLog.log_event(
                db=db,
                event_type="council_resolution_failed",
                success="failure",
                details={"postcode": postcode},
                message="Could not determine council from postcode"
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not determine your local council from your postcode. Please contact support."
            )
        
        # Verify council exists in our system
        council = db.query(Council).filter(Council.id == council_id).first()
        if not council:
            logger.error(f"Council not found in database: {council_id}")
            AuditLog.log_event(
                db=db,
                event_type="council_not_found",
                success="failure",
                council_id=council_id,
                details={"postcode": postcode},
                message=f"Council {council_id} not configured in system"
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Your local council ({council.name if council else council_id}) is not yet using this platform. Please contact your council."
            )
        
        # Create or update user
        user = AuthService.create_or_update_user(
            db=db,
            one_login_sub=user_sub,
            email=email,
            address_data=address_data,
            council_id=council_id,
            userinfo=userinfo
        )
        
        # Store user info in session
        request.session["user_id"] = user.id
        request.session["user_sub"] = user_sub
        request.session["council_id"] = council_id
        request.session["user_role"] = user.role.value
        
        logger.info(f"User {user.id} authenticated successfully for council {council_id}")
        
        # Redirect to frontend with success
        frontend_url = settings.CORS_ORIGINS[0] if settings.CORS_ORIGINS else "http://localhost:3000"
        return RedirectResponse(url=f"{frontend_url}/auth/success")
        
    except Exception as e:
        logger.error(f"Authentication failed: {str(e)}", exc_info=True)
        AuditLog.log_event(
            db=db,
            event_type="auth_failed",
            success="failure",
            message=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication failed: {str(e)}"
        )


@router.get("/me")
async def get_current_user(request: Request, db: Session = Depends(get_db)):
    """
    Get current authenticated user information
    """
    user_id = request.session.get("user_id")
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    from app.models.user import User
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "user": user.to_dict(include_sensitive=False),
        "council": user.council.to_dict() if user.council else None
    }


@router.post("/logout")
async def logout(request: Request):
    """
    Logout current user
    """
    user_id = request.session.get("user_id")
    
    # Clear session
    request.session.clear()
    
    logger.info(f"User {user_id} logged out")
    
    return {"message": "Logged out successfully"}


@router.get("/mock-login")
async def mock_login(request: Request, db: Session = Depends(get_db)):
    """
    Mock authentication endpoint for development
    
    WARNING: Only enabled when MOCK_AUTH_ENABLED=true
    NEVER use in production!
    """
    if not settings.MOCK_AUTH_ENABLED:
        logger.error("Mock auth endpoint called but MOCK_AUTH_ENABLED=false")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Mock authentication is disabled"
        )
    
    logger.warning("⚠️  Using mock authentication - DEVELOPMENT ONLY")
    logger.info(f"Mock auth config: council_id={settings.MOCK_AUTH_COUNCIL_ID}, postcode={settings.MOCK_AUTH_POSTCODE}")
    
    # Use mock credentials from settings
    user_sub = settings.MOCK_AUTH_USER_SUB
    postcode = settings.MOCK_AUTH_POSTCODE
    council_id = settings.MOCK_AUTH_COUNCIL_ID
    
    # Verify council exists
    council = db.query(Council).filter(Council.id == council_id).first()
    if not council:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mock council {council_id} not found in database. Run: python -c \"from app.core.database import SessionLocal; from app.models.council import Council; db = SessionLocal(); db.add(Council(id='{council_id}', name='Test Council', display_name='Test Council', primary_colour='#1d70b8')); db.commit()\""
        )
    
    # Create or get mock user
    from app.models.user import User
    user = db.query(User).filter(User.one_login_sub == user_sub).first()
    
    if not user:
        user = User(
            one_login_sub=user_sub,
            email="test@example.com",
            council_id=council_id,
            postcode=postcode,
            is_verified=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"Created mock user: {user.email} for council {council_id}")
    
    # Store in session
    request.session["user_id"] = user.id
    request.session["user_sub"] = user_sub
    request.session["council_id"] = council_id
    request.session["user_role"] = user.role.value
    
    logger.info(f"Mock user {user.email} logged in successfully")
    
    # Redirect to frontend (same as real auth flow)
    frontend_url = settings.CORS_ORIGINS[0] if settings.CORS_ORIGINS else "http://localhost:3000"
    return RedirectResponse(url=f"{frontend_url}/dashboard")
