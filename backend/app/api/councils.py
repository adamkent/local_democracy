"""
Councils API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.council import Council

router = APIRouter()


@router.get("/", response_model=List[dict])
async def list_councils(db: Session = Depends(get_db)):
    """
    List all councils in the system
    """
    councils = db.query(Council).all()
    return [council.to_dict() for council in councils]


@router.get("/{council_id}", response_model=dict)
async def get_council(council_id: str, db: Session = Depends(get_db)):
    """
    Get specific council details
    """
    council = db.query(Council).filter(Council.id == council_id).first()
    
    if not council:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Council not found"
        )
    
    return council.to_dict()


@router.get("/{council_id}/stats", response_model=dict)
async def get_council_stats(
    council_id: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Get council statistics (vote participation, etc.)
    """
    # Verify user has access to this council
    user_council_id = request.session.get("council_id")
    if not user_council_id or user_council_id != council_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this council"
        )
    
    council = db.query(Council).filter(Council.id == council_id).first()
    
    if not council:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Council not found"
        )
    
    # Calculate statistics
    from app.models.vote_card import VoteCard
    from app.models.ballot import Ballot
    from app.models.user import User
    
    total_vote_cards = db.query(VoteCard).filter(VoteCard.council_id == council_id).count()
    total_votes = db.query(Ballot).join(VoteCard).filter(VoteCard.council_id == council_id).count()
    total_users = db.query(User).filter(User.council_id == council_id).count()
    
    return {
        "council": council.to_dict(),
        "stats": {
            "total_vote_cards": total_vote_cards,
            "total_votes_cast": total_votes,
            "total_registered_users": total_users,
        }
    }
