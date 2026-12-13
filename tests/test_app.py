"""涵蓋 API 健康檢查、輸入防呆、推薦與換搭的系統測試。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import app


def test_health():
    assert app.test_client().get("/api/health").json == {"ok": True}


def test_normal_input():
    r = app.test_client().post("/api/recommend", json={"weight": 60, "calories": 550})
    assert r.status_code == 200 and r.json["meal"]["name"]


def test_low_boundary_warning():
    r = app.test_client().post("/api/recommend", json={"weight": 60, "calories": 250})
    assert r.status_code == 200 and "勿過度節食" in r.json["warning"]


def test_zero_weight_error():
    assert app.test_client().post("/api/recommend", json={"weight": 0, "calories": 500}).status_code == 400


def test_blank_or_zero_calories_error():
    c = app.test_client()
    assert c.post("/api/recommend", json={"weight": 60, "calories": ""}).status_code == 400
    assert c.post("/api/recommend", json={"weight": 60, "calories": 0}).status_code == 400


def test_weight_over_300():
    r = app.test_client().post("/api/recommend", json={"weight": 301, "calories": 500})
    assert r.status_code == 400 and "合理的體重" in r.json["error"]


def test_no_matching_meals():
    assert app.test_client().post("/api/recommend", json={"weight": 60, "calories": 2000}).status_code == 404


def test_preference_and_swap():
    c, body = app.test_client(), {"weight": 60, "calories": 520, "category": "豆"}
    first = c.post("/api/recommend", json=body)
    assert first.status_code == 200 and first.json["meal"]["category"] == "豆"
    second = c.post("/api/recommend", json={**body, "exclude": [first.json["meal"]["name"]]})
    assert second.status_code == 200 and second.json["meal"]["name"] != first.json["meal"]["name"]
