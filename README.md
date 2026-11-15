# Good Habits · sitio web

Landing y páginas públicas de [getgoodhabits.app](https://getgoodhabits.app). Sigue el manual de identidad de `DancyMule/good-habits-brand` (paleta, mascotas, voz y tono, funciones que sí se pueden prometer).

## Rutas

| Ruta | Contenido |
|---|---|
| `/` | Landing en español (mercado principal) |
| `/en/` | Landing en inglés |
| `/privacy/`, `/terms/`, `/account-deletion/` | Textos legales en inglés (las apps y Play Console los enlazan) |
| `/es/privacy/`, `/es/terms/`, `/es/account-deletion/` | Textos legales en español |
| `/download/` | Manda cada teléfono a su tienda (solo con `launched = true`) |
| `/r/<código>` | Vista previa de rutinas de la comunidad (vive en `404.html`) |
| `/.well-known/` | `assetlinks.json` (Android) y `apple-app-site-association` (iPhone) para abrir los links de rutinas en la app |

## Estructura

| Archivo | Para qué |
|---|---|
| `site.toml` | Bandera `launched`, links de tiendas, correos e Instagram |
| `content/home/es.toml`, `en.toml` | Todos los textos de la landing |
| `content/legal/` | Textos legales en Markdown con `title` y `permalink` |
| `templates/` | Plantillas Jinja |
| `static/` | Se copia tal cual (CSS, imágenes, `.well-known`) |
| `tools/build_assets.py` | Regenera mascotas, íconos, capturas e imágenes para compartir |

## Uso

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python build.py
.venv/Scripts/python -m http.server 8765 --directory _site
```

Cada push a `main` publica en GitHub Pages con `.github/workflows/deploy.yml`.

## Día del lanzamiento

1. Cambiar `launched = true` en `site.toml`.
2. Poner `app_store_provider_token` si ya está.
3. Push a `main`.

Eso activa los botones de App Store y Google Play, el banner de iPhone, el aviso de marcas y la redirección de `/download/`.

## Imágenes

Las capturas son cuadros de los clips reales de la app del repo de marketing (nunca interfaz inventada). Las mascotas salen de los archivos oficiales del repo de marca.

```bash
.venv/Scripts/python -m pip install Pillow==11.0.0
.venv/Scripts/python tools/build_assets.py --brand ../good-habits-brand --clips ../good-habits-marketing/tools/ad-video/clips --ffmpeg <ruta a ffmpeg>
```
