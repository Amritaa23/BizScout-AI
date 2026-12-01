"""BizScout AI matching engine.

Explainable weighted opportunity scoring:
    Product/service compatibility  35%
    Industry compatibility         25%
    Location compatibility         15%
    Requirements compatibility     15%
    Business compatibility         10%

NLP: TF-IDF (1-2 grams) over a domain-normalised vocabulary, cosine similarity between
what one business NEEDS and what the other OFFERS (and vice versa). Industry scoring uses
a value-chain complement map, so "similar" is not treated as "good": two packaging
manufacturers are competitors, whereas a packaging firm and a food producer are partners.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

from .lexicon import concept_for, industry_relationship

CONCEPT_LABELS = {
    "agri": "agricultural produce", "food": "food products", "logistics": "logistics and transport",
    "software": "software and IT", "health": "healthcare products", "chemical": "chemicals and polymers",
    "energy": "renewable energy", "textile": "textiles", "apparel": "apparel", "retail": "retail and distribution",
    "finance": "finance and accounting", "education": "training and education", "hospitality": "hospitality",
    "construction": "construction materials", "electronics": "electronics", "manufacturing": "manufacturing",
    "marketing": "marketing", "packaging": "packaging", "printing": "printing", "furniture": "furniture",
    "automotive": "automotive parts",
}
WEIGHTS: dict[str, float] = {
    "product_service": 0.35,
    "industry": 0.25,
    "location": 0.15,
    "requirements": 0.15,
    "business": 0.10,
}
SIZE_ORDER = {"micro": 0, "small": 1, "medium": 2, "large": 3}
_TOKEN = re.compile(r"[a-z][a-z\-]+")


def _stem(tok: str) -> str:
    for suf in ("ing", "ies", "es", "s"):
        if tok.endswith(suf) and len(tok) - len(suf) >= 4:
            return tok[: -len(suf)] + ("y" if suf == "ies" else "")
    return tok


def analyzer(text: str) -> list[str]:
    """Tokenise, drop stop-words, map domain terms to canonical concepts, add bigrams."""
    text = (text or "").lower().replace("&", " and ")
    raw = [t for t in _TOKEN.findall(text) if t not in ENGLISH_STOP_WORDS]
    toks: list[str] = []
    for t in raw:
        c = concept_for(t) or concept_for(_stem(t))
        toks.append(f"c_{c}" if c else _stem(t))
        if c:  # keep the specific word too so detail still counts
            toks.append(_stem(t))
    bigrams = [f"{a}_{b}" for a, b in zip(raw, raw[1:])]
    return toks + bigrams


@dataclass
class Profile:
    id: int
    name: str
    industry: str
    offers: str
    needs: str
    requirements: str
    profile_text: str
    city: str
    state: str
    country: str
    size: str
    years: int
    revenue: float
    raw: object = None


def profile_of(b) -> Profile:
    """Build an engine profile from an ORM Business (or any object/dict with the same fields)."""
    g = (lambda k, d="": b.get(k, d)) if isinstance(b, dict) else (lambda k, d="": getattr(b, k, d))
    offers = f"{g('products_offered')} {g('services_offered')}".strip()
    profile_text = f"{g('description')} {offers} {g('industry')} {g('business_size')}"
    return Profile(
        id=g("id", 0), name=g("name"), industry=g("industry"), offers=offers,
        needs=g("needs") or "", requirements=g("requirements") or "", profile_text=profile_text,
        city=(g("city") or "").strip(), state=(g("state") or "").strip(),
        country=(g("country") or "").strip(), size=(g("business_size") or "small").lower(),
        years=int(g("years_operating", 0) or 0), revenue=float(g("annual_revenue_lakhs", 0) or 0),
        raw=b,
    )


@dataclass
class MatchResult:
    business: object
    match_percentage: float
    factor_scores: dict[str, float]
    weighted_contributions: dict[str, float]
    explanation: list[str]
    compatibility_gaps: list[str]
    next_actions: list[str]
    relationship_type: str
    meta: dict = field(default_factory=dict)


def _calibrate(cos: float) -> float:
    """Raw TF-IDF cosine on short business text is small; map to a 0..1 relevance curve."""
    return float(1 - np.exp(-6.0 * max(cos, 0.0)))


class MatchingEngine:
    def __init__(self, profiles: list[Profile]):
        self.profiles = profiles
        self.index = {p.id: i for i, p in enumerate(profiles)}
        corpus: list[str] = []
        for p in profiles:
            corpus += [p.offers, p.needs, p.requirements, p.profile_text]
        self.vec = TfidfVectorizer(analyzer=analyzer, sublinear_tf=True, norm="l2")
        corpus.append("business")  # guarantees a non-empty vocabulary even for sparse profiles
        self.vec.fit(corpus)
        self.features = np.array(self.vec.get_feature_names_out())
        self.display: dict[str, str] = {}
        for c in corpus:
            for w in _TOKEN.findall((c or "").lower()):
                if w not in ENGLISH_STOP_WORDS:
                    self.display.setdefault(_stem(w), w)
        n = len(profiles)
        self.offers = self.vec.transform([p.offers for p in profiles]) if n else None
        self.needs = self.vec.transform([p.needs for p in profiles]) if n else None
        self.reqs = self.vec.transform([p.requirements for p in profiles]) if n else None
        self.text = self.vec.transform([p.profile_text for p in profiles]) if n else None

    # ---- helpers -----------------------------------------------------------------
    @staticmethod
    def _cos(a, b) -> float:
        return float(a.multiply(b).sum())  # rows are L2-normalised

    def _readable(self, feat: str) -> str:
        if feat.startswith("c_"):
            return CONCEPT_LABELS.get(feat[2:], feat[2:])
        return " ".join(self.display.get(part, part) for part in feat.split("_"))

    def _shared_terms(self, a, b, k: int = 4) -> list[str]:
        prod = a.multiply(b).toarray().ravel()
        idx = np.argsort(prod)[::-1][:k]
        out = []
        for i in idx:
            if prod[i] <= 0:
                continue
            term = self._readable(self.features[i])
            if term not in out:
                out.append(term)
        return out

    # ---- factor scorers -------------------------------------------------------------
    def product_service(self, i: int, j: int) -> tuple[float, dict]:
        fwd = self._cos(self.needs[i], self.offers[j])  # I need what they offer
        rev = self._cos(self.needs[j], self.offers[i])  # they need what I offer
        f, r = _calibrate(fwd), _calibrate(rev)
        score = 0.7 * max(f, r) + 0.3 * min(f, r)
        return score, {
            "fwd": f, "rev": r,
            "fwd_terms": self._shared_terms(self.needs[i], self.offers[j]),
            "rev_terms": self._shared_terms(self.needs[j], self.offers[i]),
        }

    def industry(self, p: Profile, q: Profile) -> tuple[float, str]:
        return industry_relationship(p.industry, q.industry)

    @staticmethod
    def location(p: Profile, q: Profile) -> tuple[float, str]:
        same = lambda a, b: a and b and a.lower() == b.lower()
        if same(p.city, q.city):
            return 1.0, "same city"
        if same(p.state, q.state):
            return 0.75, "same state"
        if same(p.country, q.country):
            return 0.5, "same country"
        return 0.2, "different countries"

    def requirements(self, i: int, j: int, p: Profile, q: Profile) -> tuple[float, list[str]]:
        """Concrete requirements (years, place, size) are verified directly; any remaining
        free text is compared to the other side's profile with TF-IDF similarity."""
        hard_pass, hard_total, fails = 0, 0, []
        for req_owner, cand, label in ((p, q, "your"), (q, p, "their")):
            pa, to, fl = _hard_checks(req_owner.requirements, cand, label)
            hard_pass += pa
            hard_total += to
            fails += fl
        directions = []
        if _soft_text(p.requirements):
            directions.append(_calibrate(self._cos(self.reqs[i], self.text[j])))
        if _soft_text(q.requirements):
            directions.append(_calibrate(self._cos(self.reqs[j], self.text[i])))
        parts = []
        if hard_total:
            parts.append((0.6 if directions else 1.0, hard_pass / hard_total))
        if directions:
            parts.append((0.4 if hard_total else 1.0, 0.3 + 0.7 * float(np.mean(directions))))
        if not parts:
            return 0.7, fails  # nothing demanded on either side: neutral-good
        return float(sum(w * s for w, s in parts) / sum(w for w, _ in parts)), fails

    @staticmethod
    def business(p: Profile, q: Profile) -> tuple[float, str]:
        sd = abs(SIZE_ORDER.get(p.size, 1) - SIZE_ORDER.get(q.size, 1))
        size_s = {0: 1.0, 1: 0.7, 2: 0.4}.get(sd, 0.2)
        years_s = 0.6 if not (p.years and q.years) else min(p.years, q.years) / max(p.years, q.years)
        years_s = 0.4 + 0.6 * years_s
        rev_s = 0.6 if not (p.revenue and q.revenue) else min(p.revenue, q.revenue) / max(p.revenue, q.revenue)
        rev_s = 0.3 + 0.7 * rev_s
        return 0.5 * size_s + 0.25 * years_s + 0.25 * rev_s, "similar scale" if sd <= 1 else "different scale"

    # ---- public API -----------------------------------------------------------------
    def score_pair(self, source_id: int, target_id: int) -> MatchResult:
        i, j = self.index[source_id], self.index[target_id]
        p, q = self.profiles[i], self.profiles[j]
        ps, ps_meta = self.product_service(i, j)
        ind, ind_label = self.industry(p, q)
        loc, loc_label = self.location(p, q)
        req, req_fails = self.requirements(i, j, p, q)
        biz, biz_label = self.business(p, q)

        factors = {
            "product_service": ps, "industry": ind, "location": loc,
            "requirements": req, "business": biz,
        }
        factor_scores = {k: round(v * 100, 1) for k, v in factors.items()}
        contributions = {k: round(WEIGHTS[k] * factors[k] * 100, 1) for k in factors}
        total = round(sum(WEIGHTS[k] * factors[k] for k in factors) * 100, 1)

        rel = _relationship(ps_meta, ind_label)
        explanation = _explain(p, q, factor_scores, ps_meta, ind_label, loc_label, biz_label, rel)
        gaps = _gaps(p, q, factor_scores, ps_meta, ind_label, loc_label, req_fails)
        actions = _actions(q, total, gaps, rel, ps_meta)
        return MatchResult(q.raw, total, factor_scores, contributions, explanation, gaps, actions, rel,
                           {"industry_relation": ind_label, "location_relation": loc_label})

    def rank(self, source_id: int, top_n: int | None = None, min_score: float = 0.0) -> list[MatchResult]:
        results = [
            self.score_pair(source_id, p.id)
            for p in self.profiles
            if p.id != source_id
        ]
        results = [r for r in results if r.match_percentage >= min_score]
        results.sort(key=lambda r: r.match_percentage, reverse=True)
        return results[:top_n] if top_n else results


# ---- requirement hard checks -----------------------------------------------------------
_YEARS = re.compile(r"(?:minimum|min\.?|at least|over|more than)\s*(\d{1,3})\+?\s*(?:years|yrs)", re.I)
_LOC = re.compile(r"(?:located in|based in|within|from|in)\s+([A-Z][A-Za-z]+(?:\s[A-Z][A-Za-z]+)?)")
_SIZES = ("micro", "small", "medium", "large")


def _soft_text(req: str) -> str:
    """Requirement text left over after removing the concrete clauses that _hard_checks verifies."""
    t = _YEARS.sub(" ", req or "")
    t = _LOC.sub(" ", t)
    t = re.sub(r"\b(micro|small|medium|large)\b", " ", t, flags=re.I)
    return t.strip() if len(analyzer(t)) >= 2 else ""


def _hard_checks(req: str, cand: Profile, label: str) -> tuple[int, int, list[str]]:
    """Check concrete, verifiable requirements. Returns (passed, total, failure messages)."""
    if not req or not req.strip():
        return 0, 0, []
    passed = total = 0
    fails: list[str] = []
    m = _YEARS.search(req)
    if m:
        total += 1
        need = int(m.group(1))
        if cand.years >= need:
            passed += 1
        else:
            fails.append(f"{cand.name} has {cand.years} yrs of operation; {label} requirement is {need}+ yrs")
    locs = [x for x in _LOC.findall(req)]
    known = {cand.city.lower(), cand.state.lower(), cand.country.lower()}
    locs = [x for x in locs if x.lower() not in ("india",) or True]
    if locs:
        total += 1
        if any(x.lower() in known for x in locs):
            passed += 1
        else:
            fails.append(f"{cand.name} is not located in {locs[0]} ({label} location requirement)")
    sizes = [s for s in _SIZES if re.search(rf"\b{s}\b", req, re.I)]
    if sizes:
        total += 1
        if cand.size in sizes:
            passed += 1
        else:
            fails.append(f"{cand.name} is a {cand.size} business; {label} requirement prefers {'/'.join(sizes)}")
    return passed, total, fails


# ---- explanation generation --------------------------------------------------------------
def _relationship(ps_meta: dict, ind_label: str) -> str:
    f, r = ps_meta["fwd"], ps_meta["rev"]
    if f >= 0.35 and r >= 0.35:
        return "Mutual partner"
    if f >= 0.35 and f > r:
        return "Potential supplier / service provider"
    if r >= 0.35:
        return "Potential customer / buyer"
    if ind_label == "same":
        return "Peer / collaboration"
    if ind_label in ("complementary", "horizontal"):
        return "Strategic partner"
    return "Exploratory contact"


def _explain(p, q, fs, ps_meta, ind_label, loc_label, biz_label, rel) -> list[str]:
    out = []
    if ps_meta["fwd"] >= 0.3 and ps_meta["fwd_terms"]:
        out.append(f"{q.name} offers {', '.join(ps_meta['fwd_terms'])}, which matches what {p.name} is looking for.")
    if ps_meta["rev"] >= 0.3 and ps_meta["rev_terms"]:
        out.append(f"{q.name} needs {', '.join(ps_meta['rev_terms'])}, which {p.name} can supply.")
    if not out:
        out.append("There is limited direct overlap between declared needs and offerings.")
    ind_text = {
        "complementary": f"{p.industry} and {q.industry} sit next to each other in the value chain.",
        "same": f"Both operate in {p.industry}; this is more a peer/collaboration than a supply link.",
        "horizontal": f"{q.industry} provides cross-industry services useful to a {p.industry} business.",
        "unrelated": f"{p.industry} and {q.industry} have no obvious value-chain link.",
        "unknown": "Industry information is incomplete.",
    }[ind_label]
    out.append(ind_text)
    out.append(f"Location: {loc_label} ({p.city or 'n/a'} vs {q.city or 'n/a'}).")
    if fs["requirements"] >= 70:
        out.append("Stated partnership requirements are largely satisfied on both sides.")
    out.append(f"Business profile: {biz_label} ({p.size} vs {q.size}).")
    out.append(f"Relationship type: {rel}.")
    return out


def _gaps(p, q, fs, ps_meta, ind_label, loc_label, req_fails) -> list[str]:
    gaps = []
    if fs["product_service"] < 40:
        gaps.append("Weak product/service fit: declared needs and offerings barely overlap.")
    if ind_label in ("unrelated", "same"):
        gaps.append("Industries are not complementary; expect competition or little commercial fit.")
    if loc_label in ("same country", "different countries"):
        gaps.append(f"Distance: {p.city or 'your location'} to {q.city or 'their location'} may raise logistics cost.")
    gaps += req_fails
    if abs(SIZE_ORDER.get(p.size, 1) - SIZE_ORDER.get(q.size, 1)) >= 2:
        gaps.append(f"Scale mismatch: {p.size} vs {q.size} business may struggle with order volumes or terms.")
    if not q.offers.strip():
        gaps.append(f"{q.name} has not listed products or services; ask for a catalogue.")
    return gaps


def _actions(q: Profile, total: float, gaps: list[str], rel: str, ps_meta: dict) -> list[str]:
    acts = []
    if total >= 70:
        acts.append(f"Send an inquiry to {q.name} now; this is a high-fit opportunity.")
        acts.append("Request a quotation or partnership proposal with pricing and lead times.")
    elif total >= 50:
        acts.append(f"Save {q.name} and send an introductory inquiry to test interest.")
        acts.append("Ask for a product catalogue or capability deck before committing.")
    else:
        acts.append(f"Keep {q.name} on a watch-list; revisit if your needs or offerings change.")
    if any("Distance" in g for g in gaps):
        acts.append("Check shipping or remote-delivery options and total landed cost.")
    if any("requirement" in g.lower() or "yrs" in g for g in gaps):
        acts.append("Clarify unmet requirements directly before investing time.")
    if rel == "Mutual partner":
        acts.append("Propose a reciprocal agreement (each side supplies the other).")
    acts.append("Schedule a 20-minute discovery call to validate fit.")
    return acts
