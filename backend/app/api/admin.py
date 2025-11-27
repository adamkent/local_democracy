"""
Admin API Endpoints
For council staff to manage vote cards and view analytics
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.models.vote_card import VoteCard, VoteOption, VoteCardStatus
from app.models.user import User, UserRole
from app.models.audit_log import AuditLog

router = APIRouter()


def require_admin(request: Request, db: Session = Depends(get_db)) -> User:
    """Dependency to require admin access"""
    user_id = request.session.get("user_id")
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user or not user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return user


class CreateVoteCardRequest(BaseModel):
    title: str
    description: str
    detailed_info: Optional[str] = None
    start_time: datetime
    end_time: datetime
    options: List[str]  # List of option texts


@router.post("/vote-cards", response_model=dict)
async def create_vote_card(
    vote_data: CreateVoteCardRequest,
    request: Request,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin)
):
    """
    Create a new vote card (admin only)
    """
    # Create vote card
    vote_card = VoteCard(
        council_id=admin_user.council_id,
        title=vote_data.title,
        description=vote_data.description,
        detailed_info=vote_data.detailed_info,
        start_time=vote_data.start_time,
        end_time=vote_data.end_time,
        status=VoteCardStatus.DRAFT,
        created_by=admin_user.id
    )
    
    db.add(vote_card)
    db.flush()  # Get the ID
    
    # Create options
    for idx, option_text in enumerate(vote_data.options):
        option = VoteOption(
            vote_card_id=vote_card.id,
            option_text=option_text,
            display_order=idx
        )
        db.add(option)
    
    db.commit()
    db.refresh(vote_card)
    
    # Log the action
    AuditLog.log_event(
        db=db,
        event_type="vote_card_created",
        user_id=admin_user.id,
        council_id=admin_user.council_id,
        resource_type="vote_card",
        resource_id=vote_card.id,
        message=f"Admin created vote card: {vote_card.title}"
    )
    
    return vote_card.to_dict()


@router.put("/vote-cards/{vote_card_id}/publish", response_model=dict)
async def publish_vote_card(
    vote_card_id: str,
    request: Request,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin)
):
    """
    Publish a vote card (admin only)
    """
    vote_card = db.query(VoteCard).filter(
        VoteCard.id == vote_card_id,
        VoteCard.council_id == admin_user.council_id
    ).first()
    
    if not vote_card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vote card not found"
        )
    
    vote_card.status = VoteCardStatus.PUBLISHED
    vote_card.published_at = datetime.utcnow()
    
    db.commit()
    
    # Log the action
    AuditLog.log_event(
        db=db,
        event_type="vote_card_published",
        user_id=admin_user.id,
        council_id=admin_user.council_id,
        resource_type="vote_card",
        resource_id=vote_card.id,
        message=f"Admin published vote card: {vote_card.title}"
    )
    
    return vote_card.to_dict()


@router.get("/analytics", response_model=dict)
async def get_analytics(
    request: Request,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin)
):
    """
    Get analytics for admin's council
    """
    from app.models.ballot import Ballot
    
    # Get vote cards for this council
    vote_cards = db.query(VoteCard).filter(
        VoteCard.council_id == admin_user.council_id
    ).all()
    
    # Calculate participation
    total_users = db.query(User).filter(
        User.council_id == admin_user.council_id
    ).count()
    
    total_votes = db.query(Ballot).join(VoteCard).filter(
        VoteCard.council_id == admin_user.council_id
    ).count()
    
    return {
        "council_id": admin_user.council_id,
        "total_vote_cards": len(vote_cards),
        "total_registered_users": total_users,
        "total_votes_cast": total_votes,
        "vote_cards": [vc.to_dict(include_results=True) for vc in vote_cards]
    }
