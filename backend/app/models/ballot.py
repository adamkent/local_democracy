"""
Ballot Model
Represents a citizen's vote on a vote card
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.core.database import Base


class Ballot(Base):
    """
    Ballot Model
    
    Records a user's vote on a specific vote card option
    Enforces one-vote-per-user-per-vote-card via unique constraint
    """
    __tablename__ = "ballots"
    
    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    
    # Vote card being voted on
    vote_card_id = Column(String(36), ForeignKey("vote_cards.id"), nullable=False, index=True)
    
    # User casting the vote
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    
    # Option selected
    option_id = Column(String(36), ForeignKey("vote_options.id"), nullable=False, index=True)
    
    # Timestamp
    cast_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # IP address (for audit purposes, anonymized after period)
    ip_address = Column(String(45), nullable=True)  # IPv6 max length
    
    # User agent (for audit purposes)
    user_agent = Column(String(512), nullable=True)
    
    # Relationships
    vote_card = relationship("VoteCard", back_populates="ballots")
    user = relationship("User", back_populates="ballots")
    option = relationship("VoteOption", back_populates="ballots")
    
    # Unique constraint: one vote per user per vote card
    __table_args__ = (
        UniqueConstraint('vote_card_id', 'user_id', name='uq_vote_card_user'),
    )
    
    def __repr__(self):
        return f"<Ballot(id={self.id}, user={self.user_id}, vote_card={self.vote_card_id})>"
    
    def to_dict(self, include_user=False):
        """Convert to dictionary for API responses"""
        data = {
            "id": self.id,
            "vote_card_id": self.vote_card_id,
            "option_id": self.option_id,
            "cast_at": self.cast_at.isoformat() if self.cast_at else None,
        }
        
        if include_user:
            data["user_id"] = self.user_id
        
        return data
