from sqlalchemy import select
from sqlalchemy.orm import Session

from ..ai import MatchingEngine, WEIGHTS, profile_of
from ..models import Business, SavedOpportunity
from ..schemas.business import BusinessOut
from ..schemas.opportunity import FactorScores, OpportunityOut


def _to_out(result, saved_ids: set[int]) -> OpportunityOut:
    return OpportunityOut(
        business=BusinessOut.model_validate(result.business),
        match_percentage=result.match_percentage,
        factor_scores=FactorScores(**result.factor_scores),
        weighted_contributions=FactorScores(**result.weighted_contributions),
        explanation=result.explanation,
        compatibility_gaps=result.compatibility_gaps,
        next_actions=result.next_actions,
        relationship_type=result.relationship_type,
        is_saved=result.business.id in saved_ids,
    )


def build_engine(db: Session) -> MatchingEngine:
    businesses = db.scalars(select(Business).where(Business.is_active.is_(True))).all()
    return MatchingEngine([profile_of(b) for b in businesses])


def _saved_ids(db: Session, user_id: int) -> set[int]:
    return set(db.scalars(select(SavedOpportunity.business_id).where(SavedOpportunity.user_id == user_id)))


def discover(
    db: Session,
    user_id: int,
    source: Business,
    *,
    min_score: float = 0.0,
    industry: str | None = None,
    city: str | None = None,
    q: str | None = None,
    sort: str = "score",
    limit: int = 50,
) -> list[OpportunityOut]:
    engine = build_engine(db)
    if source.id not in engine.index:  # inactive source business: add it for scoring
        engine = MatchingEngine([*engine.profiles, profile_of(source)])
    results = engine.rank(source.id, min_score=min_score)
    if industry:
        results = [r for r in results if r.business.industry.lower() == industry.lower()]
    if city:
        results = [r for r in results if r.business.city.lower() == city.lower()]
    if q:
        ql = q.lower()
        results = [
            r for r in results
            if ql in f"{r.business.name} {r.business.description} {r.business.products_offered} "
                     f"{r.business.services_offered} {r.business.industry}".lower()
        ]
    if sort == "name":
        results.sort(key=lambda r: r.business.name.lower())
    saved = _saved_ids(db, user_id)
    return [_to_out(r, saved) for r in results[:limit]]


def detail(db: Session, user_id: int, source: Business, target_id: int) -> OpportunityOut | None:
    engine = build_engine(db)
    if source.id not in engine.index:
        engine = MatchingEngine([*engine.profiles, profile_of(source)])
    if target_id not in engine.index or target_id == source.id:
        return None
    return _to_out(engine.score_pair(source.id, target_id), _saved_ids(db, user_id))


def score_between(db: Session, source: Business, target_id: int) -> float:
    engine = build_engine(db)
    if source.id not in engine.index or target_id not in engine.index:
        return 0.0
    return engine.score_pair(source.id, target_id).match_percentage


__all__ = ["discover", "detail", "score_between", "WEIGHTS"]
