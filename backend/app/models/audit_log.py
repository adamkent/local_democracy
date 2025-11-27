"""
Audit Log Model
Immutable log of all significant actions for compliance and security
"""
from sqlalchemy import Column, String, Text, DateTime, JSON, Index
from datetime import datetime
import uuid

from app.core.database import Base


class AuditLog(Base):
    """
    Audit Log Model
    
    Immutable append-only log of security-relevant events
    """
    __tablename__ = "audit_log"
    
    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    
    # Event type
    event_type = Column(String(100), nullable=False, index=True)
    # Examples: "user_login", "vote_cast", "vote_card_created", "council_assigned", 
    #           "auth_failed", "address_verified", "admin_action"
    
    # User involved (if applicable)
    user_id = Column(String(36), nullable=True, index=True)
    
    # Council context (if applicable)
    council_id = Column(String(9), nullable=True, index=True)
    
    # Resource affected (if applicable)
    resource_type = Column(String(50), nullable=True)  # e.g., "vote_card", "ballot"
    resource_id = Column(String(36), nullable=True, index=True)
    
    # Event details (JSON for flexibility)
    details = Column(JSON, nullable=True)
    # Can include: IP address, user agent, postcode checked, council resolved, etc.
    
    # Result
    success = Column(String(10), nullable=False)  # "success", "failure", "warning"
    
    # Message
    message = Column(Text, nullable=True)
    
    # Timestamp (immutable)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Composite indexes for common queries
    __table_args__ = (
        Index('idx_audit_user_time', 'user_id', 'timestamp'),
        Index('idx_audit_council_time', 'council_id', 'timestamp'),
        Index('idx_audit_event_time', 'event_type', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, event={self.event_type}, user={self.user_id}, time={self.timestamp})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "event_type": self.event_type,
            "user_id": self.user_id,
            "council_id": self.council_id,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "details": self.details,
            "success": self.success,
            "message": self.message,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }
    
    @classmethod
    def log_event(cls, db, event_type: str, success: str = "success", 
                  user_id: str = None, council_id: str = None,
                  resource_type: str = None, resource_id: str = None,
                  details: dict = None, message: str = None):
        """
        Helper method to create audit log entries
        
        Usage:
            AuditLog.log_event(
                db=db,
                event_type="vote_cast",
                user_id=user.id,
                council_id=user.council_id,
                resource_type="vote_card",
                resource_id=vote_card.id,
                details={"option_id": option.id},
                message="User cast vote successfully"
            )
        """
        log_entry = cls(
            event_type=event_type,
            success=success,
            user_id=user_id,
            council_id=council_id,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            message=message,
        )
        db.add(log_entry)
        db.commit()
        return log_entry
