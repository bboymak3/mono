"""Publica fotos de trabajos de tapizado de volantes en el sitio.

Para cada foto de un lote (scripts/datos/fotos/<lote>.json):
1. Le pone un nombre SEO con guiones: tapizado-volante-<marca>-<modelo>-<material>-<comuna>[-N].webp
2. La guarda en images/trabajos/ como WebP (máx. 1600 px), con la orientación corregida y sin
   metadatos EXIF (se borran la ubicación GPS y los datos del teléfono).
3. La publica en:
   - la página de su comuna (bloque "Últimos Trabajos"),
   - galeria.html (bloque "Últimos Trabajos" y "Galería Completa de Proyectos"),
   - index.html ("Galería Completa de Proyectos", con su filtro cuero/alcántara).
Es idempotente: una foto ya publicada no se vuelve a insertar.

Uso: python3 scripts/publicar_fotos.py scripts/datos/fotos/<lote>.json
Luego: python3 scripts/generar_sitemap_imagenes.py
"""
import json
import os
import re
import sys

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CARPETA = 'images/trabajos'
ANCHO_MAX = 1600


def slug(texto):
    t = texto.lower()
    for a, b in (('á', 'a'), ('é', 'e'), ('í', 'i'), ('ó', 'o'), ('ú', 'u'), ('ñ', 'n'), ('ü', 'u')):
        t = t.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def nombre_comuna(comuna):
    s = open(os.path.join(ROOT, 'comunas', comuna + '.html'), encoding='utf-8').read()
    return re.search(r'const COMUNA_NOMBRE = "([^"]+)";', s).group(1)


def procesar(origen, destino):
    """Copia la foto como WebP sin EXIF, con la orientación del teléfono aplicada."""
    im = ImageOps.exif_transpose(Image.open(origen)).convert('RGB')
    if im.width > ANCHO_MAX:
        im = im.resize((ANCHO_MAX, round(im.height * ANCHO_MAX / im.width)), Image.LANCZOS)
    im.save(destino, 'WEBP', quality=80, method=6)  # sin exif=: no se copian metadatos
    return im.size


def tarjeta(src, alt, w, h):
    return (f'        <div class="overflow-hidden rounded-xl shadow-lg group cursor-pointer" onclick="openModal(\'{src}\')">\n'
            f'            <img width="{w}" height="{h}" src="{src}" loading="lazy" decoding="async" class="w-full aspect-[3/4] object-cover group-hover:scale-110 transition duration-300 gallery-gold-border" alt="{alt}">\n'
            f'        </div>\n')


def item_galeria(src, alt, w, h, categoria):
    return (f'                <img width="{w}" height="{h}" src="{src}" loading="lazy" decoding="async" class="rounded shadow-lg hover:scale-105 transition duration-300 w-full aspect-[3/4] object-cover gallery-zoom gallery-item" data-category="{categoria}" alt="{alt}">\n')


def insertar_tras(html, ancla_seccion, apertura_grid, bloque, src):
    """Inserta bloque al inicio de la grilla que sigue a ancla_seccion (las fotos nuevas primero).
    Si la foto ya está en esa sección, no hace nada."""
    i = html.index(ancla_seccion)
    fin = html.find('</section>', i)
    if src in html[i:fin]:
        return html, False
    j = html.index(apertura_grid, i) + len(apertura_grid)
    j = html.index('\n', j) + 1
    return html[:j] + bloque + html[j:], True


def main(lote):
    datos = json.load(open(lote, encoding='utf-8'))
    os.makedirs(os.path.join(ROOT, CARPETA), exist_ok=True)
    paginas = {}

    def pagina(ruta):
        if ruta not in paginas:
            paginas[ruta] = open(os.path.join(ROOT, ruta), encoding='utf-8').read()
        return paginas[ruta]

    usados = {}
    publicadas = 0
    for f in datos['fotos']:
        comuna = f['comuna']
        cnom = nombre_comuna(comuna)
        vehiculo = f"{f['marca']} {f.get('modelo', '')}".strip()
        base = slug(f"tapizado volante {vehiculo} {f['material']} {comuna}")
        usados[base] = usados.get(base, 0) + 1
        nombre = base + ('' if usados[base] == 1 else f'-{usados[base]}')
        src = f'/{CARPETA}/{nombre}.webp'
        destino = os.path.join(ROOT, CARPETA, nombre + '.webp')
        origen = f['origen'] if os.path.isabs(f['origen']) else os.path.join(ROOT, f['origen'])
        if os.path.exists(origen):
            w, h = procesar(origen, destino)
        elif os.path.exists(destino):
            with Image.open(destino) as im:
                w, h = im.size
        else:
            sys.exit(f'No existe la foto de origen: {origen}')
        alt = f"Tapizado de volante {vehiculo} en {f['material']} a domicilio en {cnom} - Mono Cromático"
        f['archivo'] = src

        # 1) Página de la comuna
        ruta = f'comunas/{comuna}.html'
        html, ok = insertar_tras(pagina(ruta), '<!-- Últimos Trabajos', '<div class="grid grid-cols-2 md:grid-cols-3 gap-4">',
                                 tarjeta(src, alt, w, h), src)
        paginas[ruta] = html
        # 2) galeria.html: Últimos Trabajos y Galería Completa
        html, _ = insertar_tras(pagina('galeria.html'), 'id="ultimos-trabajos"', '<div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">',
                                tarjeta(src, alt, w, h), src)
        html, _ = insertar_tras(html, 'id="galeria-fotos"', 'gallery-grid">',
                                item_galeria(src, alt, w, h, f['categoria']), src)
        paginas['galeria.html'] = html
        # 3) Portada: Galería Completa de Proyectos
        html, _ = insertar_tras(pagina('index.html'), 'id="galeria-fotos"', 'gallery-grid">',
                                item_galeria(src.lstrip('/'), alt, w, h, f['categoria']), src.lstrip('/'))
        paginas['index.html'] = html
        publicadas += ok
        print(f'{nombre}.webp -> {cnom}')

    for ruta, html in paginas.items():
        open(os.path.join(ROOT, ruta), 'w', encoding='utf-8').write(html)
    json.dump(datos, open(lote, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'{len(datos["fotos"])} fotos, {publicadas} publicadas por primera vez')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
