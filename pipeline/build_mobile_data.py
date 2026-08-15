# -*- coding: utf-8 -*-
import json, os, re, io, base64
from PIL import Image as PILImage

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "menu_data")
IMG_DIR = os.path.join(BASE, "images")

with open(os.path.join(BASE, "url_to_local.json"), encoding='utf-8') as f:
    URL_TO_LOCAL = json.load(f)

def is_placeholder(url):
    return os.path.basename(url).lower().startswith("bg-menu")

def norm_name(name):
    n = name.upper().replace("®", "").replace("™", "")
    n = re.sub(r'\s+', ' ', n).strip().rstrip('.')
    return n

def title_case(name):
    # nice display casing: keep already-mixed-case names, upper-case ones -> title case
    if name == name.upper():
        small = {"and","the","with","of","a","de","y","con","a","la"}
        words = name.lower().split(" ")
        out = []
        for i, w in enumerate(words):
            if w in small and i != 0:
                out.append(w)
            else:
                out.append(w[:1].upper() + w[1:] if w else w)
        return " ".join(out)
    return name

def load_category(fname):
    with open(os.path.join(DATA_DIR, fname), encoding='utf-8') as f:
        return json.load(f)

def merge_postres(rows):
    order = []
    items = {}
    for tab, name, detail, img in rows:
        if not name:
            continue
        key = norm_name(name)
        tabU = tab.upper()
        is_whole_7 = 'COMPLETO 7' in tabU
        is_whole_10 = 'COMPLETO 10' in tabU or ('10"' in tab and 'ESPECIALIDADES' in tabU)
        is_whole = is_whole_7 or is_whole_10
        if key not in items:
            items[key] = {"name": name, "image": img, "slice_detail": None, "whole": []}
            order.append(key)
        entry = items[key]
        if not entry["image"] and img:
            entry["image"] = img
        prices = re.findall(r'\$[\d,]+', detail)
        price_str = ", ".join(prices) if prices else detail
        if is_whole:
            size_label = '7"' if is_whole_7 else '10"'
            entry["whole"].append(f'Pastel completo {size_label}: {price_str}')
        else:
            if entry["slice_detail"] is None:
                entry["slice_detail"] = detail
            else:
                entry["slice_detail"] += " | " + detail
    merged = []
    for key in order:
        e = items[key]
        detail = e["slice_detail"] or ""
        if e["whole"]:
            detail = (detail + " | " if detail else "") + " | ".join(e["whole"])
        merged.append(("POSTRES", e["name"], detail, e["image"] or ""))
    return merged

def split_detail(detail):
    """Return (description, price_line) split from the pipe-joined detail string."""
    parts = [p.strip() for p in detail.split("|") if p.strip()]
    prices = []
    desc_parts = []
    for p in parts:
        # a part that is only a price or a label+price
        if re.fullmatch(r'\$[\d,]+', p):
            prices.append(p)
        else:
            desc_parts.append(p)
    return " ".join(desc_parts).strip(), "  •  ".join(prices) if prices else ""

IMG_CACHE = {}

# Dishes with no photo on the MX site: reuse an official US-site photo (same chain,
# found via thecheesecakefactory.com item permalinks) or a same-dish photo already on hand.
NAME_IMAGE_OVERRIDE = {
    "JAMBALAYA HASH & EGGS": os.path.join(IMG_DIR, "jambalaya-hash-eggs-us.jpg"),
    "KIDS’ BRUNCH": os.path.join(IMG_DIR, "buttermilk-pancakes-1-768x574-1_75736c6c.jpg"),
    "TACOS DORADOS & EGGS": os.path.join(IMG_DIR, "tacos-dorados-eggs-ig.jpeg"),
}

def encode_local_path(path, max_w=520):
    if not os.path.exists(path):
        return None
    try:
        with PILImage.open(path) as im:
            im = im.convert("RGB")
            w, h = im.size
            if w > max_w:
                scale = max_w / w
                im = im.resize((max_w, int(h * scale)), PILImage.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=72, optimize=True)
            data = base64.b64encode(buf.getvalue()).decode('ascii')
            return f"data:image/jpeg;base64,{data}"
    except Exception as e:
        print("encode fail (local)", path, e)
        return None

def encode_image(url, max_w=520):
    if not url or is_placeholder(url):
        return None
    if url in IMG_CACHE:
        return IMG_CACHE[url]
    local = URL_TO_LOCAL.get(url)
    if not local:
        return None
    path = os.path.join(IMG_DIR, local)
    if not os.path.exists(path):
        return None
    try:
        with PILImage.open(path) as im:
            im = im.convert("RGB")
            w, h = im.size
            if w > max_w:
                scale = max_w / w
                im = im.resize((max_w, int(h * scale)), PILImage.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=72, optimize=True)
            data = base64.b64encode(buf.getvalue()).decode('ascii')
            uri = f"data:image/jpeg;base64,{data}"
    except Exception as e:
        print("encode fail", url, e)
        return None
    IMG_CACHE[url] = uri
    return uri

# All non-alcoholic drinks from bebidas.json are included (no curation) — each row got an
# AI-generated photo (Pollinations.ai, see generate_drink_photos.py) styled after Cheesecake
# Factory's own commercial food-photography aesthetic, mapped by the row's index in bebidas.json.
with open(os.path.join(BASE, "bebidas_ai_map.json"), encoding="utf-8") as f:
    _bebidas_photo_map = json.load(f)
BEBIDAS_IMAGE_DIR = os.path.join(IMG_DIR, "bebidas_ai")

CATS = [
    ("huevos", "huevos.json", "Huevos y Omelettes", "Para arrancar el dia"),
    ("brunch", "brunch.json", "Brunch de Fin de Semana", "Viernes a domingo, hasta 2pm"),
    ("bebidas", "bebidas.json", "Bebidas", "Cafe, jugos y smoothies para desayunar"),
    ("kids", "kids.json", "Menu Infantil", "Para los mas chicos"),
    ("postres", "postres.json", "Postres", "El clasico: cheesecake"),
]

out_categories = []
total_items = 0
for key, fname, display, tagline in CATS:
    rows = load_category(fname)
    if key == "postres":
        rows = merge_postres(rows)
    sections = []
    section_index = {}
    for row_idx, (tab, name, detail, img) in enumerate(rows):
        if not name:
            continue
        desc, price = split_detail(detail)
        if key == "bebidas":
            entry = _bebidas_photo_map.get(str(row_idx))
            override_path = os.path.join(BEBIDAS_IMAGE_DIR, entry["file"]) if entry else None
        else:
            override_path = NAME_IMAGE_OVERRIDE.get(norm_name(name))
        image_uri = encode_local_path(override_path) if override_path else encode_image(img)
        item = {
            "name": title_case(name),
            "desc": desc,
            "price": price,
            "img": image_uri,
        }
        sec_name = tab if key in ("kids", "bebidas") else None
        sec_key = sec_name or "_all"
        if sec_key not in section_index:
            section_index[sec_key] = {"title": title_case(sec_name) if sec_name else None, "items": []}
            sections.append(section_index[sec_key])
        section_index[sec_key]["items"].append(item)
        total_items += 1
    # representative cover image = first item with an image
    cover = None
    for sec in sections:
        for it in sec["items"]:
            if it["img"]:
                cover = it["img"]
                break
        if cover:
            break
    item_count = sum(len(s["items"]) for s in sections)
    out_categories.append({
        "key": key,
        "title": display,
        "tagline": tagline,
        "cover": cover,
        "count": item_count,
        "sections": sections,
    })

print("total items:", total_items)
with open(os.path.join(BASE, "mobile_menu_data.json"), "w", encoding='utf-8') as f:
    json.dump(out_categories, f, ensure_ascii=False)

sz = os.path.getsize(os.path.join(BASE, "mobile_menu_data.json"))
print("data json size (bytes):", sz, "~%.2f MB" % (sz/1024/1024))
