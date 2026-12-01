import os
import sys
import tempfile
from pathlib import Path

# Configure an isolated database BEFORE the app is imported.
_tmp = tempfile.mkdtemp(prefix="bizscout_test_")
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_tmp, 'test.db').as_posix()}"
os.environ["SECRET_KEY"] = "test-secret-key-for-unit-tests-only-1234567890"
os.environ["SEED_SAMPLE_DATA"] = "true"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


def _login(client, email, password):
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="session")
def admin_headers(client):
    return _login(client, "admin@bizscout.ai", "Admin@12345")


@pytest.fixture(scope="session")
def demo_headers(client):
    return _login(client, "demo@bizscout.ai", "Demo@12345")
