# -*- coding: utf-8 -*-
import json, os, re
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image,
    PageBreak, KeepTogether, NextPageTemplate, PageTemplate, Frame, BaseDocTemplate
)
from reportlab.platypus.flowables import HRFlowable
from PIL import Image as PILImage

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "menu_data")
IMG_DIR = os.path.join(BASE, "images")
OUT_PDF = os.path.join(BASE, "The_Cheesecake_Factory_Menu_MX.pdf")

with open(os.path.join(BASE, "url_to_local.json"), encoding='utf-8') as f:
    URL_TO_LOCAL = json.load(f)

CATEGORIES = [
    ("entradas.json", "Entradas, Platos Ligeros y Snacks"),
    ("postres.json", "Postres"),
    ("bebidas.json", "Bebidas"),
    ("bebidas_alcohol.json", "Bebidas con Alcohol"),
    ("skinnylicious.json", "Skinnylicious"),
    ("ensaladas.json", "Ensaladas"),
    ("pizzas.json", "Pizzas (Flatbread)"),
    ("glamburgers.json", "Glamburgers"),
    ("sandwiches.json", "Sandwiches"),
    ("lunch.json", "Lunch Specials"),
    ("especialidades.json", "Especialidades"),
    ("pasta.json", "Pasta"),
    ("cortes.json", "Cortes, Chuletas, Pescados y Mariscos"),
    ("huevos.json", "Huevos y Omelettes"),
    ("brunch.json", "Brunch de Fin de Semana"),
    ("kids.json", "Menu Infantil"),
]

PLACEHOLDER_MARKERS = ("bg-menu-", "bg-menu-n_")

def is_placeholder(url):
    base = os.path.basename(url).lower()
    return base.startswith("bg-menu")

def norm_name(name):
    n = name.upper()
    n = n.replace("®", "").replace("™", "")
    n = re.sub(r'\s+', ' ', n).strip()
    n = n.rstrip('.')
    return n

def load_category(fname):
    with open(os.path.join(DATA_DIR, fname), encoding='utf-8') as f:
        rows = json.load(f)
    return rows

def merge_postres(rows):
    """Merge CHEESECAKES / COMPLETO 7 / COMPLETO 10 and ESPECIALIDADES variants by dish name."""
    order = []
    items = {}  # key -> dict(name, image, details:list, extra_prices:list)
    for tab, name, detail, img in rows:
        if not name:
            continue
        key = norm_name(name)
        is_whole_7 = 'COMPLETO 7' in tab.upper()
        is_whole_10 = 'COMPLETO 10' in tab.upper() or ('10"' in tab and 'ESPECIALIDADES' in tab.upper())
        is_whole = is_whole_7 or is_whole_10
        if key not in items:
            items[key] = {"name": name, "image": img, "slice_detail": None, "whole": []}
            order.append(key)
        entry = items[key]
        if not entry["image"] and img:
            entry["image"] = img
        # extract trailing price(s) from detail e.g. "... | $1419"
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

def clean_detail(detail):
    detail = detail.replace(" | ", "  •  ")
    return detail

def image_flowable(url, max_w=1.35*inch, max_h=1.35*inch):
    if not url or is_placeholder(url):
        return Spacer(1, 1)
    local = URL_TO_LOCAL.get(url)
    if not local:
        return Spacer(1, 1)
    path = os.path.join(IMG_DIR, local)
    if not os.path.exists(path):
        return Spacer(1, 1)
    try:
        with PILImage.open(path) as im:
            w, h = im.size
    except Exception:
        return Spacer(1, 1)
    scale = min(max_w / w, max_h / h)
    return Image(path, width=w*scale, height=h*scale)

styles = getSampleStyleSheet()
cat_title_style = ParagraphStyle(
    "CatTitle", parent=styles["Heading1"], fontSize=20, spaceAfter=4,
    textColor=colors.HexColor("#3d2314"), fontName="Helvetica-Bold",
)
subtab_style = ParagraphStyle(
    "SubTab", parent=styles["Heading3"], fontSize=12, spaceBefore=10, spaceAfter=4,
    textColor=colors.HexColor("#8a1f1f"), fontName="Helvetica-Bold",
)
item_name_style = ParagraphStyle(
    "ItemName", parent=styles["Heading4"], fontSize=11.5, spaceAfter=2,
    textColor=colors.HexColor("#222222"), fontName="Helvetica-Bold", leading=14,
)
item_detail_style = ParagraphStyle(
    "ItemDetail", parent=styles["Normal"], fontSize=8.7, leading=11.5,
    textColor=colors.HexColor("#444444"),
)
cover_title_style = ParagraphStyle(
    "CoverTitle", parent=styles["Title"], fontSize=34, alignment=1,
    textColor=colors.HexColor("#3d2314"),
)
cover_sub_style = ParagraphStyle(
    "CoverSub", parent=styles["Normal"], fontSize=13, alignment=1,
    textColor=colors.HexColor("#666666"), spaceBefore=10,
)
toc_entry_style = ParagraphStyle(
    "TocEntry", parent=styles["Normal"], fontSize=12.5, leading=22,
    textColor=colors.HexColor("#3d2314"),
)

def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def make_item_flowable(name, detail, img_url):
    img_f = image_flowable(img_url)
    text_flow = [
        Paragraph(esc(name), item_name_style),
        Paragraph(clean_detail(esc(detail)), item_detail_style),
    ]
    tbl = Table(
        [[img_f, text_flow]],
        colWidths=[1.45*inch, 5.35*inch],
    )
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return KeepTogether([tbl, HRFlowable(width="100%", thickness=0.4, color=colors.HexColor("#dddddd"), spaceBefore=2, spaceAfter=2)])

story = []

# Cover page
story.append(Spacer(1, 2.2*inch))
story.append(Paragraph("The Cheesecake Factory", cover_title_style))
story.append(Spacer(1, 22))
story.append(Paragraph("Menu Completo &mdash; Mexico", cover_sub_style))
story.append(Paragraph("Imagenes, descripciones y precios de thecheesecakefactory.com.mx/menu", cover_sub_style))
story.append(PageBreak())

# Table of contents
story.append(Paragraph("Contenido", cat_title_style))
story.append(Spacer(1, 10))
for fname, display in CATEGORIES:
    story.append(Paragraph(esc(display), toc_entry_style))
story.append(PageBreak())

for fname, display in CATEGORIES:
    rows = load_category(fname)
    if fname == "postres.json":
        rows = merge_postres(rows)
        rows = [(None, n, d, i) for (_, n, d, i) in rows]
    story.append(Paragraph(esc(display), cat_title_style))
    story.append(HRFlowable(width="100%", thickness=1.2, color=colors.HexColor("#8a1f1f"), spaceAfter=8))
    last_tab = None
    for row in rows:
        tab, name, detail, img = row
        if not name:
            continue
        if tab and tab != last_tab:
            story.append(Paragraph(esc(tab), subtab_style))
            last_tab = tab
        story.append(make_item_flowable(name, detail, img))
    story.append(PageBreak())

# remove trailing page break
if story and isinstance(story[-1], PageBreak):
    story.pop()

doc = SimpleDocTemplate(
    OUT_PDF, pagesize=letter,
    leftMargin=0.6*inch, rightMargin=0.6*inch, topMargin=0.6*inch, bottomMargin=0.6*inch,
    title="The Cheesecake Factory - Menu Mexico",
)
doc.build(story)
print("Wrote", OUT_PDF)
