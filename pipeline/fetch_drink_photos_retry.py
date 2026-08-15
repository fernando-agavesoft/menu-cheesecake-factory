# -*- coding: utf-8 -*-
import json, os, time, requests

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE, "images", "bebidas")
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "menu-app-personal-project/1.0 (contact: fernando@agavesoft.com.mx)"}

# (idx, key, query) — retries for misses + fixes for bad/irrelevant matches from pass 1
RETRY_ITEMS = [
    (0, "COCONUT LIMEADE", "pina colada glass coconut"),
    (2, "PINEAPPLE PARADISE TEA", "pineapple iced tea glass"),
    (3, "SPANISH ICED TEA", "fruit iced tea glass"),
    (4, "JAMAICA CITRUS ICED TEA", "hibiscus iced tea glass"),
    (5, "HIBISCUS MINT FIZZ", "hibiscus mocktail glass"),
    (6, "PASSION MINT FIZZ", "passion fruit mocktail glass"),
    (7, "PINEAPPLE CHERRY LIMEADE", "pineapple juice glass"),
    (8, "CITRUS SPARKLER", "lemon lime soda glass"),
    (9, "TROPICAL GINGER COOLER", "ginger ale glass"),
    (12, "LIMONADAS_Tradicional", "glass of lemonade with ice photo"),
    (13, "LIMONADAS_Cucumber", "cucumber water glass mint"),
    (16, "TROPICAL SMOOTHIE", "mango smoothie glass"),
    (17, "FROZEN ICED MANGO", "mango smoothie drink"),
    (19, "ARNOLD PALMER", "iced tea lemonade glass"),
    (21, "REFRESCOS DE LATA", "soda can"),
    (23, "AGUA EMBOTELLADA CIEL", "bottle of mineral water"),
    (24, "AGUA MINERALIZADA CIEL", "sparkling water glass"),
    (33, "CARAMEL ROYALE MACCHIATO", "caramel latte cup"),
    (38, "MALTEADA_VAINILLA", "vanilla milkshake glass"),
    (40, "OREO MILKSHAKE", "cookies and cream milkshake glass"),
]

def search_commons(query, limit=8):
    params = {
        "action": "query", "list": "search",
        "srsearch": f"filetype:bitmap {query}",
        "srnamespace": 6, "srlimit": limit, "format": "json",
    }
    r = requests.get(API, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return [it["title"] for it in r.json().get("query", {}).get("search", [])]

def get_image_info(title, width=640):
    params = {
        "action": "query", "titles": title, "prop": "imageinfo",
        "iiprop": "url|size|extmetadata", "iiurlwidth": width, "format": "json",
    }
    r = requests.get(API, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    pages = r.json().get("query", {}).get("pages", {})
    for _, page in pages.items():
        infos = page.get("imageinfo")
        if infos:
            return infos[0]
    return None

BAD_KEYWORDS = ["painting", "attributed to", "google art project", "cookery", "spoon"]

with open(os.path.join(BASE, "bebidas_photo_map.json"), encoding="utf-8") as f:
    results = json.load(f)

for idx, key, query in RETRY_ITEMS:
    picked = None
    try:
        titles = search_commons(query)
        for title in titles:
            if not title.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            if any(b in title.lower() for b in BAD_KEYWORDS):
                continue
            info = get_image_info(title)
            if not info:
                continue
            w = info.get("thumbwidth") or info.get("width") or 0
            if w < 300:
                continue
            picked = {"title": title, "url": info.get("thumburl") or info.get("url"), "license": (info.get("extmetadata") or {}).get("LicenseShortName", {}).get("value", "?")}
            break
    except Exception as e:
        print(idx, key, "ERROR", e)
    if not picked:
        print(idx, key, "-> STILL NO MATCH for query:", query)
        continue
    fname = f"{idx:02d}_{key}.jpg".replace(" ", "_").replace("/", "-")
    dest = os.path.join(OUT_DIR, fname)
    try:
        img_resp = requests.get(picked["url"], headers=HEADERS, timeout=20)
        img_resp.raise_for_status()
        with open(dest, "wb") as f:
            f.write(img_resp.content)
        results[str(idx)] = {"key": key, "query": query, "file": fname, "title": picked["title"], "license": picked["license"]}
        print(idx, key, "->", picked["title"], "(", picked["license"], ")")
    except Exception as e:
        print(idx, key, "DOWNLOAD ERROR", e)
    time.sleep(0.3)

with open(os.path.join(BASE, "bebidas_photo_map.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)

missing = [i for i in range(41) if str(i) not in results or not results[str(i)]]
print("\nStill missing:", missing)
