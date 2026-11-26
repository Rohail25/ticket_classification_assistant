from fastapi.testclient import TestClient
from api import app
from service import analyze_ticket, ModelUnavailableError
from schemas import ALLOWED_CATEGORIES

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_valid_ticket():
    response = client.post("/analyze", json={
        "ticket": "I cannot connect to campus Wi-Fi from my laptop.",
        "prompt_version": "v2"
    })
    assert response.status_code == 200
    body = response.json()
    assert body["category"] in ALLOWED_CATEGORIES
    assert body["summary"]
    assert body["needs_human_review"] is True

def test_blank_ticket_rejected():
    response = client.post("/analyze", json={"ticket": "   "})
    assert response.status_code == 422

def test_controlled_failure():
    response = client.post("/analyze", json={
        "ticket": "My laptop has a problem.",
        "simulate_failure": True
    })
    assert response.status_code == 503

def test_summary_one_sentence():
    result = analyze_ticket("My printer is stuck in the queue.", "v2")
    assert len(result.summary.split()) <= 35
    assert result.summary.count(".") <= 1
