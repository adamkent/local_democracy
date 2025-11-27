"""
Council Model
Represents a local authority/council
"""
from sqlalchemy import Column, String, Text, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.core.database import Base


class Council(Base):
    """
    Council/Local Authority Model
    
    Each council has its own branded instance of the platform
    """
    __tablename__ = "councils"
    
    # Primary key - using ONS GSS code (e.g. E08000015 for Wirral)
    id = Column(String(9), primary_key=True, index=True)
    
    # Council details
    name = Column(String(255), nullable=False, unique=True)
    display_name = Column(String(255), nullable=False)  # For branding
    
    # Branding configuration
    logo_url = Column(String(512), nullable=True)
    primary_colour = Column(String(7), default="#0b0c0c")  # GOV.UK black
    secondary_colour = Column(String(7), default="#1d70b8")  # GOV.UK blue
    
    # Configuration (JSON field for flexibility)
    # Can include: contact details, custom pages, feature flags, etc.
    config = Column(JSON, default={})
    
    # Contact information
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(20), nullable=True)
    website_url = Column(String(512), nullable=True)
    
    # Description
    description = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    users = relationship("User", back_populates="council", cascade="all, delete-orphan")
    vote_cards = relationship("VoteCard", back_populates="council", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Council(id={self.id}, name={self.name})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "name": self.name,
            "display_name": self.display_name,
            "logo_url": self.logo_url,
            "primary_colour": self.primary_colour,
            "secondary_colour": self.secondary_colour,
            "contact_email": self.contact_email,
            "contact_phone": self.contact_phone,
            "website_url": self.website_url,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
