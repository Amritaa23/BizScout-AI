from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

BUSINESS_SIZES = ("micro", "small", "medium", "large")


class BusinessBase(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    industry: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=3000)
    products_offered: str = Field(default="", max_length=2000)
    services_offered: str = Field(default="", max_length=2000)
    needs: str = Field(default="", max_length=2000)
    requirements: str = Field(default="", max_length=2000)
    city: str = Field(default="", max_length=100)
    state: str = Field(default="", max_length=100)
    country: str = Field(default="India", max_length=100)
    business_size: str = "small"
    years_operating: int = Field(default=0, ge=0, le=300)
    annual_revenue_lakhs: float = Field(default=0.0, ge=0)
    website: str = Field(default="", max_length=255)
    contact_email: str = Field(default="", max_length=255)
    contact_phone: str = Field(default="", max_length=40)

    @field_validator("business_size")
    @classmethod
    def valid_size(cls, v: str) -> str:
        v = v.strip().lower()
        if v not in BUSINESS_SIZES:
            raise ValueError(f"business_size must be one of {', '.join(BUSINESS_SIZES)}")
        return v

    @field_validator("contact_email")
    @classmethod
    def valid_email(cls, v: str) -> str:
        v = v.strip()
        if v and ("@" not in v or "." not in v.split("@")[-1]):
            raise ValueError("contact_email is not a valid email address")
        return v

    @field_validator("name", "industry")
    @classmethod
    def strip_text(cls, v: str) -> str:
        return v.strip()


class BusinessCreate(BusinessBase):
    pass


class BusinessUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    industry: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None
    products_offered: str | None = None
    services_offered: str | None = None
    needs: str | None = None
    requirements: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    business_size: str | None = None
    years_operating: int | None = Field(default=None, ge=0, le=300)
    annual_revenue_lakhs: float | None = Field(default=None, ge=0)
    website: str | None = None
    contact_email: str | None = None
    contact_phone: str | None = None
    is_active: bool | None = None

    @field_validator("business_size")
    @classmethod
    def valid_size(cls, v):
        if v is None:
            return v
        v = v.strip().lower()
        if v not in BUSINESS_SIZES:
            raise ValueError(f"business_size must be one of {', '.join(BUSINESS_SIZES)}")
        return v


class BusinessOut(BusinessBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class BusinessList(BaseModel):
    items: list[BusinessOut]
    total: int
    page: int
    page_size: int


class RegisterBusiness(BaseModel):
    """Combined registration: user account + business profile in one request."""

    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    business: BusinessCreate

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one letter and one number")
        return v
