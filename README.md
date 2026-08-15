# Menu Cheesecake Factory

App movil personal (offline, instalable) con una parte del menu de The Cheesecake Factory Mexico:
Huevos y Omelettes, Brunch de Fin de Semana, Bebidas, Menu Infantil y Postres.

**Sitio publicado (GitHub Pages):** https://fernando-agavesoft.github.io/menu-cheesecake-factory/

## Estructura

- `index.html`, `manifest.json`, `sw.js`, `icon-*.png` — el sitio publicado tal cual lo sirve GitHub Pages (no mover de la raiz, Pages esta configurado para servir desde `main` / `/`).
- `pipeline/` — todo el proceso para regenerar `index.html` desde cero:
  - `menu_data/*.json` — datos extraidos del sitio oficial (thecheesecakefactory.com.mx) por categoria: nombre, descripcion, precio, URL de imagen.
  - `url_to_local.json` — mapa de URL de imagen original -> archivo local descargado.
  - `images/` — fotos de platillos descargadas del sitio oficial (MX), mas overrides puntuales (foto oficial US de Jambalaya Hash & Eggs, foto de Instagram de Tacos Dorados & Eggs).
  - `images/bebidas/` — fotos de bebidas sacadas de Wikimedia Commons (licencia libre); primer intento, ya no se usa en el sitio publicado.
  - `images/bebidas_ai/` — fotos de bebidas generadas por IA (Pollinations.ai) con un prompt de estilo propio (no basado en fotos con copyright) — las que se usan actualmente.
  - `bebidas_photo_map.json` — mapeo de la version Wikimedia (legacy).
  - `bebidas_ai_map.json` — mapeo indice de `bebidas.json` -> archivo generado en `images/bebidas_ai/`.
  - `fetch_drink_photos*.py` — scripts (legacy) que buscan fotos en Wikimedia Commons.
  - `generate_drink_photos.py` — genera las 41 fotos de bebidas via Pollinations.ai con el prompt de estilo "Cheesecake Factory-inspired".
  - `build_mobile_data.py` — arma `mobile_menu_data.json` (datos + imagenes en base64) a partir de todo lo anterior.
  - `menu_app_template.html` — plantilla de la app (HTML/CSS/JS) con el placeholder `__MENU_DATA__`.
- `pdf/` — version alterna en PDF con las 16 categorias completas del menu (no solo las 5 de la app movil).

## Como regenerar el sitio

```bash
cd pipeline
python build_mobile_data.py
python -c "
tpl = open('menu_app_template.html', encoding='utf-8').read()
data = open('mobile_menu_data.json', encoding='utf-8').read().replace('</script>', '<\\/script>')
open('../index.html', 'w', encoding='utf-8').write(tpl.replace('__MENU_DATA__', data))
"
cd ..
git add index.html
git commit -m "Actualizar menu"
git push
```

GitHub Pages redeploya solo despues del push (tarda ~1-2 min).
