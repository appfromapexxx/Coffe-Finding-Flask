import os
import time
import urllib.parse

import requests
from flask import Flask, render_template, request

API_URL = os.environ.get("CAFENOMAD_API_URL", "https://cafenomad.tw/api/v1.2/cafes")
CACHE_TTL = max(0, int(os.environ.get("CAFENOMAD_CACHE_TTL", "600")))
PER_PAGE = max(1, int(os.environ.get("CAFENOMAD_PER_PAGE", "24")))

# 精選咖啡主題圖片 (Unsplash)
COFFEE_IMAGES = [
    "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1442512595331-e89e73853f31?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1498804103079-a6351b050096?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1453614512568-c4024d13c247?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1485808191679-5f86510681a2?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1511920170033-f8396924c348?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1507133750040-4a8f57021571?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1517701550927-30cf4ba1dba5?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1559496417-e7f25cb247f3?w=400&h=300&fit=crop",
]

CITY_LABELS = {
    "taipei": "台北",
    "newtaipei": "新北",
    "keelung": "基隆",
    "taoyuan": "桃園",
    "hsinchu": "新竹",
    "miaoli": "苗栗",
    "taichung": "台中",
    "changhua": "彰化",
    "nantou": "南投",
    "yunlin": "雲林",
    "chiayi": "嘉義",
    "chiayicounty": "嘉義",
    "tainan": "台南",
    "kaohsiung": "高雄",
    "pingtung": "屏東",
    "yilan": "宜蘭",
    "hualien": "花蓮",
    "taitung": "台東",
    "penghu": "澎湖",
    "kinmen": "金門",
    "lienchiang": "連江",
}

CITY_SLUGS = {
    "台北": "taipei",
    "新北": "newtaipei",
    "基隆": "keelung",
    "桃園": "taoyuan",
    "新竹": "hsinchu",
    "苗栗": "miaoli",
    "台中": "taichung",
    "彰化": "changhua",
    "南投": "nantou",
    "雲林": "yunlin",
    "嘉義": "chiayi",
    "台南": "tainan",
    "高雄": "kaohsiung",
    "屏東": "pingtung",
    "宜蘭": "yilan",
    "花蓮": "hualien",
    "台東": "taitung",
    "澎湖": "penghu",
    "金門": "kinmen",
    "連江": "lienchiang",
}

_cache = {"data": None, "timestamp": 0.0}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-secret-key")


def normalize_location(text):
    if not text:
        return ""
    normalized = text.strip().replace("臺", "台")
    if normalized.endswith("市") or normalized.endswith("縣"):
        normalized = normalized[:-1]
    return normalized


def fetch_cafes():
    now = time.time()
    if _cache["data"] is not None and now - _cache["timestamp"] < CACHE_TTL:
        return _cache["data"]

    response = requests.get(
        API_URL,
        headers={"User-Agent": "Coffee-Finding-Flask"},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()

    if not isinstance(data, list):
        data = []

    _cache["data"] = data
    _cache["timestamp"] = now
    return data


def normalize_cafe(item):
    name = (item.get("name") or "").strip()
    address = (item.get("address") or "").strip()
    city = (item.get("city") or "").strip().lower()
    city_label = CITY_LABELS.get(city, city)

    latitude = (item.get("latitude") or "").strip()
    longitude = (item.get("longitude") or "").strip()
    map_query = f"{latitude},{longitude}" if latitude and longitude else address or name or "Taiwan"
    map_query_encoded = urllib.parse.quote(map_query)

    # 根據 ID 分配圖片（同一店家每次相同）
    cafe_id = item.get("id") or name
    image_index = hash(cafe_id) % len(COFFEE_IMAGES)
    image_url = COFFEE_IMAGES[image_index]

    return {
        "id": cafe_id,
        "name": name,
        "address": address,
        "city": city,
        "city_label": city_label,
        "wifi": item.get("wifi"),
        "seat": item.get("seat"),
        "quiet": item.get("quiet"),
        "cheap": item.get("cheap"),
        "socket": item.get("socket"),
        "limited_time": item.get("limited_time"),
        "standing_desk": item.get("standing_desk"),
        "mrt": (item.get("mrt") or "").strip(),
        "open_time": (item.get("open_time") or "").strip(),
        "url": (item.get("url") or "").strip(),
        "map_embed": f"https://www.google.com/maps?q={map_query_encoded}&output=embed",
        "map_link": f"https://www.google.com/maps/search/?api=1&query={map_query_encoded}",
        "initial": name[:1] if name else "C",
        "image": image_url,
    }


def matches_keyword(cafe, keyword):
    if not keyword:
        return True
    keyword_lower = keyword.lower()
    return (
        keyword_lower in (cafe.get("name") or "").lower()
        or keyword_lower in (cafe.get("address") or "").lower()
        or keyword_lower in (cafe.get("city_label") or "").lower()
    )


def matches_location(cafe, location):
    if not location:
        return True
    location = location.strip()
    location_lower = location.lower()
    address = cafe.get("address") or ""
    city = cafe.get("city") or ""

    if location in address:
        return True
    if location_lower and location_lower in address.lower():
        return True

    normalized = normalize_location(location)
    if normalized and normalized in address:
        return True

    slug = CITY_SLUGS.get(normalized) or CITY_SLUGS.get(location_lower)
    if slug and slug == city:
        return True

    if location_lower and location_lower in (cafe.get("city_label") or "").lower():
        return True

    return False


@app.route("/")
def index():
    keyword = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    error = ""

    # 取得頁碼，預設為第 1 頁
    try:
        page = max(1, int(request.args.get("page", "1")))
    except ValueError:
        page = 1

    try:
        raw_cafes = fetch_cafes()
    except Exception:
        raw_cafes = []
        error = "目前無法連線 Cafe Nomad API，請稍後再試。"

    cafes = [normalize_cafe(item) for item in raw_cafes]
    cafes = [
        cafe
        for cafe in cafes
        if matches_keyword(cafe, keyword) and matches_location(cafe, location)
    ]
    cafes.sort(key=lambda item: item.get("name") or "")

    # 分頁計算
    total = len(cafes)
    total_pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
    page = min(page, total_pages)  # 確保頁碼不超過總頁數

    start_idx = (page - 1) * PER_PAGE
    end_idx = start_idx + PER_PAGE
    paginated_cafes = cafes[start_idx:end_idx]

    return render_template(
        "index.html",
        cafes=paginated_cafes,
        keyword=keyword,
        location=location,
        total=total,
        error=error,
        page=page,
        total_pages=total_pages,
        per_page=PER_PAGE,
    )


if __name__ == "__main__":
    app.run(debug=True)
