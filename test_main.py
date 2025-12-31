# -*- coding: utf-8 -*-
"""
單元測試 - Coffee-Finding-Flask
使用 pytest 執行：uv run pytest
"""

import pytest
from main import (
    app,
    normalize_location,
    normalize_cafe,
    matches_keyword,
    matches_location,
    CITY_LABELS,
    CITY_SLUGS,
)


# ========== 測試 normalize_location ==========


def test_normalize_location_empty():
    """空字串應回傳空字串"""
    assert normalize_location("") == ""
    assert normalize_location(None) == ""


def test_normalize_location_removes_suffix():
    """移除「市」或「縣」後綴"""
    assert normalize_location("台北市") == "台北"
    assert normalize_location("新北市") == "新北"
    assert normalize_location("嘉義縣") == "嘉義"


def test_normalize_location_converts_tai():
    """「臺」應轉換為「台」"""
    assert normalize_location("臺北") == "台北"
    assert normalize_location("臺中市") == "台中"


def test_normalize_location_strips_whitespace():
    """移除前後空白"""
    assert normalize_location("  台北  ") == "台北"


# ========== 測試 normalize_cafe ==========


def test_normalize_cafe_basic():
    """基本咖啡廳資料正規化"""
    raw = {
        "id": "cafe001",
        "name": "測試咖啡",
        "address": "台北市中山區測試路1號",
        "city": "taipei",
        "wifi": 4.5,
        "seat": 4.0,
        "quiet": 3.5,
        "cheap": 3.0,
        "socket": "yes",
        "limited_time": "no",
        "standing_desk": "no",
        "mrt": "中山站",
        "open_time": "09:00-21:00",
        "url": "https://example.com",
        "latitude": "25.0523",
        "longitude": "121.5201",
    }
    result = normalize_cafe(raw)

    assert result["id"] == "cafe001"
    assert result["name"] == "測試咖啡"
    assert result["city"] == "taipei"
    assert result["city_label"] == "台北"
    assert result["initial"] == "測"
    assert result["mrt"] == "中山站"
    assert "google.com/maps" in result["map_embed"]
    assert "google.com/maps" in result["map_link"]


def test_normalize_cafe_missing_fields():
    """缺少欄位時應有預設值"""
    raw = {"name": "簡單咖啡"}
    result = normalize_cafe(raw)

    assert result["name"] == "簡單咖啡"
    assert result["address"] == ""
    assert result["city"] == ""
    assert result["initial"] == "簡"


def test_normalize_cafe_empty_name():
    """名稱為空時，initial 應為 'C'"""
    raw = {"name": ""}
    result = normalize_cafe(raw)
    assert result["initial"] == "C"


# ========== 測試 matches_keyword ==========


def test_matches_keyword_empty():
    """關鍵字為空時，應匹配所有"""
    cafe = {"name": "任意咖啡", "address": "任意地址", "city_label": "台北"}
    assert matches_keyword(cafe, "") is True
    assert matches_keyword(cafe, None) is True


def test_matches_keyword_by_name():
    """依名稱匹配"""
    cafe = {"name": "星巴克 民生店", "address": "台北市", "city_label": "台北"}
    assert matches_keyword(cafe, "星巴克") is True
    assert matches_keyword(cafe, "民生") is True
    assert matches_keyword(cafe, "不存在") is False


def test_matches_keyword_by_address():
    """依地址匹配"""
    cafe = {"name": "測試咖啡", "address": "台北市大安區忠孝東路", "city_label": "台北"}
    assert matches_keyword(cafe, "大安") is True
    assert matches_keyword(cafe, "忠孝") is True


def test_matches_keyword_case_insensitive():
    """關鍵字不區分大小寫"""
    cafe = {"name": "Starbucks", "address": "台北市", "city_label": "台北"}
    assert matches_keyword(cafe, "starbucks") is True
    assert matches_keyword(cafe, "STARBUCKS") is True


# ========== 測試 matches_location ==========


def test_matches_location_empty():
    """地點為空時，應匹配所有"""
    cafe = {"address": "任意地址", "city": "taipei", "city_label": "台北"}
    assert matches_location(cafe, "") is True
    assert matches_location(cafe, None) is True


def test_matches_location_by_address():
    """依地址內容匹配"""
    cafe = {"address": "台北市中山區南京東路", "city": "taipei", "city_label": "台北"}
    assert matches_location(cafe, "中山區") is True
    assert matches_location(cafe, "南京") is True


def test_matches_location_by_city_slug():
    """依城市代碼匹配"""
    cafe = {"address": "某地址", "city": "taichung", "city_label": "台中"}
    assert matches_location(cafe, "台中") is True
    assert matches_location(cafe, "台中市") is True


def test_matches_location_by_city_label():
    """依城市標籤匹配"""
    cafe = {"address": "某地址", "city": "kaohsiung", "city_label": "高雄"}
    assert matches_location(cafe, "高雄") is True


def test_matches_location_tai_conversion():
    """「臺」應能轉換為「台」後正確匹配"""
    cafe = {"address": "台北市中正區", "city": "taipei", "city_label": "台北"}
    assert matches_location(cafe, "臺北") is True


# ========== 測試 Flask 路由 ==========


@pytest.fixture
def client():
    """建立測試用 Flask 客戶端"""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index_route(client):
    """首頁應能正常載入"""
    response = client.get("/")
    assert response.status_code == 200
    assert "台灣咖啡地圖" in response.data.decode("utf-8")


def test_index_with_keyword(client):
    """帶關鍵字搜尋應正常運作"""
    response = client.get("/?q=測試")
    assert response.status_code == 200


def test_index_with_location(client):
    """帶地點搜尋應正常運作"""
    response = client.get("/?location=台北")
    assert response.status_code == 200


def test_index_with_both_params(client):
    """同時帶關鍵字與地點應正常運作"""
    response = client.get("/?q=咖啡&location=台中")
    assert response.status_code == 200


def test_index_with_page_param(client):
    """帶分頁參數應正常運作"""
    response = client.get("/?page=1")
    assert response.status_code == 200


def test_index_with_invalid_page(client):
    """無效頁碼應自動修正"""
    response = client.get("/?page=abc")
    assert response.status_code == 200
    response = client.get("/?page=-1")
    assert response.status_code == 200
    response = client.get("/?page=9999")
    assert response.status_code == 200


# ========== 測試常數定義 ==========


def test_city_labels_mapping():
    """城市代碼對應標籤應正確"""
    assert CITY_LABELS["taipei"] == "台北"
    assert CITY_LABELS["taichung"] == "台中"
    assert CITY_LABELS["kaohsiung"] == "高雄"


def test_city_slugs_mapping():
    """城市標籤對應代碼應正確"""
    assert CITY_SLUGS["台北"] == "taipei"
    assert CITY_SLUGS["台中"] == "taichung"
    assert CITY_SLUGS["高雄"] == "kaohsiung"
