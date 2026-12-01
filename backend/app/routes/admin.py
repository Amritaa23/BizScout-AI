from collections import Counter

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Business, Inquiry, SavedOpportunity, User
from ..schemas.business import BusinessCreate, BusinessList, BusinessOut, BusinessUpdate
from ..services import csv_service
from ..utils.security import require_admin
from .businesses import apply_filters

router = APIRouter(prefix="/api/admin", tags=["Admin"], dependencies=[Depends(require_admin)])


@router.get("/businesses", response_model=BusinessList)
def admin_list(q: str | None = None, industry: str | None = None, city: str | None = None,
               size: str | None = None, page: int = Query(1, ge=1), page_size: int = Query(15, ge=1, le=100),
               db: Session = Depends(get_db)):
    stmt = apply_filters(select(Business), q, industry, city, size, active_only=False)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.scalars(stmt.order_by(Business.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return BusinessList(items=items, total=total, page=page, page_size=page_size)


@router.post("/businesses", response_model=BusinessOut, status_code=201)
def admin_create(payload: BusinessCreate, db: Session = Depends(get_db)):
    exists = db.scalar(select(Business).where(func.lower(Business.name) == payload.name.lower(),
                                              func.lower(Business.city) == payload.city.lower()))
    if exists:
        raise HTTPException(409, f"'{payload.name}' in '{payload.city}' already exists")
    biz = Business(**payload.model_dump())
    db.add(biz)
    db.commit()
    db.refresh(biz)
    return biz


@router.put("/businesses/{business_id}", response_model=BusinessOut)
def admin_update(business_id: int, payload: BusinessUpdate, db: Session = Depends(get_db)):
    biz = db.get(Business, business_id)
    if not biz:
        raise HTTPException(404, "Business not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(biz, k, v)
    db.commit()
    db.refresh(biz)
    return biz


@router.delete("/businesses/{business_id}", status_code=204)
def admin_delete(business_id: int, db: Session = Depends(get_db)):
    biz = db.get(Business, business_id)
    if not biz:
        raise HTTPException(404, "Business not found")
    for model, cols in ((SavedOpportunity, [SavedOpportunity.business_id]),
                        (Inquiry, [Inquiry.sender_business_id, Inquiry.receiver_business_id])):
        for col in cols:
            for row in db.scalars(select(model).where(col == business_id)).all():
                db.delete(row)
    db.delete(biz)
    db.commit()


@router.post("/businesses/upload")
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(400, "Please upload a .csv file")
    content = await file.read()
    try:
        return csv_service.import_businesses(db, content)
    except csv_service.CSVError as exc:
        raise HTTPException(400, str(exc))


@router.get("/stats")
def admin_stats(db: Session = Depends(get_db)):
    count = lambda m, *w: db.scalar(select(func.count(m.id)).where(*w)) or 0
    return {
        "total_businesses": count(Business),
        "active_businesses": count(Business, Business.is_active.is_(True)),
        "total_users": count(User),
        "business_users": count(User, User.role == "business"),
        "total_inquiries": count(Inquiry),
        "pending_inquiries": count(Inquiry, Inquiry.status == "pending"),
        "saved_opportunities": count(SavedOpportunity),
    }


@router.get("/analytics")
def admin_analytics(db: Session = Depends(get_db)):
    businesses = db.scalars(select(Business)).all()
    inquiries = db.scalars(select(Inquiry)).all()
    users = db.scalars(select(User).where(User.role == "business")).all()
    by_industry = Counter(b.industry for b in businesses)
    by_city = Counter(b.city or "Unknown" for b in businesses)
    by_size = Counter(b.business_size for b in businesses)
    by_status = Counter(i.status for i in inquiries)
    signups = Counter(u.created_at.strftime("%Y-%m") for u in users)
    inq_month = Counter(i.created_at.strftime("%Y-%m") for i in inquiries)
    scores = [i.match_score for i in inquiries]
    bucket = Counter("80-100" if s >= 80 else "60-79" if s >= 60 else "40-59" if s >= 40 else "0-39" for s in scores)
    return {
        "businesses_by_industry": [{"name": k, "value": v} for k, v in by_industry.most_common()],
        "businesses_by_city": [{"name": k, "value": v} for k, v in by_city.most_common(10)],
        "businesses_by_size": [{"name": k, "value": v} for k, v in by_size.items()],
        "inquiries_by_status": [{"name": k, "value": v} for k, v in by_status.items()],
        "signups_by_month": [{"month": k, "value": v} for k, v in sorted(signups.items())],
        "inquiries_by_month": [{"month": k, "value": v} for k, v in sorted(inq_month.items())],
        "inquiry_match_scores": [{"range": r, "count": bucket.get(r, 0)} for r in ("0-39", "40-59", "60-79", "80-100")],
        "average_inquiry_match": round(sum(scores) / len(scores), 1) if scores else 0,
        "inquiry_acceptance_rate": round(
            (by_status.get("accepted", 0) + by_status.get("completed", 0)) / len(inquiries) * 100, 1
        ) if inquiries else 0,
    }
