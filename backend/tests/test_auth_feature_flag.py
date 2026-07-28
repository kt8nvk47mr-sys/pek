"""Tests for AUTH_REQUIRED feature flag."""
import os
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def app():
    """Create a fresh FastAPI app for testing."""
    from backend.main import app
    return app


@pytest.fixture
def client(app):
    return TestClient(app)


def _login_token(client: TestClient) -> str:
    """Get a valid JWT token by logging in."""
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


class TestAuthDisabled:
    """When AUTH_REQUIRED=false (default), all endpoints are open."""

    def test_purchases_no_token(self, client):
        resp = client.get("/api/purchases/")
        assert resp.status_code == 200

    def test_quality_no_token(self, client):
        resp = client.get("/api/quality/")
        assert resp.status_code == 200

    def test_suppliers_no_token(self, client):
        resp = client.get("/api/suppliers/")
        assert resp.status_code == 200

    def test_analytics_no_token(self, client):
        resp = client.get("/api/analytics/price-trend")
        assert resp.status_code == 200

    def test_inventory_no_token(self, client):
        resp = client.get("/api/inventory/")
        assert resp.status_code == 200

    def test_pricing_formulas_no_token(self, client):
        resp = client.get("/api/pricing/formulas")
        assert resp.status_code == 200

    def test_auth_endpoint_always_open(self, client):
        """Login endpoint is always accessible."""
        resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
        assert resp.status_code == 200


class TestAuthEnabled:
    """When AUTH_REQUIRED=true, data endpoints require Bearer token."""

    @pytest.fixture(autouse=True)
    def enable_auth(self):
        with patch.dict(os.environ, {"AUTH_REQUIRED": "true"}):
            yield

    def test_purchases_no_token_401(self, client):
        resp = client.get("/api/purchases/")
        assert resp.status_code == 401

    def test_quality_no_token_401(self, client):
        resp = client.get("/api/quality/")
        assert resp.status_code == 401

    def test_suppliers_no_token_401(self, client):
        resp = client.get("/api/suppliers/")
        assert resp.status_code == 401

    def test_analytics_no_token_401(self, client):
        resp = client.get("/api/analytics/price-trend")
        assert resp.status_code == 401

    def test_inventory_no_token_401(self, client):
        resp = client.get("/api/inventory/")
        assert resp.status_code == 401

    def test_pricing_formulas_no_token_401(self, client):
        resp = client.get("/api/pricing/formulas")
        assert resp.status_code == 401

    def test_purchases_with_token_200(self, client):
        token = _login_token(client)
        resp = client.get("/api/purchases/", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200

    def test_quality_with_token_200(self, client):
        token = _login_token(client)
        resp = client.get("/api/quality/", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200

    def test_suppliers_with_token_200(self, client):
        token = _login_token(client)
        resp = client.get("/api/suppliers/", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200

    def test_analytics_with_token_200(self, client):
        token = _login_token(client)
        resp = client.get("/api/analytics/price-trend", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200

    def test_auth_endpoint_always_open(self, client):
        """Login endpoint is always accessible even with AUTH_REQUIRED=true."""
        resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
        assert resp.status_code == 200

    def test_health_always_open(self, client):
        """Health endpoint is not a data endpoint — always open."""
        resp = client.get("/api/health")
        assert resp.status_code == 200

    def test_invalid_token_401(self, client):
        resp = client.get("/api/purchases/", headers={"Authorization": "Bearer invalid-token"})
        assert resp.status_code == 401
