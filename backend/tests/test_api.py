"""API tests: auth, RBAC, business, AI discovery, saved, inquiries, admin, CSV."""
import io

BIZ = {
    "name": "Test Packers", "industry": "Packaging", "description": "Makes boxes",
    "products_offered": "cartons, boxes", "services_offered": "", "needs": "kraft paper",
    "requirements": "", "city": "Bengaluru", "state": "Karnataka", "country": "India",
    "business_size": "small", "years_operating": 3, "annual_revenue_lakhs": 50,
}


def register(client, email, name="Test Packers"):
    return client.post("/api/auth/register", json={
        "full_name": "Test Owner", "email": email, "password": "Passw0rd1",
        "business": {**BIZ, "name": name}})


# ---- auth ------------------------------------------------------------------------------
def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_register_login_and_me(client):
    r = register(client, "owner1@example.com", "Owner One Co")
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["user"]["role"] == "business" and body["user"]["business_id"]
    assert register(client, "owner1@example.com", "Dup").status_code == 409
    login = client.post("/api/auth/login", json={"email": "owner1@example.com", "password": "Passw0rd1"})
    assert login.status_code == 200
    me = client.get("/api/users/me", headers={"Authorization": f"Bearer {login.json()['access_token']}"})
    assert me.json()["email"] == "owner1@example.com"


def test_login_rejects_bad_password(client):
    r = client.post("/api/auth/login", json={"email": "demo@bizscout.ai", "password": "wrong"})
    assert r.status_code == 401


def test_registration_is_simple_but_validated(client):
    bad = client.post("/api/auth/register", json={
        "full_name": "X", "email": "ab", "password": "abc", "business": {**BIZ}})
    assert bad.status_code == 422  # name, login id and password too short
    simple = client.post("/api/auth/register", json={
        "full_name": "Simple User", "email": "testuser", "password": "1234", "business": {**BIZ}})
    assert simple.status_code == 201, simple.text  # any username + short password is fine for the project
    assert client.post("/api/auth/login", json={"email": "TestUser", "password": "1234"}).status_code == 200
    dup = client.post("/api/auth/register", json={
        "full_name": "Simple User", "email": "testuser", "password": "1234", "business": {**BIZ}})
    assert dup.status_code == 409


def test_protected_routes_need_token(client):
    assert client.get("/api/users/me").status_code == 401
    assert client.get("/api/opportunities").status_code == 401
    assert client.get("/api/admin/stats").status_code == 401


def test_role_based_access(client, demo_headers, admin_headers):
    assert client.get("/api/admin/stats", headers=demo_headers).status_code == 403
    assert client.get("/api/opportunities", headers=admin_headers).status_code == 403
    assert client.get("/api/admin/stats", headers=admin_headers).status_code == 200


# ---- business ----------------------------------------------------------------------------
def test_business_profile_update_and_listing(client, demo_headers):
    me = client.get("/api/businesses/me", headers=demo_headers)
    assert me.status_code == 200 and me.json()["name"] == "GreenLeaf Organic Foods"
    up = client.put("/api/businesses/me", headers=demo_headers, json={"website": "https://new.example.com", "years_operating": 6})
    assert up.status_code == 200 and up.json()["years_operating"] == 6
    bad = client.put("/api/businesses/me", headers=demo_headers, json={"business_size": "gigantic"})
    assert bad.status_code == 422
    lst = client.get("/api/businesses?q=packaging&page_size=5", headers=demo_headers).json()
    assert lst["total"] >= 1 and len(lst["items"]) <= 5
    assert all(b["name"] != "GreenLeaf Organic Foods" for b in lst["items"])
    by_ind = client.get("/api/businesses?industry=Logistics", headers=demo_headers).json()
    assert by_ind["total"] >= 1 and all(b["industry"] == "Logistics" for b in by_ind["items"])
    assert client.get("/api/businesses/meta/filters", headers=demo_headers).json()["industries"]


# ---- AI discovery ---------------------------------------------------------------------------
def test_ai_discovery_is_ranked_and_explained(client, demo_headers):
    r = client.get("/api/opportunities?limit=20", headers=demo_headers)
    assert r.status_code == 200
    body = r.json()
    scores = [i["match_percentage"] for i in body["items"]]
    assert scores == sorted(scores, reverse=True) and len(scores) > 5
    assert body["weights"]["product_service"] == 0.35
    top = body["items"][0]
    assert set(top["factor_scores"]) == {"product_service", "industry", "location", "requirements", "business"}
    assert top["explanation"] and top["next_actions"] and top["relationship_type"]
    assert all(i["business"]["name"] != "GreenLeaf Organic Foods" for i in body["items"])


def test_discovery_filters_and_detail(client, demo_headers):
    hi = client.get("/api/opportunities?min_score=70", headers=demo_headers).json()
    assert all(i["match_percentage"] >= 70 for i in hi["items"])
    log = client.get("/api/opportunities?industry=Logistics", headers=demo_headers).json()
    assert log["items"] and all(i["business"]["industry"] == "Logistics" for i in log["items"])
    bid = hi["items"][0]["business"]["id"]
    d = client.get(f"/api/opportunities/{bid}", headers=demo_headers)
    assert d.status_code == 200 and d.json()["business"]["id"] == bid
    assert client.get("/api/opportunities/999999", headers=demo_headers).status_code == 404


# ---- saved ----------------------------------------------------------------------------------
def test_save_and_remove_opportunity(client, demo_headers):
    bid = client.get("/api/opportunities?limit=1", headers=demo_headers).json()["items"][0]["business"]["id"]
    r = client.post("/api/saved", headers=demo_headers, json={"business_id": bid, "notes": "call next week"})
    assert r.status_code == 201 and r.json()["match_score"] > 0
    assert client.post("/api/saved", headers=demo_headers, json={"business_id": bid}).status_code == 409
    assert any(s["business_id"] == bid for s in client.get("/api/saved", headers=demo_headers).json())
    flagged = client.get(f"/api/opportunities/{bid}", headers=demo_headers).json()
    assert flagged["is_saved"] is True
    assert client.delete(f"/api/saved/{bid}", headers=demo_headers).status_code == 204
    assert client.delete(f"/api/saved/{bid}", headers=demo_headers).status_code == 404


# ---- inquiries --------------------------------------------------------------------------------
def test_inquiry_lifecycle(client, demo_headers):
    other = register(client, "supplier@example.com", "Inquiry Target Packers").json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    target_id = other["user"]["business_id"]
    created = client.post("/api/inquiries", headers=demo_headers, json={
        "receiver_business_id": target_id, "subject": "Packaging quote", "message": "We need 5000 pouches monthly."})
    assert created.status_code == 201, created.text
    inq = created.json()
    assert inq["status"] == "pending" and inq["direction"] == "sent"
    dup = client.post("/api/inquiries", headers=demo_headers, json={
        "receiver_business_id": target_id, "subject": "Again", "message": "Duplicate pending message"})
    assert dup.status_code == 409
    # sender cannot accept their own inquiry
    assert client.patch(f"/api/inquiries/{inq['id']}/status", headers=demo_headers,
                        json={"status": "accepted"}).status_code == 403
    inbox = client.get("/api/inquiries?box=received", headers=other_headers).json()
    assert any(i["id"] == inq["id"] and i["direction"] == "received" for i in inbox)
    ok = client.patch(f"/api/inquiries/{inq['id']}/status", headers=other_headers,
                      json={"status": "accepted", "response_note": "Happy to talk"})
    assert ok.status_code == 200 and ok.json()["status"] == "accepted"
    done = client.patch(f"/api/inquiries/{inq['id']}/status", headers=demo_headers, json={"status": "completed"})
    assert done.json()["status"] == "completed"
    assert client.patch(f"/api/inquiries/{inq['id']}/status", headers=other_headers,
                        json={"status": "bogus"}).status_code == 422


def test_cannot_inquire_self_or_missing(client, demo_headers):
    me = client.get("/api/businesses/me", headers=demo_headers).json()["id"]
    assert client.post("/api/inquiries", headers=demo_headers, json={
        "receiver_business_id": me, "subject": "Self", "message": "talking to myself"}).status_code == 404


def test_business_dashboard(client, demo_headers):
    d = client.get("/api/dashboard", headers=demo_headers).json()
    assert d["stats"]["total_matches"] > 0 and d["top_matches"]
    assert 0 <= d["stats"]["profile_completeness"] <= 100
    assert d["score_distribution"] and d["matches_by_industry"]


# ---- admin ------------------------------------------------------------------------------------
def test_admin_business_crud_and_search(client, admin_headers):
    payload = {**BIZ, "name": "Admin Added Ltd", "city": "Pune", "state": "Maharashtra"}
    c = client.post("/api/admin/businesses", headers=admin_headers, json=payload)
    assert c.status_code == 201, c.text
    bid = c.json()["id"]
    assert client.post("/api/admin/businesses", headers=admin_headers, json=payload).status_code == 409
    u = client.put(f"/api/admin/businesses/{bid}", headers=admin_headers, json={"city": "Nagpur", "is_active": False})
    assert u.json()["city"] == "Nagpur" and u.json()["is_active"] is False
    s = client.get("/api/admin/businesses?q=Admin Added", headers=admin_headers).json()
    assert s["total"] == 1
    assert client.delete(f"/api/admin/businesses/{bid}", headers=admin_headers).status_code == 204
    assert client.delete(f"/api/admin/businesses/{bid}", headers=admin_headers).status_code == 404


def _csv(text):
    return {"file": ("upload.csv", io.BytesIO(text.encode()), "text/csv")}


def test_csv_upload_reports_invalid_rows(client, admin_headers):
    text = (
        "name,industry,city,business_size,years_operating,contact_email\n"
        "CSV Good One,Packaging,Delhi,small,4,a@b.com\n"
        ",Packaging,Delhi,small,4,a@b.com\n"
        "CSV Bad Size,Packaging,Delhi,giant,4,a@b.com\n"
        "CSV Bad Years,Packaging,Delhi,small,many,a@b.com\n"
        "CSV Bad Email,Packaging,Delhi,small,2,not-an-email\n"
        "CSV Good One,Packaging,Delhi,small,4,a@b.com\n"
        "CSV Good Two,Logistics,Delhi,medium,8,\n"
    )
    r = client.post("/api/admin/businesses/upload", headers=admin_headers, files=_csv(text))
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["total_rows"] == 7 and body["imported"] == 2 and body["skipped"] == 5
    rows = {i["row"]: i["errors"] for i in body["invalid_rows"]}
    assert set(rows) == {3, 4, 5, 6, 7}
    assert any("business_size" in e for e in rows[4])
    assert any("whole number" in e for e in rows[5])
    assert any("email" in e.lower() for e in rows[6])
    assert any("duplicated" in e for e in rows[7])
    again = client.post("/api/admin/businesses/upload", headers=admin_headers, files=_csv(text)).json()
    assert again["imported"] == 0  # all now exist


def test_csv_upload_rejects_bad_files(client, admin_headers, demo_headers):
    no_col = client.post("/api/admin/businesses/upload", headers=admin_headers, files=_csv("title,foo\nx,y\n"))
    assert no_col.status_code == 400 and "Missing required column" in no_col.json()["detail"]
    wrong_ext = client.post("/api/admin/businesses/upload", headers=admin_headers,
                            files={"file": ("a.txt", io.BytesIO(b"x"), "text/plain")})
    assert wrong_ext.status_code == 400
    assert client.post("/api/admin/businesses/upload", headers=demo_headers,
                       files=_csv("name,industry\nA,B\n")).status_code == 403
    empty = client.post("/api/admin/businesses/upload", headers=admin_headers, files=_csv("name,industry\n"))
    assert empty.status_code == 400


def test_admin_analytics_and_stats(client, admin_headers):
    s = client.get("/api/admin/stats", headers=admin_headers).json()
    assert s["total_businesses"] >= 38 and s["total_users"] >= 2
    a = client.get("/api/admin/analytics", headers=admin_headers).json()
    assert a["businesses_by_industry"] and a["businesses_by_size"] and "inquiries_by_status" in a
    assert sum(x["value"] for x in a["businesses_by_industry"]) == s["total_businesses"]


def test_quick_start_creates_business_without_login(client):
    r = client.post("/api/auth/quick-start", json={**BIZ, "name": "Random Chai Stall"})
    assert r.status_code == 201, r.text
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    assert client.get("/api/businesses/me", headers=h).json()["name"] == "Random Chai Stall"
    assert client.get("/api/opportunities", headers=h).status_code == 200
    assert client.get("/api/search", params={"q": "packaging"}, headers=h).status_code == 200
    assert client.post("/api/auth/quick-start", json={"name": "x"}).status_code == 422