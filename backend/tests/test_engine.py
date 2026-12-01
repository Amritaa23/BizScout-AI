"""Unit tests for the BizScout AI matching engine (no database needed)."""
import pytest

from app.ai import WEIGHTS, MatchingEngine, profile_of
from app.ai.engine import analyzer
from app.ai.lexicon import canonical_industry, industry_relationship


def biz(id, name, industry, **kw):
    base = dict(id=id, name=name, industry=industry, description="", products_offered="", services_offered="",
                needs="", requirements="", city="Bengaluru", state="Karnataka", country="India",
                business_size="small", years_operating=5, annual_revenue_lakhs=100)
    base.update(kw)
    return base


@pytest.fixture
def engine():
    data = [
        biz(1, "Snack Co", "Food & Beverage", products_offered="millet snacks",
            needs="eco-friendly pouches and cartons for packaging"),
        biz(2, "PackRight", "Packaging", products_offered="biodegradable pouches, corrugated cartons",
            needs="printing inks"),
        biz(3, "Chip Fab", "Electronics", products_offered="semiconductor chips", city="Chennai",
            state="Tamil Nadu", needs="sensors"),
        biz(4, "Rival Snacks", "Food & Beverage", products_offered="namkeen snacks", needs="flour"),
        biz(5, "Far Pack", "Packaging", products_offered="cartons and boxes", city="Delhi", state="Delhi",
            business_size="large", years_operating=40, annual_revenue_lakhs=9000),
    ]
    return MatchingEngine([profile_of(b) for b in data])


def test_weights_match_specification():
    assert WEIGHTS == {"product_service": 0.35, "industry": 0.25, "location": 0.15,
                       "requirements": 0.15, "business": 0.10}
    assert sum(WEIGHTS.values()) == pytest.approx(1.0)


def test_analyzer_maps_synonyms_to_concepts():
    assert "c_packaging" in analyzer("corrugated cartons")
    assert "c_packaging" in analyzer("food-grade pouches")
    assert "c_logistics" in analyzer("freight transport")


def test_industry_relationships():
    assert canonical_industry("Food & Beverage") == "food"
    assert industry_relationship("Packaging", "Food & Beverage")[1] == "complementary"
    assert industry_relationship("Packaging", "Packaging")[1] == "same"
    assert industry_relationship("Packaging", "Marketing")[1] == "horizontal"
    assert industry_relationship("Furniture", "Chemicals")[1] in ("unrelated", "complementary")


def test_complementary_ranks_above_unrelated_and_competitor(engine):
    ranked = {r.business["id"]: r for r in engine.rank(1)}
    assert ranked[2].match_percentage > ranked[3].match_percentage
    assert ranked[2].match_percentage > ranked[4].match_percentage
    assert engine.rank(1)[0].business["id"] == 2


def test_scores_are_bounded_and_sum_of_contributions_equals_total(engine):
    for r in engine.rank(1):
        assert 0 <= r.match_percentage <= 100
        assert all(0 <= v <= 100 for v in r.factor_scores.values())
        assert sum(r.weighted_contributions.values()) == pytest.approx(r.match_percentage, abs=0.6)


def test_location_scoring(engine):
    same_city = engine.score_pair(1, 2).factor_scores["location"]
    other_state = engine.score_pair(1, 3).factor_scores["location"]
    other_city_same_country = engine.score_pair(1, 5).factor_scores["location"]
    assert same_city == 100.0
    assert other_state == other_city_same_country == 50.0


def test_requirement_hard_checks_flag_gaps():
    a = biz(1, "Buyer", "Food & Beverage", requirements="minimum 10 years operating, located in Karnataka")
    b = biz(2, "Young Seller", "Packaging", years_operating=2, city="Chennai", state="Tamil Nadu")
    r = MatchingEngine([profile_of(a), profile_of(b)]).score_pair(1, 2)
    assert r.factor_scores["requirements"] < 50
    assert any("10+ yrs" in g for g in r.compatibility_gaps)
    assert any("not located in Karnataka" in g for g in r.compatibility_gaps)


def test_explanations_gaps_and_actions_present(engine):
    best = engine.score_pair(1, 2)
    assert best.explanation and best.next_actions and best.relationship_type
    assert any("pack" in e.lower() for e in best.explanation)
    worst = engine.score_pair(1, 3)
    assert worst.compatibility_gaps
    assert any("watch-list" in a for a in worst.next_actions)


def test_empty_profiles_do_not_crash():
    e = MatchingEngine([profile_of(biz(1, "A", "X")), profile_of(biz(2, "B", "Y"))])
    r = e.score_pair(1, 2)
    assert 0 <= r.match_percentage <= 100
    assert MatchingEngine([]).profiles == []
