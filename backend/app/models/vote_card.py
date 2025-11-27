"""
Vote Card and Vote Option Models
Represents voting matters and their options
"""
from sqlalchemy import Column, String, Text, DateTime, Boolean, ForeignKey, Enum as SQLEnum, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.core.database import Base


class VoteCardStatus(str, enum.Enum):
    """Vote card status"""
    DRAFT = "draft"  # Being prepared
    PUBLISHED = "published"  # Live and accepting votes
    CLOSED = "closed"  # Voting period ended
    ARCHIVED = "archived"  # Historical record


class VoteCard(Base):
    """
    Vote Card Model
    
    Represents a voting matter/issue that citizens can vote on
    """
    __tablename__ = "vote_cards"
    
    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    
    # Council this vote belongs to
    council_id = Column(String(9), ForeignKey("councils.id"), nullable=False, index=True)
    
    # Vote details
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    
    # Additional context (markdown supported)
    detailed_info = Column(Text, nullable=True)
    
    # Attachments (URLs to documents, images, etc.)
    # Stored as JSON array of objects: [{"url": "...", "title": "...", "type": "pdf"}]
    attachments = Column(Text, nullable=True)  # JSON string
    
    # Voting period
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    
    # Status
    status = Column(SQLEnum(VoteCardStatus), default=VoteCardStatus.DRAFT, nullable=False, index=True)
    
    # Vote type configuration
    allow_multiple_choices = Column(Boolean, default=False, nullable=False)
    max_choices = Column(Integer, default=1, nullable=False)  # If multiple choices allowed
    
    # Metadata
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    published_at = Column(DateTime, nullable=True)
    
    # Relationships
    council = relationship("Council", back_populates="vote_cards")
    options = relationship("VoteOption", back_populates="vote_card", cascade="all, delete-orphan")
    ballots = relationship("Ballot", back_populates="vote_card", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<VoteCard(id={self.id}, title={self.title}, council={self.council_id}, status={self.status})>"
    
    def to_dict(self, include_results=False):
        """Convert to dictionary for API responses"""
        data = {
            "id": self.id,
            "council_id": self.council_id,
            "title": self.title,
            "description": self.description,
            "detailed_info": self.detailed_info,
            "attachments": self.attachments,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "status": self.status.value,
            "allow_multiple_choices": self.allow_multiple_choices,
            "max_choices": self.max_choices,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "options": [opt.to_dict(include_votes=include_results) for opt in self.options] if self.options else [],
        }
        
        if include_results:
            total_votes = sum(len(opt.ballots) for opt in self.options)
            data["total_votes"] = total_votes
        
        return data
    
    def is_active(self) -> bool:
        """Check if voting is currently active"""
        now = datetime.utcnow()
        return (
            self.status == VoteCardStatus.PUBLISHED
            and self.start_time <= now <= self.end_time
        )


class VoteOption(Base):
    """
    Vote Option Model
    
    Represents a choice/option for a vote card
    """
    __tablename__ = "vote_options"
    
    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    
    # Parent vote card
    vote_card_id = Column(String(36), ForeignKey("vote_cards.id"), nullable=False, index=True)
    
    # Option details
    option_text = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)  # Optional longer description
    
    # Display order
    display_order = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    vote_card = relationship("VoteCard", back_populates="options")
    ballots = relationship("Ballot", back_populates="option", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<VoteOption(id={self.id}, text={self.option_text})>"
    
    def to_dict(self, include_votes=False):
        """Convert to dictionary for API responses"""
        data = {
            "id": self.id,
            "vote_card_id": self.vote_card_id,
            "option_text": self.option_text,
            "description": self.description,
            "display_order": self.display_order,
        }
        
        if include_votes:
            data["vote_count"] = len(self.ballots) if self.ballots else 0
        
        return data
