# -*- coding: utf-8 -*-
import json, os, time, urllib.parse, requests

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE, "images", "bebidas_ai")
os.makedirs(OUT_DIR, exist_ok=True)

STYLE = (
    "high-end commercial food photography, The Cheesecake Factory-inspired restaurant food aesthetic, "
    "decadent and indulgent American restaurant drink, generous presentation, professional food styling, "
    "premium restaurant advertising photography, warm hospitality, glossy highlights, realistic textures. "
    "Shot on full-frame camera, 85mm medium telephoto lens, f/4 aperture, shallow depth of field, "
    "camera 30-45 degrees above the table, close-up hero shot, natural perspective, vertical 4:5 composition. "
    "Large soft diffused key light 45 degrees to the side and slightly above, soft natural shadows, "
    "subtle white fill, controlled specular highlights, realistic reflections, gentle rim light. "
    "Warm restaurant ambient lighting, warm color temperature, golden highlights, warm brown cream red and "
    "golden palette, realistic exposure, no extreme HDR, no crushed blacks, no blown highlights. "
    "Warm upscale American restaurant background, wood and marble surfaces, softly blurred bokeh, "
    "background supporting the drink rather than competing with it. "
    "Photorealistic commercial beverage advertising, highly detailed, realistic materials, realistic "
    "lighting physics, editorial-quality photography, social-media-ready, authentic photographic imperfections."
)

NEGATIVE = (
    "illustration, cartoon, anime, CGI, 3D render, plastic, synthetic, fake, flat lighting, harsh frontal "
    "flash, excessive HDR, extreme sharpening, oversaturated colors, neon colors, cold color temperature, "
    "dark moody photography, sterile minimalist composition, empty glass, wide angle, fisheye, barrel "
    "distortion, unnatural perspective, perfectly symmetrical composition, floating ingredients, duplicated "
    "objects, text, typography, captions, watermark, logo, brand name, low resolution, blurry, motion blur, "
    "poor exposure, deformed, malformed, extra fingers, distorted glass"
)

ITEMS = [
    (0, "COCONUT LIMEADE", "A tall glass of pale coconut limeade with lime wedges and shredded coconut on top, tropical drink"),
    (1, "SUNRISE ORANGE ICED TEA", "A glass of orange-hued iced tea with ice cubes, garnished with an orange slice"),
    (2, "PINEAPPLE PARADISE TEA", "A glass of golden iced tea with pineapple chunks and a sprig of mint"),
    (3, "SPANISH ICED TEA", "A glass of iced tea with thin apple and pear slices floating in it"),
    (4, "JAMAICA CITRUS ICED TEA", "A glass of deep red hibiscus iced tea with ice and a lime wedge"),
    (5, "HIBISCUS MINT FIZZ", "A glass of sparkling pink hibiscus mocktail with visible bubbles and a fresh mint sprig"),
    (6, "PASSION MINT FIZZ", "A glass of sparkling orange-pink passion fruit mocktail with a mint garnish and bubbles"),
    (7, "PINEAPPLE CHERRY LIMEADE", "A glass of layered pink and orange pineapple cherry limeade with a cherry on top"),
    (8, "CITRUS SPARKLER", "A glass of sparkling citrus soda with lemon and lime wheels and visible bubbles"),
    (9, "TROPICAL GINGER COOLER", "A glass of pale tropical ginger cooler drink with mint leaves and ice"),
    (10, "LIMONADAS_Strawberry", "A glass of bright pink strawberry lemonade with fresh strawberry slices on the rim"),
    (11, "LIMONADAS_Raspberry", "A glass of deep red raspberry lemonade with fresh raspberries floating in it"),
    (12, "LIMONADAS_Tradicional", "A classic glass of lemonade with a lemon wheel on the rim and mint"),
    (13, "LIMONADAS_Cucumber", "A glass of pale green cucumber lemonade with thin cucumber slices and mint"),
    (14, "LIMONADAS_Grapefruit", "A glass of pink grapefruit lemonade with a grapefruit wedge on the rim"),
    (15, "STRAWBERRY FRUIT SMOOTHIE", "A tall glass of thick pink strawberry smoothie topped with whipped cream"),
    (16, "TROPICAL SMOOTHIE", "A tall glass of orange-yellow tropical mango smoothie topped with whipped cream and a pineapple wedge"),
    (17, "FROZEN ICED MANGO", "A tall glass of frozen mango smoothie with a raspberry puree swirl on top"),
    (18, "NARANJADA", "A glass of fresh orangeade with pulp, garnished with an orange slice"),
    (19, "ARNOLD PALMER", "A tall glass of half iced tea half lemonade, layered amber and yellow, with a lemon slice"),
    (20, "REFRESCOS", "A glass of cola soda over ice with visible carbonation bubbles"),
    (21, "REFRESCOS DE LATA", "A cold soda can with condensation droplets next to a glass of ice"),
    (22, "TOPO CHICO", "A glass bottle of sparkling mineral water with a chilled glass of ice beside it"),
    (23, "AGUA EMBOTELLADA CIEL", "A clear bottle of still water next to a filled glass, condensation on both"),
    (24, "AGUA MINERALIZADA CIEL", "A glass of sparkling water with visible bubbles and a lime wedge on the rim"),
    (25, "JUGO NATURAL DE NARANJA", "A glass of fresh orange juice with pulp, condensation on the glass"),
    (26, "TE HELADO NEGRO FRESCO", "A pitcher and a glass of fresh black iced tea with lemon slices"),
    (27, "JUGO DE MANZANA FRIO", "A glass of cold golden apple juice with condensation on the glass"),
    (28, "CAFE LATTE", "A caffe latte in a white ceramic cup with delicate latte art foam"),
    (29, "CAPPUCCINO", "A cappuccino in a white ceramic cup with thick foam on a saucer"),
    (30, "CAFE MOCHA", "A cafe mocha in a glass mug topped with whipped cream and chocolate drizzle"),
    (31, "ESPRESSO", "A single shot of espresso in a small white cup with golden crema on top"),
    (32, "ESPRESSO AMERICANO", "A white cup of black americano coffee with gentle steam rising"),
    (33, "CARAMEL ROYALE MACCHIATO", "A caramel macchiato in a clear glass cup with layered caramel drizzle"),
    (34, "FACTORY HOT CHOCOLATE", "A mug of rich hot chocolate topped with a generous swirl of whipped cream"),
    (35, "CAFE AMERICANO", "A small white cup of black coffee with gentle steam"),
    (36, "TE NEGRO Y DE HIERBAS", "A white cup of hot black tea with steam rising, a tea bag string visible"),
    (37, "MALTEADA_CHOCOLATE", "A tall fountain glass chocolate milkshake topped with whipped cream and chocolate drizzle"),
    (38, "MALTEADA_VAINILLA", "A tall fountain glass vanilla milkshake topped with a swirl of whipped cream"),
    (39, "MALTEADA_FRESA", "A tall fountain glass pink strawberry milkshake topped with whipped cream and a strawberry"),
    (40, "OREO MILKSHAKE", "A tall fountain glass Oreo cookies and cream milkshake topped with whipped cream and cookie crumbs"),
]

results = {}
for idx, key, subject in ITEMS:
    prompt = subject + ". " + STYLE
    url = (
        "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
        + f"?width=768&height=960&nologo=true&seed={idx+100}"
        + f"&negative={urllib.parse.quote(NEGATIVE)}"
    )
    fname = f"{idx:02d}_{key}.jpg".replace(" ", "_").replace("/", "-")
    dest = os.path.join(OUT_DIR, fname)
    try:
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        with open(dest, "wb") as f:
            f.write(r.content)
        results[str(idx)] = {"key": key, "subject": subject, "file": fname}
        print(idx, key, "-> OK", len(r.content), "bytes")
    except Exception as e:
        print(idx, key, "-> ERROR", e)
        results[str(idx)] = None
    time.sleep(1)

with open(os.path.join(BASE, "bebidas_ai_map.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)

missing = [i for i in range(41) if not results.get(str(i))]
print("\nDone. Missing:", missing)
