"""Completa las 52 landings de comunas (comunas/<comuna>.html).

Para cada comuna:
1. Mueve el bloque "Últimos Trabajos" (fotos de trabajos realizados) del footer al contenido
   principal, antes del mapa, para que se vea como parte de la landing.
2. Agrega una sección visible de preguntas frecuentes y actualiza con las mismas preguntas el
   JSON-LD FAQPage (Google solo considera preguntas que también están visibles en la página).
3. Agrega el bloque "Conoce Mono Cromático" con accesos a Galería, Quiénes Somos y Contacto, y
   botones a WhatsApp, Instagram y el perfil de Google.

Es idempotente: los bloques nuevos llevan marcadores y se reemplazan al volver a ejecutarlo.
Uso: python3 scripts/landing_comunas.py
"""
import glob
import json
import os
import re
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WA = '56992537569'
IG = 'https://www.instagram.com/tapizadodevolantesensantiago/'
GOOGLE = 'https://maps.app.goo.gl/rjAGwm62YevVtvf1A'
FAQ_INI, FAQ_FIN = '<!-- PREGUNTAS FRECUENTES DE LA COMUNA -->', '<!-- /PREGUNTAS FRECUENTES DE LA COMUNA -->'
CON_INI, CON_FIN = '<!-- CONOCE MONO CROMATICO -->', '<!-- /CONOCE MONO CROMATICO -->'


def preguntas(c, faq_actual):
    """Las preguntas que ya tenía la comuna en su JSON-LD, más las generales del servicio."""
    base = [(q['name'], q['acceptedAnswer']['text']) for q in faq_actual]
    ya = {p.lower() for p, _ in base}
    extra = [
        (f'¿Qué materiales usan para tapizar volantes en {c}?',
         'Trabajamos con cuero genuino, ecocuero, piel y alcántara, en terminación lisa o perforada, '
         'y con costura del color que elijas. Antes de empezar te mostramos las opciones para tu volante.'),
        (f'¿Pueden restaurar un volante pelado o agrietado en {c}?',
         f'Sí. Restauramos volantes desgastados, pelados o agrietados por el uso y el sol, a domicilio en {c}. '
         'Retiramos el material dañado y forramos el volante a la medida.'),
        ('¿El tapizado afecta los controles o el airbag del volante?',
         'No. Antes de tapizar revisamos si el volante tiene controles multifunción o airbag, '
         'y forramos solo el aro para que todo siga funcionando igual.'),
        (f'¿Tienen cubre volantes en {c}?',
         f'Sí. Además del tapizado, ofrecemos cubre volantes: fundas que se instalan sobre el volante original '
         f'sin desmontarlo. Los llevamos e instalamos a domicilio en {c}.'),
        (f'¿Cómo cotizo el tapizado de mi volante en {c}?',
         'Escríbenos por WhatsApp al +56 9 9253 7569 con la marca, modelo y año de tu auto, y si puedes, '
         'una foto del volante. Te respondemos con el valor y coordinamos la visita.'),
        ('¿En qué horario atienden?',
         f'Atendemos las 24 horas. Coordinamos por WhatsApp el día y la hora que te acomode para ir a {c}.'),
    ]
    return base + [(p, r) for p, r in extra if p.lower() not in ya]


def seccion_faq(c, qs):
    items = ''.join(f'''            <details class="bg-white rounded-xl shadow p-5 group">
                <summary class="font-bold cursor-pointer flex justify-between items-center gap-4">{p}<i class="fas fa-chevron-down text-yellow-500 transition group-open:rotate-180"></i></summary>
                <p class="text-gray-600 mt-3 leading-relaxed">{r}</p>
            </details>
''' for p, r in qs)
    return f'''{FAQ_INI}
<section class="py-16 bg-gray-50 border-t border-gray-200" id="preguntas-frecuentes">
    <div class="container mx-auto px-4 max-w-3xl">
        <h2 class="text-2xl md:text-4xl font-black mb-3 uppercase italic text-center">Preguntas frecuentes en {c}</h2>
        <p class="text-gray-600 text-center mb-8">Todo lo que necesitas saber sobre el tapizado de volantes a domicilio en {c}.</p>
        <div class="space-y-4">
{items}        </div>
        <p class="text-center mt-8"><a href="/faq" class="text-yellow-600 font-bold hover:underline">Ver todas las preguntas frecuentes <i class="fas fa-arrow-right ml-1"></i></a></p>
    </div>
</section>
{FAQ_FIN}
'''


def seccion_conoce(c):
    wa = f'https://wa.me/{WA}?text=' + quote(f'Hola, quiero cotizar tapizado de volante en {c}')
    tarjetas = [
        ('/galeria', 'fa-images', 'Galería', 'Fotos reales de volantes tapizados'),
        ('/quienes-somos', 'fa-users', 'Quiénes somos', 'Conoce a Mono Cromático'),
        ('/contacto', 'fa-envelope', 'Contacto', 'Dirección, horario y formas de contacto'),
    ]
    links = ''.join(f'''            <a href="{h}" class="bg-gray-900 border border-yellow-500/30 rounded-2xl p-6 text-center hover:border-yellow-500 hover:-translate-y-1 transition">
                <i class="fas {i} text-3xl text-yellow-500 mb-3"></i>
                <div class="font-black uppercase">{t}</div>
                <div class="text-gray-400 text-sm mt-1">{d}</div>
            </a>
''' for h, i, t, d in tarjetas)
    return f'''{CON_INI}
<section class="py-16 bg-black text-white border-t border-yellow-500/30" id="conoce">
    <div class="container mx-auto px-4 max-w-5xl">
        <h2 class="text-2xl md:text-4xl font-black mb-3 uppercase italic text-center">Conoce <span class="text-yellow-500">Mono Cromático</span></h2>
        <p class="text-gray-400 text-center mb-10">Especialistas en tapizado de volantes y cubre volantes a domicilio en {c} y todo Santiago.</p>
        <div class="grid sm:grid-cols-3 gap-4 mb-10">
{links}        </div>
        <div class="flex flex-col sm:flex-row flex-wrap justify-center gap-3">
            <a href="{wa}" target="_blank" rel="noopener" class="inline-flex items-center justify-center gap-2 bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-full font-black uppercase transition"><i class="fab fa-whatsapp text-xl"></i> WhatsApp</a>
            <a href="{IG}" target="_blank" rel="noopener" class="btn-instagram"><i class="fab fa-instagram text-xl"></i> Instagram</a>
            <a href="{GOOGLE}" target="_blank" rel="noopener" class="inline-flex items-center justify-center gap-2 bg-white text-gray-900 px-6 py-3 rounded-full font-black uppercase hover:bg-gray-200 transition"><i class="fab fa-google text-xl text-blue-500"></i> Perfil de Google · 5.0 <i class="fas fa-star text-yellow-500"></i></a>
        </div>
    </div>
</section>
{CON_FIN}
'''


def quitar_bloque(s, ini, fin):
    return re.sub(re.escape(ini) + r'.*?' + re.escape(fin) + r'\n', '', s, flags=re.S)


def procesar(ruta):
    s = open(ruta, encoding='utf-8').read()
    c = re.search(r'const COMUNA_NOMBRE = "([^"]+)";', s).group(1)

    # 1) Últimos Trabajos: del footer al contenido, antes del mapa
    m = re.search(r'\n[ \t]*<!-- Últimos Trabajos[^>]*-->\s*<section.*?</section>\n', s, re.S)
    if m and s.find('</footer>') > m.start() > s.find('<footer'):
        bloque = m.group(0).strip('\n') + '\n'
        s = s[:m.start()] + '\n' + s[m.end():]
        s = s.replace('<!-- MAPA INTERACTIVO -->', bloque + '\n<!-- MAPA INTERACTIVO -->', 1)

    # 2) Preguntas frecuentes visibles + JSON-LD con las mismas preguntas
    faq_ld = None
    for txt in re.findall(r'<script type="application/ld\+json">\n?(.*?)\n?</script>', s, re.S):
        d = json.loads(txt)
        if d.get('@type') == 'FAQPage':
            faq_ld = (txt, d)
    base = faq_ld[1]['mainEntity'] if faq_ld else []
    if FAQ_INI in s:  # al reejecutar, partir solo de las 3 preguntas originales de la comuna
        base = base[:3]
    qs = preguntas(c, base)
    nuevo_ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': p, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for p, r in qs]}, ensure_ascii=False)
    if faq_ld:
        s = s.replace(faq_ld[0], nuevo_ld, 1)

    s = quitar_bloque(s, FAQ_INI, FAQ_FIN)
    s = quitar_bloque(s, CON_INI, CON_FIN)
    s = s.replace('\n<!-- CTA FINAL -->', '\n' + seccion_faq(c, qs) + '\n' + seccion_conoce(c) + '\n<!-- CTA FINAL -->', 1)
    open(ruta, 'w', encoding='utf-8').write(s)
    return c, len(qs)


def main():
    for ruta in sorted(glob.glob(os.path.join(ROOT, 'comunas', '*.html'))):
        c, n = procesar(ruta)
        print(f'{c}: {n} preguntas')


if __name__ == '__main__':
    main()
