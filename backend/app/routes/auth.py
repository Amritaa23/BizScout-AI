import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Business, User
from ..schemas.auth import Token, UserOut, UserUpdate
from ..schemas.business import BusinessCreate, RegisterBusiness
from ..utils.security import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api", tags=["Authentication"])


class LoginIn(BaseModel):
    email: str
    password: str


def user_out(user: User) -> UserOut:
    out = UserOut.model_validate(user)
    out.business_id = user.business.id if user.business else None
    return out


def _token_response(user: User) -> Token:
    return Token(access_token=create_access_token(user), user=user_out(user))


@router.post("/auth/register", response_model=Token, status_code=201)
def register(payload: RegisterBusiness, db: Session = Depends(get_db)):
    """Register a business owner account together with the business profile."""
    email = payload.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email/username already exists")
    user = User(full_name=payload.full_name.strip(), email=email,
                hashed_password=hash_password(payload.password), role="business")
    db.add(user)
    db.flush()
    biz_data = payload.business.model_dump()
    if not biz_data.get("contact_email") and "@" in email:
        biz_data["contact_email"] = email
    db.add(Business(owner_id=user.id, **biz_data))
    db.commit()
    db.refresh(user)
    return _token_response(user)


@router.post("/auth/quick-start", response_model=Token, status_code=201)
def quick_start(payload: BusinessCreate, db: Session = Depends(get_db)):
    """Project/demo mode: create a business and sign in instantly, with no username or password.

    A hidden guest account (random login id and password) owns the new business, so every feature
    (AI matches, search, saved items, inquiries) works exactly as for a registered user.
    """
    login_id = f"guest-{secrets.token_hex(4)}"
    user = User(full_name=payload.name.strip(), email=login_id,
                hashed_password=hash_password(secrets.token_urlsafe(12)), role="business")
    db.add(user)
    db.flush()
    db.add(Business(owner_id=user.id, **payload.model_dump()))
    db.commit()
    db.refresh(user)
    return _token_response(user)


@router.post("/auth/login", response_model=Token)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.strip().lower()))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is disabled")
    return _token_response(user)


@router.post("/auth/token", include_in_schema=True, summary="OAuth2 form login (Swagger Authorize)")
def login_form(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form.username.strip().lower()))
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    return {"access_token": create_access_token(user), "token_type": "bearer"}


@router.get("/users/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user_out(user)


@router.put("/users/me", response_model=UserOut)
def update_me(payload: UserUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.full_name:
        user.full_name = payload.full_name.strip()
    if payload.password:
        if not any(c.isalpha() for c in payload.password) or not any(c.isdigit() for c in payload.password):
            raise HTTPException(422, "Password must contain at least one letter and one number")
        user.hashed_password = hash_password(payload.password)
    db.commit()
    db.refresh(user)
    return user_out(user)