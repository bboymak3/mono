/* Botón flotante de YouTube + ventana con la lista de videos del negocio.
   Archivo único, sin dependencias. Solo agrega elementos nuevos con prefijo "ytl-".
   Uso: <script src="/youtube-lista.js" data-lista="ID_DE_LA_LISTA" defer></script>
   Opcionales: data-abajo="96" (px desde abajo), data-lado="izquierda|derecha",
   data-encima="selector CSS" (se pone justo encima de ese botón flotante si está visible). */
(function () {
  if (window.__ytlListo) return; window.__ytlListo = true;
  var yo = document.currentScript;
  var lista = yo && yo.getAttribute('data-lista');
  if (!lista || !/^[A-Za-z0-9_-]+$/.test(lista)) return;
  var abajo = parseInt((yo.getAttribute('data-abajo') || '96'), 10) || 96;
  var lado = yo.getAttribute('data-lado') === 'derecha' ? 'right' : 'left';
  var encima = yo.getAttribute('data-encima') || '';
  var urlLista = 'https://www.youtube.com/playlist?list=' + lista;
  var urlVer = 'https://www.youtube-nocookie.com/embed/videoseries?list=' + lista + '&rel=0&playsinline=1';
  var css =
    '.ytl-btn{position:fixed;' + lado + ':16px;bottom:' + abajo + 'px;z-index:9990;width:54px;height:54px;border-radius:50%;border:0;padding:0;background:#ff0000;color:#fff;box-shadow:0 6px 18px rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;cursor:pointer}' +
    '.ytl-btn svg{width:28px;height:28px}' +
    '.ytl-fondo{position:fixed;inset:0;z-index:9991;background:rgba(0,0,0,.55);display:none;align-items:flex-end;justify-content:center}' +
    '.ytl-fondo.ytl-abierto{display:flex}' +
    '.ytl-hoja{background:#fff;color:#111;width:100%;max-width:520px;max-height:92vh;overflow:auto;border-radius:20px 20px 0 0;padding:12px 16px 20px;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;text-align:center;box-sizing:border-box}' +
    '@media(min-width:700px){.ytl-fondo{align-items:center}.ytl-hoja{border-radius:20px}}' +
    '.ytl-raya{width:40px;height:5px;border-radius:3px;background:#ccc;margin:0 auto 12px}' +
    '.ytl-hoja h2{font-size:19px;line-height:1.3;margin:0 0 4px;color:#111;font-weight:700}' +
    '.ytl-hoja p{font-size:14px;color:#555;margin:0 0 12px}' +
    '.ytl-video{position:relative;width:100%;padding-top:56.25%;background:#000;border-radius:12px;overflow:hidden;margin:0 0 12px}' +
    '.ytl-video iframe{position:absolute;inset:0;width:100%;height:100%;border:0}' +
    '.ytl-ir{display:block;background:#ff0000;color:#fff!important;text-decoration:none;font-weight:700;padding:13px;border-radius:14px;font-size:16px}' +
    '.ytl-cerrar{margin-top:8px;background:none;border:0;color:#555;font-size:15px;padding:8px 16px;cursor:pointer}';
  var icono = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6-6.3 3.6z"/></svg>';
  function montar() {
    var s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
    var b = document.createElement('button'); b.type = 'button'; b.className = 'ytl-btn';
    b.setAttribute('aria-label', 'Ver nuestros trabajos en video'); b.title = 'Nuestros videos'; b.innerHTML = icono;
    var f = document.createElement('div'); f.className = 'ytl-fondo'; f.setAttribute('aria-hidden', 'true');
    f.innerHTML = '<div class="ytl-hoja" role="dialog" aria-modal="true" aria-label="Nuestros trabajos en video"><div class="ytl-raya"></div>' +
      '<h2>Mira nuestros trabajos en video</h2><p>Trabajos reales, paso a paso.</p>' +
      '<div class="ytl-video"></div>' +
      '<a class="ytl-ir" href="' + urlLista + '" target="_blank" rel="noopener">Ver todos en YouTube</a>' +
      '<button type="button" class="ytl-cerrar">Cerrar</button></div>';
    var caja = f.querySelector('.ytl-video'), foco = null;
    function abrir() {
      foco = document.activeElement;
      if (!caja.firstChild) {
        var i = document.createElement('iframe');
        i.src = urlVer; i.title = 'Lista de videos en YouTube'; i.loading = 'lazy';
        i.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture'; i.allowFullscreen = true;
        caja.appendChild(i);
      }
      f.classList.add('ytl-abierto'); f.setAttribute('aria-hidden', 'false');
      f.querySelector('.ytl-cerrar').focus();
    }
    function cerrar() {
      f.classList.remove('ytl-abierto'); f.setAttribute('aria-hidden', 'true');
      caja.innerHTML = '';
      if (foco && foco.focus) foco.focus();
    }
    b.addEventListener('click', abrir);
    f.addEventListener('click', function (e) { if (e.target === f || e.target.classList.contains('ytl-cerrar')) cerrar(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && f.classList.contains('ytl-abierto')) cerrar(); });
    document.addEventListener('click', function (e) { var t = e.target.closest && e.target.closest('[data-abrir-youtube]'); if (t) { e.preventDefault(); abrir(); } });
    document.body.appendChild(b); document.body.appendChild(f);
    function ubicar() {
      var y = abajo;
      if (encima) {
        var els = document.querySelectorAll(encima);
        for (var k = 0; k < els.length; k++) {
          var r = els[k].getBoundingClientRect();
          if (r.width && r.height && getComputedStyle(els[k]).visibility !== 'hidden') {
            y = Math.max(y, Math.round(window.innerHeight - r.top + 12));
          }
        }
      }
      b.style.bottom = y + 'px';
    }
    ubicar(); window.addEventListener('resize', ubicar); setTimeout(ubicar, 800); setTimeout(ubicar, 2500);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', montar); else montar();
})();
