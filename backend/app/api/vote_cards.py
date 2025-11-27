"""
Vote Cards API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.models.vote_card import VoteCard, VoteCardStatus

router = APIRouter()


@router.get("/", response_model=List[dict])
async def list_vote_cards(
    request: Request,
    status_filter: str = None,
    db: Session = Depends(get_db)
):
    """
    List vote cards for user's council
    """
    council_id = request.session.get("council_id")
    
    if not council_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    query = db.query(VoteCard).filter(VoteCard.council_id == council_id)
    
    if status_filter:
        query = query.filter(VoteCard.status == status_filter)
    
    vote_cards = query.order_by(VoteCard.created_at.desc()).all()
    
    return [vc.to_dict() for vc in vote_cards]


@router.get("/{vote_card_id}", response_model=dict)
async def get_vote_card(
    vote_card_id: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Get specific vote card details
    """
    council_id = request.session.get("council_id")
    
    if not council_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    vote_card = db.query(VoteCard).filter(
        VoteCard.id == vote_card_id,
        VoteCard.council_id == council_id
    ).first()
    
    if not vote_card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vote card not found"
        )
    
    return vote_card.to_dict()
