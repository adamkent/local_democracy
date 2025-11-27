"""
User Model
Represents citizens and council administrators
"""
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.core.database import Base


class UserRole(str, enum.Enum):
    """User roles"""
    CITIZEN = "citizen"  # Regular voter
    COUNCIL_ADMIN = "council_admin"  # Council staff who can create votes
    COUNCIL_VIEWER = "council_viewer"  # Council staff with read-only access
    SUPER_ADMIN = "super_admin"  # Platform administrators


class User(Base):
    """
    User Model
    
    Stores minimal user information from GOV.UK One Login
    """
    __tablename__ = "users"
    
    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    
    # GOV.UK One Login identifier (the 'sub' claim from ID token)
    one_login_sub = Column(String(255), unique=True, nullable=False, index=True)
    
    # User details (from One Login userinfo)
    email = Column(String(255), nullable=False, index=True)
    phone = Column(String(20), nullable=True)
    
    # Name components (optional, depending on what One Login provides)
    given_name = Column(String(255), nullable=True)
    family_name = Column(String(255), nullable=True)
    
    # Council assignment (based on verified address)
    council_id = Column(String(9), ForeignKey("councils.id"), nullable=False, index=True)
    
    # Verified address details (from Digital ID)
    postcode = Column(String(10), nullable=False, index=True)
    address_line1 = Column(String(255), nullable=True)
    address_line2 = Column(String(255), nullable=True)
    town_city = Column(String(255), nullable=True)
    
    # UPRN (Unique Property Reference Number) if available
    uprn = Column(String(12), nullable=True, index=True)
    
    # Role
    role = Column(SQLEnum(UserRole), default=UserRole.CITIZEN, nullable=False, index=True)
    
    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)  # Address verified
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    council = relationship("Council", back_populates="users")
    ballots = relationship("Ballot", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, council={self.council_id}, role={self.role})>"
    
    def to_dict(self, include_sensitive=False):
        """Convert to dictionary for API responses"""
        data = {
            "id": self.id,
            "email": self.email if include_sensitive else self.email.split("@")[0] + "@***",
            "given_name": self.given_name,
            "family_name": self.family_name,
            "council_id": self.council_id,
            "role": self.role.value,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }
        
        if include_sensitive:
            data.update({
                "phone": self.phone,
                "postcode": self.postcode,
                "address_line1": self.address_line1,
                "address_line2": self.address_line2,
                "town_city": self.town_city,
                "uprn": self.uprn,
            })
        
        return data
    
    def is_admin(self) -> bool:
        """Check if user has admin privileges"""
        return self.role in [UserRole.COUNCIL_ADMIN, UserRole.SUPER_ADMIN]
    
    def can_manage_council(self, council_id: str) -> bool:
        """Check if user can manage a specific council"""
        if self.role == UserRole.SUPER_ADMIN:
            return True
        if self.role == UserRole.COUNCIL_ADMIN and self.council_id == council_id:
            return True
        return False
