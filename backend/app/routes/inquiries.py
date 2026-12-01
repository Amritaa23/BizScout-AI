from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Business, Inquiry, User
from ..models.inquiry import INQUIRY_STATUSES
from ..schemas.opportunity import InquiryCreate, InquiryOut, InquiryStatusUpdate
from ..services import opportunity_service as svc
from ..utils.security import get_current_user, require_business_owner

router = APIRouter(prefix="/api/inquiries", tags=["Inquiries"])


def _out(inq: Inquiry, my_business_id: int | None) -> InquiryOut:
    out = InquiryOut.model_validate(inq)
    out.sender_name = inq.sender.name if inq.sender else ""
    out.receiver_name = inq.receiver.name if inq.receiver else ""
    out.direction = "sent" if inq.sender_business_id == my_business_id else "received"
    return out


@router.post("", response_model=InquiryOut, status_code=201)
def create_inquiry(payload: InquiryCreate, user: User = Depends(require_business_owner), db: Session = Depends(get_db)):
    me = user.business
    if not me:
        raise HTTPException(400, "Create your business profile first")
    target = db.get(Business, payload.receiver_business_id)
    if not target or not target.is_active or target.id == me.id:
        raise HTTPException(404, "Receiver business not found")
    dup = db.scalar(select(Inquiry).where(
        Inquiry.sender_business_id == me.id, Inquiry.receiver_business_id == target.id,
        Inquiry.status == "pending"))
    if dup:
        raise HTTPException(409, "You already have a pending inquiry with this business")
    inq = Inquiry(sender_business_id=me.id, receiver_business_id=target.id, subject=payload.subject.strip(),
                  message=payload.message.strip(), match_score=svc.score_between(db, me, target.id))
    db.add(inq)
    db.commit()
    db.refresh(inq)
    return _out(inq, me.id)


@router.get("", response_model=list[InquiryOut])
def list_inquiries(box: str = "all", status: str | None = None,
                   user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = select(Inquiry)
    my_id = user.business.id if user.business else None
    if user.role == "admin":
        pass
    elif my_id is None:
        return []
    elif box == "sent":
        stmt = stmt.where(Inquiry.sender_business_id == my_id)
    elif box == "received":
        stmt = stmt.where(Inquiry.receiver_business_id == my_id)
    else:
        stmt = stmt.where(or_(Inquiry.sender_business_id == my_id, Inquiry.receiver_business_id == my_id))
    if status:
        stmt = stmt.where(Inquiry.status == status)
    rows = db.scalars(stmt.order_by(Inquiry.created_at.desc())).all()
    return [_out(r, my_id) for r in rows]


@router.patch("/{inquiry_id}/status", response_model=InquiryOut)
def update_status(inquiry_id: int, payload: InquiryStatusUpdate,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    inq = db.get(Inquiry, inquiry_id)
    if not inq:
        raise HTTPException(404, "Inquiry not found")
    if payload.status not in INQUIRY_STATUSES:
        raise HTTPException(422, f"status must be one of {', '.join(INQUIRY_STATUSES)}")
    my_id = user.business.id if user.business else None
    is_admin = user.role == "admin"
    is_receiver = my_id == inq.receiver_business_id
    is_sender = my_id == inq.sender_business_id
    if not (is_admin or is_receiver or is_sender):
        raise HTTPException(403, "Not allowed to update this inquiry")
    if payload.status in ("accepted", "declined") and not (is_receiver or is_admin):
        raise HTTPException(403, "Only the receiving business can accept or decline")
    if payload.status in ("accepted", "declined") and inq.status != "pending":
        raise HTTPException(409, f"Inquiry is already {inq.status}")
    if payload.status == "completed" and inq.status != "accepted":
        raise HTTPException(409, "Only accepted inquiries can be completed")
    if payload.status == "pending":
        raise HTTPException(409, "Cannot revert an inquiry to pending")
    inq.status = payload.status
    if payload.response_note:
        inq.response_note = payload.response_note
    db.commit()
    db.refresh(inq)
    return _out(inq, my_id)
