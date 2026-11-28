---
name: fotos-volantes
description: Publica fotos de trabajos de tapizado de volantes (o cubre volantes) en tapizadodevolante.com. Usar SIEMPRE que el dueño envíe fotos de volantes tapizados, aunque no lo pida explícitamente: renombrar con palabras clave y comuna, convertir a WebP sin metadatos y publicar en la comuna, en la página Galería y en la galería de la portada.
---

# Publicar fotos de trabajos de tapizado de volantes

Cada vez que el dueño envíe fotos de volantes trabajados, publícalas con este proceso.
No basta con agregarlas a una sola página.

## 1. Identificar cada foto

Mira cada foto y anota:
- **Marca y modelo** del vehículo, por el logo del volante y el tablero. Si no estás seguro del
  modelo, pon solo la marca (es mejor un nombre incompleto que uno equivocado).
- **Material**: `cuero perforado`, `cuero liso`, `alcántara`, `ecocuero` o `cubre volante`.
  Si combina cuero perforado con liso, usa `cuero perforado`; si lleva alcántara, usa `alcántara`.
- **Categoría** para el filtro de la galería de la portada: `alcantara` si lleva alcántara;
  `bmw`, `mercedes` o `peugeot` si es de esas marcas; si no, `cuero`.
- **Mismo trabajo**: varias fotos del mismo auto desde otro ángulo son un solo trabajo y van a
  la misma comuna.

## 2. Asignar la comuna

- Si el dueño dice dónde se hizo el trabajo, usa esa comuna.
- Si no lo dice, reparte los trabajos entre las comunas con **menos fotos** en su bloque
  "Últimos Trabajos" (un trabajo por comuna). Para contarlas:

```bash
python3 - <<'EOF'
import re, glob
for f in sorted(glob.glob('comunas/*.html')):
    s = open(f, encoding='utf-8').read()
    m = re.search(r'<!-- Últimos Trabajos[^>]*-->(.*?)</section>', s, re.S)
    print(m.group(1).count('onclick="openModal(') if m else 0, f)
EOF
```

La comuna va en el nombre del archivo y en el texto alternativo, así que cada foto se nombra
según la comuna donde se publica.

## 3. Escribir el lote

Crea `scripts/datos/fotos/<AAAA-MM-DD>.json` (si ya hay uno ese día, agrega un sufijo):

```json
{
  "lote": "2026-11-28",
  "fotos": [
    {"origen": "/ruta/a/la/foto.jpg", "nombre_original": "208513.jpg",
     "marca": "Mazda", "modelo": "CX-5", "material": "cuero perforado",
     "comuna": "la-florida", "categoria": "cuero"}
  ]
}
```

`comuna` es el nombre del archivo en `comunas/` sin `.html`.

## 4. Publicar

```bash
python3 scripts/publicar_fotos.py scripts/datos/fotos/<lote>.json
python3 scripts/generar_sitemap_imagenes.py
```

El script:
- Nombra cada foto `tapizado-volante-<marca>-<modelo>-<material>-<comuna>[-N].webp`
  en `images/trabajos/`.
- La convierte a WebP de 1600 px como máximo, corrige la orientación y **borra los metadatos
  EXIF** (ubicación GPS y datos del teléfono).
- La inserta, primero que las anteriores, en:
  1. `comunas/<comuna>.html`, bloque "Últimos Trabajos";
  2. `galeria.html`, bloques "Últimos Trabajos" y "Galería Completa de Proyectos";
  3. `index.html`, "Galería Completa de Proyectos" (con su filtro).
- Es idempotente: si lo vuelves a ejecutar no duplica fotos.

## 5. Verificar

- Arma una hoja de contacto con las fotos de `images/trabajos/` y revisa que estén derechas y
  que cada nombre corresponda al vehículo.
- Comprueba que cada foto aparezca en su comuna, en `galeria.html` y en `index.html`.
- Si se agregaron clases de Tailwind nuevas, recompila `css/tailwind.css` (comando en
  `tailwind.config.js`).

## 6. Informar

Dile al dueño en una tabla qué vehículo, material y comuna le asignaste a cada trabajo,
y avisa cuando no estabas seguro del modelo.
