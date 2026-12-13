# 琥珀健康飲食試算器

繁體中文 Flask 網站，依唯一餐點資料 CSV 提供熱量與偏好推薦、換搭、簡易營養摘要、外食指南及實用連結。體重、熱量、偏好與收藏只存放於使用者瀏覽器 `localStorage`。

## 資料來源與限制

餐點名稱、熱量、三大營養素、偏好及六大類組成均讀取 `data/第3組_琥珀健康飲食試算器_資料.csv`；不符合熱量範圍時不會虛構餐點。TDEE 為以體重、活動係數及 24 kcal/kg 的簡化參考估算，不是個人醫療建議。推薦以目標熱量上下 12% 或至少 45 kcal 範圍匹配。外食實際份量與烹調會影響營養值。

## 本機啟動

需安裝 Python 3.12。

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

瀏覽 `http://127.0.0.1:5000`。執行測試：

```bash
pytest
```

## Render 部署

1. 將此專案推送至 GitHub，保留 `data/` 目錄與 CSV。
2. Render 選擇 **New + → Web Service** 並連接 GitHub 儲存庫。
3. Root Directory 設為 `amber_web`（若儲存庫根目錄就是本專案則留空）。
4. Runtime 選 Python；Build Command 設 `pip install -r requirements.txt`。
5. Start Command 設 `gunicorn app:app`，建立 Web Service。
6. Render 會提供 `PORT`，本機啟動預設使用 5000；健康檢查路徑可填 `/api/health`。

本工具僅供一般健康成年人日常飲食參考，不做醫療診斷、不提供用藥建議，亦無法替代專業醫師或營養師指引。
