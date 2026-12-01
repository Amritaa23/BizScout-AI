from collections import Counter

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Business, Inquiry, SavedOpportunity, User
from ..schemas.business import BusinessOut
from ..services import opportunity_service as svc
from ..utils.security import require_business_owner

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

COMPLETENESS_FIELDS = ["description", "products_offered", "services_offered", "needs", "requirements",
                       "city", "state", "website", "contact_email", "contact_phone"]


@router.get("")
def business_dashboard(user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    biz = user.business
    if not biz:
        raise HTTPException(400, "Create your business profile first")
    matches = svc.discover(db, user.id, biz, limit=200)
    scores = [m.match_percentage for m in matches]
    buckets = {"80-100": 0, "60-79": 0, "40-59": 0, "0-39": 0}
    for s in scores:
        key = "80-100" if s >= 80 else "60-79" if s >= 60 else "40-59" if s >= 40 else "0-39"
        buckets[key] += 1
    top = matches[:5]
    ind = Counter(m.business.industry for m in matches[:30])
    avg_factors = {}
    if top:
        for k in top[0].factor_scores.model_dump():
            avg_factors[k] = round(sum(getattr(m.factor_scores, k) for m in top) / len(top), 1)

    sent = db.scalar(select(func.count(Inquiry.id)).where(Inquiry.sender_business_id == biz.id)) or 0
    received = db.scalar(select(func.count(Inquiry.id)).where(Inquiry.receiver_business_id == biz.id)) or 0
    pending_in = db.scalar(select(func.count(Inquiry.id)).where(
        Inquiry.receiver_business_id == biz.id, Inquiry.status == "pending")) or 0
    saved = db.scalar(select(func.count(SavedOpportunity.id)).where(SavedOpportunity.user_id == user.id)) or 0
    filled = sum(1 for f in COMPLETENESS_FIELDS if str(getattr(biz, f) or "").strip())

    return {
        "business": BusinessOut.model_validate(biz),
        "stats": {
            "total_matches": len(matches),
            "high_quality_matches": sum(1 for s in scores if s >= 60),
            "average_score": round(sum(scores) / len(scores), 1) if scores else 0,
            "saved": saved, "inquiries_sent": sent, "inquiries_received": received,
            "pending_received": pending_in,
            "profile_completeness": round(filled / len(COMPLETENESS_FIELDS) * 100),
        },
        "score_distribution": [{"range": k, "count": v} for k, v in buckets.items()],
        "top_matches": [m.model_dump() for m in top],
        "matches_by_industry": [{"industry": k, "count": v} for k, v in ind.most_common(8)],
        "average_top_factors": [{"factor": k, "score": v} for k, v in avg_factors.items()],
    }
