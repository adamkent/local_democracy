"""
Votes API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.models.ballot import Ballot
from app.models.vote_card import VoteCard, VoteOption
from app.models.audit_log import AuditLog

router = APIRouter()


class CastVoteRequest(BaseModel):
    vote_card_id: str
    option_id: str


@router.post("/cast", response_model=dict)
async def cast_vote(
    vote_data: CastVoteRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Cast a vote on a vote card
    """
    user_id = request.session.get("user_id")
    council_id = request.session.get("council_id")
    
    if not user_id or not council_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # Verify vote card exists and belongs to user's council
    vote_card = db.query(VoteCard).filter(
        VoteCard.id == vote_data.vote_card_id,
        VoteCard.council_id == council_id
    ).first()
    
    if not vote_card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vote card not found"
        )
    
    # Check if voting is active
    if not vote_card.is_active():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voting is not currently active for this issue"
        )
    
    # Verify option exists
    option = db.query(VoteOption).filter(
        VoteOption.id == vote_data.option_id,
        VoteOption.vote_card_id == vote_data.vote_card_id
    ).first()
    
    if not option:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vote option not found"
        )
    
    # Check if user has already voted
    existing_ballot = db.query(Ballot).filter(
        Ballot.vote_card_id == vote_data.vote_card_id,
        Ballot.user_id == user_id
    ).first()
    
    if existing_ballot:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already voted on this issue"
        )
    
    # Create ballot
    ballot = Ballot(
        vote_card_id=vote_data.vote_card_id,
        user_id=user_id,
        option_id=vote_data.option_id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
    )
    
    db.add(ballot)
    db.commit()
    
    # Log the vote
    AuditLog.log_event(
        db=db,
        event_type="vote_cast",
        user_id=user_id,
        council_id=council_id,
        resource_type="vote_card",
        resource_id=vote_data.vote_card_id,
        details={"option_id": vote_data.option_id},
        message="User cast vote successfully"
    )
    
    return {
        "message": "Vote cast successfully",
        "ballot_id": ballot.id
    }


@router.get("/my-votes", response_model=list)
async def get_my_votes(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Get current user's voting history
    """
    user_id = request.session.get("user_id")
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    ballots = db.query(Ballot).filter(Ballot.user_id == user_id).all()
    
    return [ballot.to_dict() for ballot in ballots]
