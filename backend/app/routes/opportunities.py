from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..ai import WEIGHTS
from ..database import get_db
from ..models import Business, SavedOpportunity, User
from ..schemas.opportunity import OpportunityList, OpportunityOut, SaveOpportunityIn, SavedOut
from ..services import opportunity_service as svc
from ..utils.security import require_business_owner

router = APIRouter(prefix="/api", tags=["Opportunities"])


def _my_business(user: User) -> Business:
    if not user.business:
        raise HTTPException(400, "Create your business profile first to discover opportunities")
    return user.business


@router.get("/opportunities", response_model=OpportunityList)
def opportunities(
    min_score: float = Query(0, ge=0, le=100), industry: str | None = None, city: str | None = None,
    q: str | None = None, sort: str = Query("score", pattern="^(score|name)$"),
    limit: int = Query(50, ge=1, le=200),
    user: User = Depends(require_business_owner), db: Session = Depends(get_db),
):
    """AI opportunity discovery: ranked matches for the signed-in business."""
    items = svc.discover(db, user.id, _my_business(user), min_score=min_score, industry=industry,
                         city=city, q=q, sort=sort, limit=limit)
    return OpportunityList(items=items, total=len(items), weights=WEIGHTS)


@router.get("/opportunities/{business_id}", response_model=OpportunityOut)
def opportunity_detail(business_id: int, user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    """Opportunity scoring for one specific pair, with the full explanation."""
    result = svc.detail(db, user.id, _my_business(user), business_id)
    if not result:
        raise HTTPException(404, "Opportunity not found")
    return result


@router.get("/saved", response_model=list[SavedOut])
def list_saved(user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    rows = db.scalars(select(SavedOpportunity).where(SavedOpportunity.user_id == user.id)
                      .order_by(SavedOpportunity.created_at.desc())).all()
    return rows


@router.post("/saved", response_model=SavedOut, status_code=201)
def save_opportunity(payload: SaveOpportunityIn, user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    biz = _my_business(user)
    target = db.get(Business, payload.business_id)
    if not target or not target.is_active or target.id == biz.id:
        raise HTTPException(404, "Business not found")
    if db.scalar(select(SavedOpportunity).where(SavedOpportunity.user_id == user.id,
                                                SavedOpportunity.business_id == target.id)):
        raise HTTPException(409, "Already saved")
    saved = SavedOpportunity(user_id=user.id, business_id=target.id, notes=payload.notes,
                             match_score=svc.score_between(db, biz, target.id))
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved


@router.delete("/saved/{business_id}", status_code=204)
def remove_saved(business_id: int, user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    row = db.scalar(select(SavedOpportunity).where(SavedOpportunity.user_id == user.id,
                                                   SavedOpportunity.business_id == business_id))
    if not row:
        raise HTTPException(404, "Saved opportunity not found")
    db.delete(row)
    db.commit()
