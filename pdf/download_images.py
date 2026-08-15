import json, os, re, urllib.request, urllib.parse, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "menu_data")
IMG_DIR = os.path.join(BASE, "images")
os.makedirs(IMG_DIR, exist_ok=True)

CATEGORY_FILES = [
    "entradas.json", "postres.json", "bebidas.json", "bebidas_alcohol.json",
    "skinnylicious.json", "ensaladas.json", "pizzas.json", "glamburgers.json",
    "sandwiches.json", "lunch.json", "especialidades.json", "pasta.json",
    "cortes.json", "huevos.json", "brunch.json", "kids.json",
]

def local_name(url):
    path = urllib.parse.urlparse(url).path
    base = os.path.basename(path)
    base = urllib.parse.unquote(base)
    base = re.sub(r'[^A-Za-z0-9._-]', '_', base)
    h = hashlib.md5(url.encode('utf-8')).hexdigest()[:8]
    name, ext = os.path.splitext(base)
    if not ext:
        ext = '.jpg'
    return f"{name}_{h}{ext}"

urls = set()
for fname in CATEGORY_FILES:
    fpath = os.path.join(DATA_DIR, fname)
    with open(fpath, encoding='utf-8') as f:
        rows = json.load(f)
    for row in rows:
        url = row[3]
        if url:
            urls.add(url)

print(f"Total unique image URLs: {len(urls)}")

url_to_local = {}
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
ok, fail = 0, 0
for url in sorted(urls):
    fname = local_name(url)
    dest = os.path.join(IMG_DIR, fname)
    url_to_local[url] = fname
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        ok += 1
        continue
    try:
        safe_url = urllib.parse.quote(url, safe=':/%')
        req = urllib.request.Request(safe_url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp, open(dest, 'wb') as out:
            out.write(resp.read())
        ok += 1
    except Exception as e:
        fail += 1
        print(f"FAILED: {url} -> {e}")

print(f"Downloaded/cached OK: {ok}, Failed: {fail}")

with open(os.path.join(BASE, "url_to_local.json"), "w", encoding='utf-8') as f:
    json.dump(url_to_local, f, ensure_ascii=False, indent=1)
