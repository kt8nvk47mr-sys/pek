"""Tests for negotiations API endpoints."""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from backend.main import app

client = TestClient(app, raise_server_exceptions=False)


class TestNegotiationsAPI:
    def test_list_opponents(self):
        response = client.get("/api/negotiations/opponents")
        assert response.status_code == 200
        assert 'opponents' in response.json()

    def test_list_negotiations(self):
        response = client.get("/api/negotiations/negotiations")
        assert response.status_code == 200
        assert 'negotiations' in response.json()

    def test_get_opponent_not_found(self):
        response = client.get("/api/negotiations/opponents/99999")
        assert response.status_code == 404
        assert 'detail' in response.json()

    def test_list_opponents_with_data(self):
        response = client.get("/api/negotiations/opponents")
        data = response.json()
        assert isinstance(data['opponents'], list)
