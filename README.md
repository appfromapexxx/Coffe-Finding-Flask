# Coffee-Finding-Flask ☕

一個精美的 Flask 應用程式，透過 Cafe Nomad API 取得台灣咖啡廳資料，並以現代化介面與內嵌地圖顯示。

## ✨ 功能

- 🔍 關鍵字與地點搜尋（支援台灣所有城市）
- 📍 咖啡店清單（地址、座位/安靜/價格評分）
- 🗺️ 點選卡片彈出 Google Maps 互動地圖
- 🖼️ 精選咖啡主題縮圖（Unsplash）
- 📄 分頁功能，提升大量資料瀏覽體驗
- ⚡ 內建 API 快取，減少重複呼叫

## 🛠️ 技術棧

- Python 3.8+ / Flask
- Requests（HTTP 客戶端）
- Cafe Nomad API
- Bootstrap 5
- Unsplash（圖片來源）

## 🚀 開始使用

### 需求

- Python 3.8+
- [uv](https://github.com/astral-sh/uv)

### 安裝與啟動

```bash
# 建立虛擬環境並安裝依賴
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv sync

# 啟動應用程式
uv run python main.py
```

瀏覽器開啟 `http://127.0.0.1:5000`。

### 執行測試

```bash
uv run pytest
```

## ⚙️ 環境變數

| 變數名稱 | 預設值 | 說明 |
|---------|-------|------|
| `SECRET_KEY` | `dev-only-secret-key` | Flask 密鑰，正式環境請務必自訂 |
| `CAFENOMAD_API_URL` | `https://cafenomad.tw/api/v1.2/cafes` | API 端點 |
| `CAFENOMAD_CACHE_TTL` | `600` | 快取秒數 |
| `CAFENOMAD_PER_PAGE` | `24` | 每頁顯示數量 |

## 📁 專案結構

```text
Coffee-Finding-Flask/
├── main.py              # 應用程式入口
├── test_main.py         # 單元測試
├── templates/
│   └── index.html       # 前端介面
├── static/
│   └── style.css        # 自訂樣式
├── pyproject.toml       # 依賴設定
└── README.md
```

## 📸 截圖

![Screenshot](1.png)

## 📚 資料來源

- [Cafe Nomad API](https://cafenomad.tw/)
- [Unsplash](https://unsplash.com/)（咖啡主題圖片）

## 📝 授權

MIT License
