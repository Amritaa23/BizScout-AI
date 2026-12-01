from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from .business import BusinessOut


class FactorScores(BaseModel):
    product_service: float
    industry: float
    location: float
    requirements: float
    business: float


class OpportunityOut(BaseModel):
    business: BusinessOut
    match_percentage: float
    factor_scores: FactorScores
    weighted_contributions: FactorScores
    explanation: list[str]
    compatibility_gaps: list[str]
    next_actions: list[str]
    relationship_type: str
    is_saved: bool = False


class OpportunityList(BaseModel):
    items: list[OpportunityOut]
    total: int
    weights: dict[str, float]


class SaveOpportunityIn(BaseModel):
    business_id: int
    notes: str = Field(default="", max_length=1000)


class SavedOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    business_id: int
    match_score: float
    notes: str
    created_at: datetime
    business: BusinessOut


class InquiryCreate(BaseModel):
    receiver_business_id: int
    subject: str = Field(min_length=3, max_length=200)
    message: str = Field(min_length=10, max_length=3000)


class InquiryStatusUpdate(BaseModel):
    status: str
    response_note: str = Field(default="", max_length=1000)


class InquiryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sender_business_id: int
    receiver_business_id: int
    subject: str
    message: str
    match_score: float
    status: str
    response_note: str
    created_at: datetime
    updated_at: datetime
    sender_name: str = ""
    receiver_name: str = ""
    direction: str = ""  # sent | received
