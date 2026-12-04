"""Value-chain discovery.

Builds a directed supplier -> customer graph over the whole directory: an edge A -> B exists when what A
OFFERS matches what B NEEDS (TF-IDF cosine, calibrated). On that graph we can answer three questions that a
plain ranked list cannot:

  * Upstream / downstream chains - multi-hop paths such as  Farm -> Food maker -> Retailer
  * Needs coverage               - for every need a business lists, who in the directory can supply it, or
                                   a clear "no supplier found" gap
  * Network insights (admin)     - hub businesses and which needs the directory cannot serve at all
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

import numpy as np

EDGE_MIN = 0.55      # calibrated score needed for a supply link
COVERED_MIN = 0.45   # a need counts as covered if the best supplier scores at least this


def _cal(x):
    return 1 - np.exp(-6.0 * np.maximum(x, 0))


def split_phrases(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"[,;]", text or "") if len(p.strip()) >= 3]


class ChainFinder:
    def __init__(self, engine):
        self.e = engine
        n = len(engine.profiles)
        if n == 0:
            self.out = self.inc = None
            return
        S = (engine.offers @ engine.needs.T).tocsr()
        S.setdiag(0)
        S.eliminate_zeros()
        S.data = _cal(S.data)
        S.data[S.data < EDGE_MIN] = 0
        S.eliminate_zeros()
        self.out = S            # row i supplies column j
        self.inc = S.T.tocsr()  # row j is supplied by column i

    # ---- helpers ---------------------------------------------------------------------------
    def _node(self, i):
        p = self.e.profiles[i]
        return {"id": p.id, "name": p.name, "industry": p.industry, "city": p.city}

    def _edge(self, supplier, customer, score):
        terms = self.e._shared_terms(self.e.offers[supplier], self.e.needs[customer], 3)
        return {"supplier": self._node(supplier), "customer": self._node(customer),
                "score": round(float(score) * 100, 1), "terms": terms}

    # ---- multi-hop chains --------------------------------------------------------------------
    def chains(self, source_id: int, direction: str = "both", depth: int = 3, beam: int = 5, limit: int = 8) -> list[dict]:
        if self.out is None or source_id not in self.e.index:
            return []
        s = self.e.index[source_id]
        result = []
        for d in ("up", "down"):
            if direction not in ("both", d):
                continue
            mat = self.inc if d == "up" else self.out
            frontier = [([s], [])]
            found = []
            for _ in range(depth):
                nxt = []
                for nodes, ws in frontier:
                    row = mat.getrow(nodes[-1])
                    for o in np.argsort(row.data)[::-1][:beam]:
                        n = int(row.indices[o])
                        if n not in nodes:
                            nxt.append((nodes + [n], ws + [float(row.data[o])]))
                nxt.sort(key=lambda x: _score(x[1]), reverse=True)
                frontier = nxt[: beam * beam]
                found += frontier
            found.sort(key=lambda x: _score(x[1]), reverse=True)
            per_end, per_first, kept = Counter(), Counter(), []
            for nodes, ws in found:
                if per_end[nodes[-1]] >= 1 or per_first[nodes[1]] >= 3:
                    continue  # keep the list diverse: distinct endpoints, at most 3 chains per first partner
                per_end[nodes[-1]] += 1
                per_first[nodes[1]] += 1
                kept.append((nodes, ws))
                if len(kept) >= limit:
                    break
            for nodes, ws in kept:
                ordered = nodes[::-1] if d == "up" else nodes  # always show supplier -> ... -> customer
                wsd = ws[::-1] if d == "up" else ws
                edges = [self._edge(ordered[k], ordered[k + 1], wsd[k]) for k in range(len(ordered) - 1)]
                result.append({
                    "direction": d, "hops": len(edges), "score": round(_score(ws) * 100, 1),
                    "nodes": [self._node(i) for i in ordered], "edges": edges,
                })
        result.sort(key=lambda r: r["score"], reverse=True)
        return result

    # ---- needs / demand coverage ---------------------------------------------------------------
    def needs_coverage(self, source_id: int, top: int = 3) -> list[dict]:
        if source_id not in self.e.index:
            return []
        s = self.e.index[source_id]
        out = []
        for phrase in split_phrases(self.e.profiles[s].needs):
            v = self.e.vec.transform([phrase])
            sims = _cal(np.asarray((self.e.offers @ v.T).todense()).ravel())
            sims[s] = 0
            best = np.argsort(sims)[::-1][:top]
            sup = [{"business": self._node(int(j)), "score": round(float(sims[j]) * 100, 1),
                    "terms": self.e._shared_terms(self.e.offers[int(j)], v, 3)} for j in best if sims[j] >= 0.25]
            out.append({"need": phrase, "covered": bool(len(best) and sims[best[0]] >= COVERED_MIN),
                        "best_score": round(float(sims[best[0]]) * 100, 1) if len(best) else 0.0, "suppliers": sup})
        return out

    def demand_for_offers(self, source_id: int, top: int = 3) -> list[dict]:
        if source_id not in self.e.index:
            return []
        s = self.e.index[source_id]
        out = []
        for phrase in split_phrases(self.e.profiles[s].offers):
            v = self.e.vec.transform([phrase])
            sims = _cal(np.asarray((self.e.needs @ v.T).todense()).ravel())
            sims[s] = 0
            best = np.argsort(sims)[::-1][:top]
            out.append({"offer": phrase, "buyers_found": int((sims >= COVERED_MIN).sum()),
                        "buyers": [{"business": self._node(int(j)), "score": round(float(sims[j]) * 100, 1)}
                                   for j in best if sims[j] >= 0.25]})
        return out

    # ---- directory-wide insights -----------------------------------------------------------------
    def network_insights(self, hubs: int = 10, examples: int = 12) -> dict:
        n = len(self.e.profiles)
        if n == 0 or self.out is None:
            return {"businesses": 0, "supply_links": 0, "needs_total": 0, "needs_covered": 0, "coverage_rate": 0,
                    "hubs": [], "uncovered_by_industry": [], "uncovered_examples": []}
        deg_out = np.asarray((self.out > 0).sum(axis=1)).ravel()
        deg_in = np.asarray((self.out > 0).sum(axis=0)).ravel()
        hub_idx = np.argsort(-(deg_out + deg_in))[:hubs]
        phrases, owners = [], []
        for i, p in enumerate(self.e.profiles):
            for ph in split_phrases(p.needs):
                phrases.append(ph)
                owners.append(i)
        covered = 0
        by_ind = defaultdict(lambda: [0, 0])
        weak = []
        if phrases:
            V = self.e.vec.transform(phrases)
            M = _cal(np.asarray((V @ self.e.offers.T).todense()))
            for r, i in enumerate(owners):
                M[r, i] = 0
            best = M.max(axis=1)
            for r, i in enumerate(owners):
                ind = self.e.profiles[i].industry
                by_ind[ind][0] += 1
                if best[r] >= COVERED_MIN:
                    covered += 1
                else:
                    by_ind[ind][1] += 1
                    weak.append((float(best[r]), r))
            weak.sort()
        return {
            "businesses": n, "supply_links": int(self.out.nnz),
            "needs_total": len(phrases), "needs_covered": covered,
            "coverage_rate": round(100 * covered / len(phrases), 1) if phrases else 0,
            "hubs": [{**self._node(int(i)), "suppliers": int(deg_in[i]), "customers": int(deg_out[i])} for i in hub_idx],
            "uncovered_by_industry": sorted(
                ({"industry": k, "needs": v[0], "uncovered": v[1]} for k, v in by_ind.items() if v[1]),
                key=lambda x: -x["uncovered"])[:12],
            "uncovered_examples": [{"business": self.e.profiles[owners[r]].name, "need": phrases[r], "best_supplier_score": round(b * 100, 1)}
                                   for b, r in weak[:examples]],
        }


def _score(ws: list[float]) -> float:
    """Geometric mean of the link strengths, with a small bonus for longer (more informative) chains."""
    gm = math.exp(sum(math.log(max(w, 1e-6)) for w in ws) / len(ws))
    return min(1.0, gm * (1 + 0.03 * (len(ws) - 1)))
