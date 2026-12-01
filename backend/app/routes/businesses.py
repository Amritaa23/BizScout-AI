from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Business, User
from ..schemas.business import BusinessCreate, BusinessList, BusinessOut, BusinessUpdate
from ..utils.security import get_current_user, require_business_owner

router = APIRouter(prefix="/api/businesses", tags=["Businesses"])


def apply_filters(stmt, q, industry, city, size, active_only=True):
    if active_only:
        stmt = stmt.where(Business.is_active.is_(True))
    if q:
        like = f"%{q.lower()}%"
        stmt = stmt.where(or_(
            func.lower(Business.name).like(like), func.lower(Business.description).like(like),
            func.lower(Business.products_offered).like(like), func.lower(Business.services_offered).like(like),
            func.lower(Business.industry).like(like), func.lower(Business.city).like(like),
        ))
    if industry:
        stmt = stmt.where(func.lower(Business.industry) == industry.lower())
    if city:
        stmt = stmt.where(func.lower(Business.city) == city.lower())
    if size:
        stmt = stmt.where(Business.business_size == size.lower())
    return stmt


@router.get("", response_model=BusinessList)
def list_businesses(
    q: str | None = None, industry: str | None = None, city: str | None = None, size: str | None = None,
    page: int = Query(1, ge=1), page_size: int = Query(12, ge=1, le=100),
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    stmt = apply_filters(select(Business), q, industry, city, size)
    if user.business:
        stmt = stmt.where(Business.id != user.business.id)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.scalars(stmt.order_by(Business.name).offset((page - 1) * page_size).limit(page_size)).all()
    return BusinessList(items=items, total=total, page=page, page_size=page_size)


@router.get("/meta/filters")
def filter_options(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    industries = db.scalars(select(Business.industry).where(Business.is_active.is_(True)).distinct()).all()
    cities = db.scalars(select(Business.city).where(Business.is_active.is_(True), Business.city != "").distinct()).all()
    return {"industries": sorted(industries), "cities": sorted(cities), "sizes": ["micro", "small", "medium", "large"]}


@router.get("/me", response_model=BusinessOut)
def my_business(user: User = Depends(require_business_owner)):
    if not user.business:
        raise HTTPException(404, "No business profile found")
    return user.business


@router.post("/me", response_model=BusinessOut, status_code=201)
def create_my_business(payload: BusinessCreate, user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    if user.business:
        raise HTTPException(409, "You already have a business profile")
    biz = Business(owner_id=user.id, **payload.model_dump())
    db.add(biz)
    db.commit()
    db.refresh(biz)
    return biz


@router.put("/me", response_model=BusinessOut)
def update_my_business(payload: BusinessUpdate, user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    biz = user.business
    if not biz:
        raise HTTPException(404, "No business profile found")
    data = payload.model_dump(exclude_unset=True)
    data.pop("is_active", None)  # only admins toggle visibility
    for k, v in data.items():
        setattr(biz, k, v)
    db.commit()
    db.refresh(biz)
    return biz


@router.get("/{business_id}", response_model=BusinessOut)
def get_business(business_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    biz = db.get(Business, business_id)
    if not biz or (not biz.is_active and user.role != "admin"):
        raise HTTPException(404, "Business not found")
    return biz
