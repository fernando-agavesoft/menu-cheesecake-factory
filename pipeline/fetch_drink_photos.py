# -*- coding: utf-8 -*-
import json, os, time, requests

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE, "images", "bebidas")
os.makedirs(OUT_DIR, exist_ok=True)

API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "menu-app-personal-project/1.0 (contact: fernando@agavesoft.com.mx)"}

ITEMS = [
    (0, "COCONUT LIMEADE", "coconut lime mocktail glass"),
    (1, "SUNRISE ORANGE ICED TEA", "orange iced tea glass"),
    (2, "PINEAPPLE PARADISE TEA", "pineapple iced tea glass tropical"),
    (3, "SPANISH ICED TEA", "apple pear iced tea glass"),
    (4, "JAMAICA CITRUS ICED TEA", "hibiscus jamaica iced tea glass red"),
    (5, "HIBISCUS MINT FIZZ", "hibiscus mint sparkling drink glass"),
    (6, "PASSION MINT FIZZ", "passion fruit mint sparkling drink glass"),
    (7, "PINEAPPLE CHERRY LIMEADE", "pineapple cherry limeade glass"),
    (8, "CITRUS SPARKLER", "citrus sparkling drink glass lemon lime"),
    (9, "TROPICAL GINGER COOLER", "ginger tropical drink glass"),
    (10, "LIMONADAS_Strawberry", "strawberry lemonade glass"),
    (11, "LIMONADAS_Raspberry", "raspberry lemonade glass"),
    (12, "LIMONADAS_Tradicional", "glass of lemonade lemon"),
    (13, "LIMONADAS_Cucumber", "cucumber lemonade glass mint"),
    (14, "LIMONADAS_Grapefruit", "grapefruit juice glass pink"),
    (15, "STRAWBERRY FRUIT SMOOTHIE", "strawberry smoothie glass"),
    (16, "TROPICAL SMOOTHIE", "tropical smoothie glass mango"),
    (17, "FROZEN ICED MANGO", "frozen mango smoothie glass"),
    (18, "NARANJADA", "orangeade glass orange drink"),
    (19, "ARNOLD PALMER", "arnold palmer iced tea lemonade glass"),
    (20, "REFRESCOS", "soft drink glass ice cubes"),
    (21, "REFRESCOS DE LATA", "soda can ice"),
    (22, "TOPO CHICO", "sparkling mineral water bottle"),
    (23, "AGUA EMBOTELLADA CIEL", "bottled water glass"),
    (24, "AGUA MINERALIZADA CIEL", "sparkling water glass bubbles"),
    (25, "JUGO NATURAL DE NARANJA", "fresh orange juice glass"),
    (26, "TE HELADO NEGRO FRESCO", "glass of iced tea lemon"),
    (27, "JUGO DE MANZANA FRIO", "glass of apple juice"),
    (28, "CAFE LATTE", "caffe latte art cup"),
    (29, "CAPPUCCINO", "cappuccino cup foam art"),
    (30, "CAFE MOCHA", "cafe mocha whipped cream"),
    (31, "ESPRESSO", "espresso shot cup"),
    (32, "ESPRESSO AMERICANO", "black coffee cup americano"),
    (33, "CARAMEL ROYALE MACCHIATO", "caramel macchiato latte cup"),
    (34, "FACTORY HOT CHOCOLATE", "hot chocolate mug whipped cream"),
    (35, "CAFE AMERICANO", "black coffee cup"),
    (36, "TE NEGRO Y DE HIERBAS", "cup of hot black tea"),
    (37, "MALTEADA_CHOCOLATE", "chocolate milkshake glass"),
    (38, "MALTEADA_VAINILLA", "vanilla milkshake glass"),
    (39, "MALTEADA_FRESA", "strawberry milkshake glass"),
    (40, "OREO MILKSHAKE", "oreo cookies milkshake glass"),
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

results = {}
for idx, key, query in ITEMS:
    picked = None
    try:
        titles = search_commons(query)
        for title in titles:
            if not title.lower().endswith((".jpg", ".jpeg", ".png")):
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
        print(idx, key, "-> NO MATCH for query:", query)
        results[idx] = None
        continue
    fname = f"{idx:02d}_{key}.jpg".replace(" ", "_").replace("/", "-")
    dest = os.path.join(OUT_DIR, fname)
    try:
        img_resp = requests.get(picked["url"], headers=HEADERS, timeout=20)
        img_resp.raise_for_status()
        with open(dest, "wb") as f:
            f.write(img_resp.content)
        results[idx] = {"key": key, "query": query, "file": fname, "title": picked["title"], "license": picked["license"]}
        print(idx, key, "->", picked["title"], "(", picked["license"], ")")
    except Exception as e:
        print(idx, key, "DOWNLOAD ERROR", e)
        results[idx] = None
    time.sleep(0.3)

with open(os.path.join(BASE, "bebidas_photo_map.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)

missing = [k for k, v in results.items() if not v]
print("\nDone. Missing:", missing)
