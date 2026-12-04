"""Semantic search, value-chain discovery and engine cache."""
from app.services import intel_service


def test_dataset_is_large(client, admin_headers):
    r = client.get("/api/admin/stats", headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["total_businesses"] >= 400


def test_search_requires_login(client):
    assert client.get("/api/search", params={"q": "packaging"}).status_code == 401


def test_keyword_and_semantic_search(client, demo_headers):
    j = client.get("/api/search", params={"q": "solar panel installation"}, headers=demo_headers).json()
    assert j["total"] > 0
    assert j["items"][0]["business"]["industry"] == "Renewable Energy"
    assert j["items"][0]["matched_terms"]
    scores = [i["relevance"] for i in j["items"]]
    assert scores == sorted(scores, reverse=True)


def test_natural_language_filters_are_parsed_and_applied(client, demo_headers):
    j = client.get("/api/search", params={"q": "large packaging companies in Tamil Nadu with 2+ years"}, headers=demo_headers).json()
    f = j["interpreted"]["filters"]
    assert f["sizes"] == ["large"] and f["states"] == ["Tamil Nadu"] and f["min_years"] == 2
    j2 = client.get("/api/search", params={"q": "logistics companies in Karnataka with 3+ years"}, headers=demo_headers).json()
    assert j2["total"] > 0 and all(i["business"]["state"] == "Karnataka" and i["business"]["years_operating"] >= 3 for i in j2["items"])
    for i in j["items"]:
        b = i["business"]
        assert b["business_size"] == "large" and b["state"] == "Tamil Nadu" and b["years_operating"] >= 2


def test_buyer_intent_searches_needs(client, demo_headers):
    j = client.get("/api/search", params={"q": "customers for corrugated cartons"}, headers=demo_headers).json()
    assert j["interpreted"]["intent"].startswith("buyers")
    assert j["total"] > 0


def test_nonsense_query_returns_nothing(client, demo_headers):
    assert client.get("/api/search", params={"q": "zzzz qqqq"}, headers=demo_headers).json()["items"] == []


def test_similar_businesses(client, demo_headers):
    first = client.get("/api/search", params={"q": "cold chain logistics"}, headers=demo_headers).json()["items"][0]["business"]
    j = client.get(f"/api/search/similar/{first['id']}", headers=demo_headers).json()["items"]
    assert len(j) == 5 and all(x["business"]["id"] != first["id"] for x in j)
    assert j[0]["similarity"] >= j[-1]["similarity"]


def test_value_chains_are_valid_paths(client, demo_headers):
    j = client.get("/api/chains/me", headers=demo_headers).json()
    assert j["chains"]
    me = j["business"]["id"]
    for ch in j["chains"]:
        ids = [n["id"] for n in ch["nodes"]]
        assert len(ids) == len(set(ids)) and me in ids and ch["hops"] == len(ids) - 1
        for k, e in enumerate(ch["edges"]):  # supplier -> customer, consecutive
            assert e["supplier"]["id"] == ids[k] and e["customer"]["id"] == ids[k + 1]
    assert {c["direction"] for c in j["chains"]} == {"up", "down"}
    assert j["needs_coverage"] and all("covered" in n for n in j["needs_coverage"])


def test_chain_direction_filter(client, demo_headers):
    j = client.get("/api/chains/me", params={"direction": "down", "depth": 2}, headers=demo_headers).json()
    assert j["chains"] and all(c["direction"] == "down" and c["hops"] <= 2 for c in j["chains"])
    assert client.get("/api/chains/me", params={"direction": "sideways"}, headers=demo_headers).status_code == 422


def test_network_insights_admin_only(client, admin_headers, demo_headers):
    assert client.get("/api/chains/network", headers=demo_headers).status_code == 403
    j = client.get("/api/chains/network", headers=admin_headers).json()
    assert j["businesses"] >= 400 and j["supply_links"] > 0 and 0 <= j["coverage_rate"] <= 100 and j["hubs"]


def test_engine_cache_reused_and_invalidated(client, admin_headers, demo_headers, monkeypatch):
    client.get("/api/opportunities", headers=demo_headers)
    built = []
    orig = intel_service.MatchingEngine
    monkeypatch.setattr(intel_service, "MatchingEngine", lambda p: built.append(1) or orig(p))
    client.get("/api/opportunities", headers=demo_headers)
    client.get("/api/search", params={"q": "packaging"}, headers=demo_headers)
    assert built == []  # cache hit: nothing refitted
    r = client.post("/api/admin/businesses", headers=admin_headers, json={
        "name": "Cache Probe Traders", "industry": "Retail", "products_offered": "tea", "city": "Pune", "state": "Maharashtra"})
    assert r.status_code in (200, 201), r.text
    j = client.get("/api/search", params={"q": "Cache Probe Traders"}, headers=demo_headers).json()
    assert built and any(i["business"]["name"] == "Cache Probe Traders" for i in j["items"])
