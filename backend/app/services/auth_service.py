"""
Authentication Service
Handles GOV.UK One Login integration and council assignment
"""
from typing import Optional, Dict, Any
from jose import jwt, JWTError
from datetime import datetime, timedelta
import requests
import logging
import re

from app.core.config import settings
from app.models.user import User, UserRole
from app.models.audit_log import AuditLog
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class AuthService:
    """Service for authentication and authorization"""
    
    @staticmethod
    def get_authorization_url(state: str) -> str:
        """
        Generate GOV.UK One Login authorization URL
        
        Args:
            state: Random state parameter for CSRF protection
            
        Returns:
            Authorization URL to redirect user to
        """
        params = {
            "client_id": settings.GOVUK_CLIENT_ID,
            "response_type": "code",
            "scope": settings.GOVUK_SCOPES,
            "redirect_uri": settings.GOVUK_REDIRECT_URI,
            "state": state,
        }
        
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        auth_url = f"{settings.GOVUK_ISSUER}authorize?{query_string}"
        
        logger.info(f"Generated authorization URL with state: {state}")
        return auth_url
    
    @staticmethod
    def exchange_code_for_token(code: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access token and ID token
        
        Args:
            code: Authorization code from callback
            
        Returns:
            Token response containing access_token and id_token
            
        Raises:
            Exception if token exchange fails
        """
        token_url = f"{settings.GOVUK_ISSUER}token"
        
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": settings.GOVUK_REDIRECT_URI,
            "client_id": settings.GOVUK_CLIENT_ID,
            "client_secret": settings.GOVUK_CLIENT_SECRET,
        }
        
        try:
            response = requests.post(token_url, data=data, timeout=10)
            response.raise_for_status()
            tokens = response.json()
            
            logger.info("Successfully exchanged authorization code for tokens")
            return tokens
            
        except requests.RequestException as e:
            logger.error(f"Token exchange failed: {str(e)}")
            raise Exception(f"Failed to exchange code for token: {str(e)}")
    
    @staticmethod
    def get_public_keys() -> Dict[str, Any]:
        """
        Fetch JWKS (JSON Web Key Set) from GOV.UK One Login
        
        Returns:
            Dictionary of public keys indexed by kid (key ID)
        """
        try:
            response = requests.get(settings.GOVUK_JWKS_URL, timeout=10)
            response.raise_for_status()
            jwks = response.json()
            
            # Index keys by kid for easy lookup
            keys = {key["kid"]: key for key in jwks["keys"]}
            logger.debug(f"Fetched {len(keys)} public keys from JWKS endpoint")
            return keys
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch JWKS: {str(e)}")
            raise Exception(f"Failed to fetch public keys: {str(e)}")
    
    @staticmethod
    def verify_id_token(id_token: str) -> Dict[str, Any]:
        """
        Verify and decode GOV.UK One Login ID token
        
        Args:
            id_token: JWT ID token from One Login
            
        Returns:
            Decoded token payload
            
        Raises:
            Exception if verification fails
        """
        try:
            # Get unverified header to find the key ID
            unverified_header = jwt.get_unverified_header(id_token)
            kid = unverified_header.get("kid")
            
            if not kid:
                raise Exception("No kid in token header")
            
            # Fetch public keys
            public_keys = AuthService.get_public_keys()
            
            if kid not in public_keys:
                raise Exception(f"Public key not found for kid: {kid}")
            
            # Get the public key
            public_key = public_keys[kid]
            
            # Verify and decode token
            payload = jwt.decode(
                id_token,
                public_key,
                algorithms=["RS256", "ES256"],
                audience=settings.GOVUK_CLIENT_ID,
                issuer=settings.GOVUK_ISSUER.rstrip("/"),
            )
            
            logger.info(f"Successfully verified ID token for user: {payload.get('sub')}")
            return payload
            
        except JWTError as e:
            logger.error(f"JWT verification failed: {str(e)}")
            raise Exception(f"Invalid ID token: {str(e)}")
    
    @staticmethod
    def get_user_info(access_token: str) -> Dict[str, Any]:
        """
        Fetch user information from GOV.UK One Login /userinfo endpoint
        
        Args:
            access_token: Access token from token exchange
            
        Returns:
            User information including address claim
        """
        userinfo_url = f"{settings.GOVUK_ISSUER}userinfo"
        
        headers = {
            "Authorization": f"Bearer {access_token}"
        }
        
        try:
            response = requests.get(userinfo_url, headers=headers, timeout=10)
            response.raise_for_status()
            userinfo = response.json()
            
            logger.info(f"Successfully fetched user info for: {userinfo.get('email')}")
            return userinfo
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch user info: {str(e)}")
            raise Exception(f"Failed to fetch user information: {str(e)}")
    
    @staticmethod
    def extract_address_from_userinfo(userinfo: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and parse address from userinfo response
        
        Args:
            userinfo: User information from /userinfo endpoint
            
        Returns:
            Dictionary with address components
        """
        # Address claim is at https://vocab.account.gov.uk/v1/address
        addresses = userinfo.get("https://vocab.account.gov.uk/v1/address", [])
        
        if not addresses:
            raise Exception("No verified address found in user info")
        
        # Get current address (where validUntil is None) or the last one
        current_addr = next(
            (addr for addr in addresses if addr.get("validUntil") is None),
            addresses[-1] if addresses else None
        )
        
        if not current_addr:
            raise Exception("Could not determine current address")
        
        postcode = current_addr.get("postalCode", "").strip().upper()
        
        if not postcode:
            raise Exception("Postal code missing in address claim")
        
        # Validate postcode format (basic UK postcode regex)
        if not re.match(r"^[A-Z]{1,2}[0-9]{1,2}[A-Z]?\s?[0-9][A-Z]{2}$", postcode):
            raise Exception(f"Invalid postal code format: {postcode}")
        
        address_data = {
            "postcode": postcode,
            "address_line1": current_addr.get("streetAddress"),
            "address_line2": current_addr.get("addressLocality"),
            "town_city": current_addr.get("addressLocality"),
            "uprn": current_addr.get("uprn"),
        }
        
        logger.info(f"Extracted address with postcode: {postcode}")
        return address_data
    
    @staticmethod
    def resolve_council_from_postcode(postcode: str) -> Optional[str]:
        """
        Resolve council ID from postcode using postcodes.io API
        
        Args:
            postcode: UK postcode
            
        Returns:
            ONS GSS code for the local authority, or None if not found
        """
        # Clean postcode
        postcode_clean = postcode.replace(" ", "")
        
        api_url = f"{settings.POSTCODE_API_URL}/postcodes/{postcode_clean}"
        
        try:
            response = requests.get(api_url, timeout=10)
            
            if response.status_code == 404:
                logger.warning(f"Postcode not found: {postcode}")
                return None
            
            response.raise_for_status()
            data = response.json()
            
            if not data.get("result"):
                logger.warning(f"No result for postcode: {postcode}")
                return None
            
            result = data["result"]
            codes = result.get("codes", {})
            
            # Try admin_district first (most common), then admin_county
            council_code = codes.get("admin_district") or codes.get("admin_county")
            
            if not council_code:
                logger.warning(f"Could not determine council for postcode: {postcode}")
                return None
            
            logger.info(f"Resolved postcode {postcode} to council: {council_code}")
            return council_code
            
        except requests.RequestException as e:
            logger.error(f"Postcode lookup failed for {postcode}: {str(e)}")
            raise Exception(f"Failed to lookup postcode: {str(e)}")
    
    @staticmethod
    def create_or_update_user(
        db: Session,
        one_login_sub: str,
        email: str,
        address_data: Dict[str, Any],
        council_id: str,
        userinfo: Dict[str, Any]
    ) -> User:
        """
        Create or update user from GOV.UK One Login data
        
        Args:
            db: Database session
            one_login_sub: GOV.UK One Login subject identifier
            email: User email
            address_data: Verified address data
            council_id: Resolved council ID
            userinfo: Full userinfo response
            
        Returns:
            User object
        """
        # Check if user exists
        user = db.query(User).filter(User.one_login_sub == one_login_sub).first()
        
        if user:
            # Update existing user
            user.email = email
            user.council_id = council_id
            user.postcode = address_data["postcode"]
            user.address_line1 = address_data.get("address_line1")
            user.address_line2 = address_data.get("address_line2")
            user.town_city = address_data.get("town_city")
            user.uprn = address_data.get("uprn")
            user.is_verified = True
            user.last_login = datetime.utcnow()
            user.updated_at = datetime.utcnow()
            
            logger.info(f"Updated existing user: {user.id}")
            
        else:
            # Create new user
            user = User(
                one_login_sub=one_login_sub,
                email=email,
                phone=userinfo.get("phone_number"),
                given_name=userinfo.get("given_name"),
                family_name=userinfo.get("family_name"),
                council_id=council_id,
                postcode=address_data["postcode"],
                address_line1=address_data.get("address_line1"),
                address_line2=address_data.get("address_line2"),
                town_city=address_data.get("town_city"),
                uprn=address_data.get("uprn"),
                role=UserRole.CITIZEN,
                is_active=True,
                is_verified=True,
                last_login=datetime.utcnow(),
            )
            
            db.add(user)
            logger.info(f"Created new user with email: {email}")
        
        db.commit()
        db.refresh(user)
        
        # Log the event
        AuditLog.log_event(
            db=db,
            event_type="user_login" if user.last_login else "user_created",
            user_id=user.id,
            council_id=council_id,
            details={
                "postcode": address_data["postcode"],
                "email": email,
            },
            message=f"User authenticated and assigned to council {council_id}"
        )
        
        return user
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create JWT access token for API authentication
        
        Args:
            data: Data to encode in token
            expires_delta: Token expiration time
            
        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
        
        return encoded_jwt
