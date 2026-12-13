"""琥珀健康飲食試算器 Flask 應用程式。"""
import csv
import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DATA_PATH = Path(__file__).resolve().parent / "data" / "第3組_琥珀健康飲食試算器_資料.csv"
ACTIVITIES = {"1.2", "1.375", "1.55", "1.725"}


def load_meals():
    """以 app.py 的相對路徑載入唯一餐點 CSV。"""
    with DATA_PATH.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def validate_inputs(payload):
    """檢查輸入內容與允許的範圍。"""
    try:
        weight, calories = float(payload.get("weight", "")), float(payload.get("calories", ""))
    except (ValueError, TypeError):
        return None, "體重與單餐熱量請輸入有效數字。"
    if weight <= 0 or calories <= 0:
        return None, "體重與單餐熱量必須大於 0。"
    if weight > 300:
        return None, "請輸入合理的體重數值！"
    activity = str(payload.get("activity", "1.2"))
    category = str(payload.get("category", "全部"))
    if activity not in ACTIVITIES:
        return None, "請選擇有效的活動度。"
    if category not in {"全部", "豆", "魚", "蛋", "蛋肉", "全穀", "蔬菜"}:
        return None, "請選擇有效的偏好類別。"
    return {"weight": weight, "calories": calories, "activity": float(activity), "category": category}, None


def recommend_meals(meals, calories, category="全部", exclude=None):
    """從真實資料篩選相近熱量且符合偏好的餐點。"""
    exclude = set(exclude or [])
    found = [m for m in meals if (category == "全部" or m["偏好類別"] == category)
             and abs(float(m["總熱量(kcal)"]) - calories) <= max(45, calories * .12)
             and m["套餐名稱"] not in exclude]
    return sorted(found, key=lambda m: abs(float(m["總熱量(kcal)"]) - calories))


def build_nutrition_summary(meal, values):
    """建立 TDEE 參考、熱量比例與營養素摘要。"""
    tdee = round(values["weight"] * 24 * values["activity"])
    protein = float(meal["蛋白質(g)"])
    return {"tdee": tdee, "meal_ratio": round(float(meal["總熱量(kcal)"]) / tdee * 100, 1),
            "protein_portions": round(protein / 7, 1), "protein": protein,
            "carbs": float(meal["碳水化合物(g)" ]), "fat": float(meal["脂肪(g)" ])}


def serialize_meal(meal, values):
    """將 CSV 餐點欄位整理成前端使用物件。"""
    part_keys = ["全穀雜糧類", "豆魚蛋肉類", "蔬菜類", "水果類", "乳品類", "油脂與堅果種子類"]
    return {"name": meal["套餐名稱"], "category": meal["偏好類別"], "calories": float(meal["總熱量(kcal)" ]),
            "tip": meal["衛福部國健署營養小秘訣"], "parts": {k: meal[k] for k in part_keys},
            "nutrition": build_nutrition_summary(meal, values)}


@app.get("/api/health")
def health():
    """Render 健康檢查端點。"""
    return jsonify(ok=True)


@app.post("/api/recommend")
def api_recommend():
    """驗證試算請求，回傳推薦及錯誤提示。"""
    payload = request.get_json(silent=True) or {}
    values, error = validate_inputs(payload)
    if error:
        return jsonify(error=error), 400
    warning = "建議勿過度節食，以免影響健康。" if values["calories"] < 300 else ""
    matches = recommend_meals(load_meals(), values["calories"], values["category"], payload.get("exclude", []))
    if not matches:
        return jsonify(error="查無符合餐點，請調整熱量目標或偏好。", warning=warning), 404
    return jsonify(meal=serialize_meal(matches[0], values), warning=warning, alternatives=len(matches))


@app.get("/")
def index():
    """顯示主頁，類別以 CSV 實際資料為準。"""
    return render_template("index.html", categories=sorted({m["偏好類別"] for m in load_meals()}))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
