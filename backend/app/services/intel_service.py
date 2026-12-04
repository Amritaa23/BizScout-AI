"""Cached AI state shared by all requests.

Fitting TF-IDF + LSA + the supply graph for hundreds of businesses is the expensive part of every AI request, so
it is done once and reused until the directory changes. A cheap signature (count, newest updated_at, id sum of the
active businesses) detects any create / edit / delete / CSV import / (de)activation and triggers a rebuild.
"""
from __future__ import annotations

import threading
from types import SimpleNamespace

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..ai import MatchingEngine, profile_of
from ..ai.chains import ChainFinder
from ..ai.semantic import SemanticIndex
from ..models import Business

_lock = threading.Lock()
_state: dict = {"key": None, "engine": None, "chains": None, "semantic": None, "snapshots": []}


def _snapshot(b: Business) -> SimpleNamespace:
    return SimpleNamespace(**{c.name: getattr(b, c.name) for c in Business.__table__.columns})


def _key(db: Session):
    cnt, newest, ids = db.execute(
        select(func.count(Business.id), func.max(Business.updated_at), func.coalesce(func.sum(Business.id), 0))
        .where(Business.is_active.is_(True))
    ).one()
    return (str(db.get_bind().url), cnt, str(newest), ids)


def _fresh(db: Session) -> dict:
    key = _key(db)
    with _lock:
        if _state["key"] != key:
            rows = db.scalars(select(Business).where(Business.is_active.is_(True)).order_by(Business.id)).all()
            snaps = [_snapshot(b) for b in rows]
            _state.update(key=key, snapshots=snaps, engine=MatchingEngine([profile_of(s) for s in snaps]),
                          chains=None, semantic=None)
        return _state


def get_engine(db: Session) -> MatchingEngine:
    return _fresh(db)["engine"]


def get_chains(db: Session) -> ChainFinder:
    st = _fresh(db)
    with _lock:
        if st["chains"] is None:
            st["chains"] = ChainFinder(st["engine"])
        return st["chains"]


def get_semantic(db: Session) -> SemanticIndex:
    st = _fresh(db)
    with _lock:
        if st["semantic"] is None:
            st["semantic"] = SemanticIndex(st["snapshots"])
        return st["semantic"]


def reset():
    with _lock:
        _state.update(key=None, engine=None, chains=None, semantic=None, snapshots=[])
