"""Genera sitemap.xml con todas las páginas indexables del sitio.

- Incluye la portada, las páginas principales, cubre volantes, las 52 comunas, las fichas de
  vehículos y el juego. Deja fuera las páginas con <meta name="robots" content="noindex">
  (como 404.html) y el archivo de verificación de Google.
- Las URLs van sin .html, igual que el canonical de cada página.
- lastmod es la fecha del último commit que tocó cada archivo (o hoy, si tiene cambios sin commit).

Uso: python3 scripts/generar_sitemap.py   (después, python3 scripts/generar_sitemap_imagenes.py)
"""
import datetime
import glob
import os
import re
import subprocess
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = 'https://tapizadodevolante.com'
EXCLUIR = {'google7a5c4682e9b25d4f.html'}


def url_de(ruta):
    """index.html -> /, juego/index.html -> /juego/, comunas/maipu.html -> /comunas/maipu"""
    if ruta == 'index.html':
        return SITE + '/'
    if ruta.endswith('/index.html'):
        return f'{SITE}/{ruta[:-len("index.html")]}'
    return f'{SITE}/{ruta[:-len(".html")]}'


def prioridad(ruta):
    if ruta == 'index.html':
        return '1.0', 'weekly'
    if ruta.startswith('comunas/') or ruta == 'cubre-volantes.html':
        return '0.9', 'weekly'
    if ruta.startswith('juego/'):
        return '0.5', 'monthly'
    return '0.8', 'monthly'


def fecha(ruta):
    cambios = subprocess.run(['git', 'status', '--porcelain', '--', ruta], cwd=ROOT, capture_output=True, text=True).stdout
    if cambios.strip():
        return datetime.date.today().isoformat()
    f = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', ruta], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return f or datetime.date.today().isoformat()


def paginas():
    principales = sorted(p for p in glob.glob('*.html', root_dir=ROOT) if p not in EXCLUIR and p != 'index.html')
    resto = (sorted(glob.glob('comunas/*.html', root_dir=ROOT)) + sorted(glob.glob('vehiculos/*.html', root_dir=ROOT))
             + sorted(glob.glob('*/index.html', root_dir=ROOT)))
    for ruta in ['index.html'] + principales + resto:
        html = open(os.path.join(ROOT, ruta), encoding='utf-8').read()
        if re.search(r'<meta name="robots" content="[^"]*noindex', html):
            continue
        yield ruta


def main():
    filas = []
    for ruta in paginas():
        prio, freq = prioridad(ruta)
        filas.append(f'  <url><loc>{escape(url_de(ruta))}</loc><lastmod>{fecha(ruta)}</lastmod>'
                     f'<priority>{prio}</priority><changefreq>{freq}</changefreq></url>')
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(filas) + '\n</urlset>\n')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)
    print('URLs en sitemap.xml:', len(filas))


if __name__ == '__main__':
    main()
