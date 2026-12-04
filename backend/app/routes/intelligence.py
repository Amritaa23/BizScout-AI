from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Business, User
from ..schemas.business import BusinessOut
from ..services import intel_service
from ..utils.security import get_current_user, require_admin, require_business_owner

router = APIRouter(prefix="/api", tags=["Intelligence"])


def _out(b) -> dict:
    return BusinessOut.model_validate(b).model_dump(mode="json")


@router.get("/search")
def smart_search(q: str = Query(min_length=2, max_length=200), limit: int = Query(20, ge=1, le=100),
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Hybrid semantic search (TF-IDF keywords + LSA meaning) with natural-language filters."""
    res = intel_service.get_semantic(db).search(q, limit)
    res["items"] = [{**i, "business": _out(i["business"])} for i in res["items"]]
    return res


@router.get("/search/similar/{business_id}")
def similar_businesses(business_id: int, limit: int = Query(5, ge=1, le=20),
                       user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = intel_service.get_semantic(db).similar(business_id, limit)
    return {"items": [{**i, "business": _out(i["business"])} for i in items]}


@router.get("/chains/network")
def network_insights(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Directory-wide supply-chain insights: hubs and unserved needs (admin)."""
    return intel_service.get_chains(db).network_insights()


@router.get("/chains/me")
def my_chains(direction: str = Query("both", pattern="^(both|up|down)$"), depth: int = Query(3, ge=1, le=4),
              user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    """Multi-hop upstream/downstream supply chains, need coverage and buyer demand for my business."""
    biz: Business | None = user.business
    if not biz:
        raise HTTPException(400, "Create your business profile first")
    cf = intel_service.get_chains(db)
    if biz.id not in cf.e.index:
        raise HTTPException(400, "Your business profile is inactive")
    return {
        "business": {"id": biz.id, "name": biz.name, "industry": biz.industry},
        "chains": cf.chains(biz.id, direction, depth),
        "needs_coverage": cf.needs_coverage(biz.id),
        "demand": cf.demand_for_offers(biz.id),
    }
