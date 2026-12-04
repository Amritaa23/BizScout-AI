"""Hybrid semantic search for BizScout AI.

Two signals are combined:
  * keyword score   - TF-IDF cosine on the domain-normalised vocabulary (exact + concept words)
  * semantic score  - Latent Semantic Analysis (TruncatedSVD of the TF-IDF matrix): businesses that use
                      related words in the same contexts end up close together even with no shared word
                      (e.g. "chilled transport" finds "cold chain delivery").

The query is also parsed: "large packaging suppliers in Karnataka with 5+ years" becomes the text
"packaging suppliers" plus hard filters (size, state, minimum years). A query that asks for buyers
("who needs ...", "customers for ...") searches what businesses NEED instead of what they offer.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.preprocessing import normalize

from .engine import _TOKEN, CONCEPT_LABELS, _stem, analyzer

W_KEYWORD, W_SEMANTIC = 0.45, 0.55
MIN_RELEVANCE = 0.14
SIZE_WORDS = ("micro", "small", "medium", "large")
_BUYER = re.compile(r"\b(buyers?|customers?|clients?|who needs?|who wants?|looking to buy|demand for|needing|that need)\b", re.I)
_YEARS = re.compile(r"(?:at least|minimum|min\.?|over|more than)\s*(\d{1,3})\+?\s*(?:years?|yrs?)|(\d{1,3})\s*\+\s*(?:years?|yrs?)", re.I)
_FILLER = re.compile(r"\b(in|near|around|at|from|based|located|with|having|that|are|is|for|who|find|show|me|companies|company|firms?|businesses|business|suppliers?|vendors?|providers?|of|and|the|a|an)\b", re.I)


@dataclass
class ParsedQuery:
    text: str
    intent: str = "offers"  # offers | needs
    cities: list[str] = field(default_factory=list)
    states: list[str] = field(default_factory=list)
    sizes: list[str] = field(default_factory=list)
    min_years: int | None = None

    def filters(self) -> dict:
        return {"cities": self.cities, "states": self.states, "sizes": self.sizes, "min_years": self.min_years}


def _calibrate(x):
    return 1 - np.exp(-6.0 * np.maximum(x, 0))


class SemanticIndex:
    def __init__(self, businesses: list):
        self.items = businesses
        self.n = len(businesses)
        self.cities = {b.city.lower(): b.city for b in businesses if b.city}
        self.states = {b.state.lower(): b.state for b in businesses if b.state}
        docs_offer = [f"{b.name} {b.industry} {b.description} {b.products_offered} {b.services_offered}" for b in businesses]
        docs_need = [f"{b.industry} {b.needs} {b.requirements}" for b in businesses]
        self.vec = TfidfVectorizer(analyzer=analyzer, sublinear_tf=True)
        self.vec.fit(docs_offer + docs_need + ["business"])
        self.features = np.array(self.vec.get_feature_names_out())
        self.display: dict[str, str] = {}
        for d in docs_offer + docs_need:
            for w in _TOKEN.findall(d.lower()):
                if w not in ENGLISH_STOP_WORDS:
                    self.display.setdefault(_stem(w), w)
        self.X = {"offers": self.vec.transform(docs_offer), "needs": self.vec.transform(docs_need)}
        comps = max(2, min(120, self.n - 1, len(self.features) - 1))
        self.svd = TruncatedSVD(n_components=comps, random_state=0)
        self.svd.fit(self.vec.transform(docs_offer + docs_need))
        self.Z = {k: normalize(self.svd.transform(v)) for k, v in self.X.items()}
        self.explained = float(self.svd.explained_variance_ratio_.sum())

    # ---- query understanding ---------------------------------------------------------------
    def parse(self, q: str) -> ParsedQuery:
        text = q.strip()
        pq = ParsedQuery(text="")
        if _BUYER.search(text):
            pq.intent = "needs"
            text = _BUYER.sub(" ", text)
        m = _YEARS.search(text)
        if m:
            pq.min_years = int(m.group(1) or m.group(2))
            text = _YEARS.sub(" ", text)
        for s in SIZE_WORDS:
            if re.search(rf"\b{s}\b", text, re.I):
                pq.sizes.append(s)
                text = re.sub(rf"\b{s}\b", " ", text, flags=re.I)
        lowered = f" {text.lower()} "
        for name in sorted(self.cities, key=len, reverse=True):
            if f" {name} " in lowered or f" {name}," in lowered:
                pq.cities.append(self.cities[name])
                text = re.sub(rf"\b{re.escape(name)}\b", " ", text, flags=re.I)
                lowered = f" {text.lower()} "
        for name in sorted(self.states, key=len, reverse=True):
            if f" {name} " in lowered:
                pq.states.append(self.states[name])
                text = re.sub(rf"\b{re.escape(name)}\b", " ", text, flags=re.I)
                lowered = f" {text.lower()} "
        cleaned = _FILLER.sub(" ", text)
        pq.text = re.sub(r"[^\w\s\-&]", " ", cleaned).strip()
        pq.text = re.sub(r"\s+", " ", pq.text)
        return pq

    def _readable(self, feat: str) -> str:
        if feat.startswith("c_"):
            return CONCEPT_LABELS.get(feat[2:], feat[2:])
        return " ".join(self.display.get(p, p) for p in feat.split("_"))

    def _passes(self, b, pq: ParsedQuery) -> bool:
        if pq.cities and b.city not in pq.cities:
            return False
        if pq.states and b.state not in pq.states:
            return False
        if pq.sizes and b.business_size not in pq.sizes:
            return False
        if pq.min_years is not None and b.years_operating < pq.min_years:
            return False
        return True

    # ---- search ------------------------------------------------------------------------------
    def search(self, q: str, limit: int = 20) -> dict:
        pq = self.parse(q)
        kind = pq.intent
        mask = np.array([self._passes(b, pq) for b in self.items])
        if pq.text:
            qv = self.vec.transform([pq.text])
            lex = np.asarray((self.X[kind] @ qv.T).todense()).ravel()
            qz = normalize(self.svd.transform(qv))
            sem = np.maximum(self.Z[kind] @ qz.T, 0).ravel() if qv.nnz else np.zeros(self.n)
            hybrid = W_KEYWORD * _calibrate(lex) + W_SEMANTIC * sem
            keep = mask & (hybrid >= MIN_RELEVANCE)
        else:  # filters only, e.g. "large companies in Pune"
            lex = sem = hybrid = np.zeros(self.n)
            qv = None
            keep = mask
        order = [i for i in np.argsort(-hybrid, kind="stable") if keep[i]][:limit]
        items = []
        for i in order:
            terms = []
            if qv is not None and qv.nnz:
                prod = self.X[kind][i].multiply(qv).toarray().ravel()
                for j in np.argsort(prod)[::-1][:3]:
                    if prod[j] > 0:
                        t = self._readable(self.features[j])
                        if t not in terms:
                            terms.append(t)
            items.append({
                "business": self.items[i],
                "relevance": round(float(hybrid[i]) * 100, 1) if pq.text else None,
                "keyword_score": round(float(_calibrate(lex[i])) * 100, 1),
                "semantic_score": round(float(sem[i]) * 100, 1),
                "match_type": "keyword" if lex[i] > 0.05 else "semantic" if pq.text else "filter",
                "matched_terms": terms,
            })
        return {
            "query": q,
            "interpreted": {"text": pq.text, "intent": "buyers (what businesses need)" if kind == "needs" else "suppliers (what businesses offer)",
                            "filters": pq.filters()},
            "total": int(keep.sum()),
            "items": items,
        }

    def similar(self, business_id: int, limit: int = 5) -> list[dict]:
        idx = next((i for i, b in enumerate(self.items) if b.id == business_id), None)
        if idx is None:
            return []
        sims = self.Z["offers"] @ self.Z["offers"][idx]
        out = []
        for i in np.argsort(-sims):
            if i == idx:
                continue
            out.append({"business": self.items[i], "similarity": round(float(max(sims[i], 0)) * 100, 1)})
            if len(out) >= limit:
                break
        return out
