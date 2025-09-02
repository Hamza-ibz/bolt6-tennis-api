from fastapi.testclient import TestClient
from app.main import app, MATCHES

client = TestClient(app)

def test_health_ok():
    r = client.get("/")
    assert r.status_code == 200
    payload = r.json()
    assert payload["status"] == "ok"
    assert payload["matches_loaded"] == len(MATCHES)
    assert "schema_errors" in payload  # present even if empty

def test_list_matches_basic():
    r = client.get("/matches")
    assert r.status_code == 200
    matches = r.json()
    assert isinstance(matches, list)
    assert any(m["match_code"] == "EXO-1001" for m in matches)

def test_get_match_ok():
    code = next(iter(MATCHES.keys()))
    r = client.get(f"/matches/{code}")
    assert r.status_code == 200
    data = r.json()
    assert data["match_code"] == code
    assert len(data["players"]) == 2

def test_get_match_not_found():
    r = client.get("/matches/NOPE-9999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Match not found"

def test_stats_points_sum_matches_rows():
    code, rows = next(iter(MATCHES.items()))
    r = client.get(f"/matches/{code}/stats")
    assert r.status_code == 200
    stats = r.json()
    total_points = sum(stats["points_won"].values())
    assert total_points == len(rows)

def test_players_endpoint_fields_and_values():
    code = next(iter(MATCHES.keys()))
    r = client.get(f"/matches/{code}/players")
    assert r.status_code == 200
    players = r.json()
    assert len(players) == 2
    for p in players:
        assert p["handedness"] in ("R", "L")
        assert isinstance(p["name"], str) and p["name"]
        assert isinstance(p["id"], str) and p["id"]
        assert isinstance(p["country"], str) and len(p["country"]) == 3
