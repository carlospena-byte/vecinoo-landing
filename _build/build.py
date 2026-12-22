# -*- coding: utf-8 -*-
"""Genera las páginas de contenido de vecinoo.app y parchea nav/footer en las páginas existentes.
Uso: python3 _build/build.py  (desde vecinoo-landing/)"""
import json, os, re, html, datetime, subprocess
from content import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TODAY = datetime.date.today().isoformat()
e = html.escape

RINGS = '<svg class="rg" viewBox="0 0 76 48" fill="none" aria-hidden="true"><circle cx="24" cy="24" r="20" stroke="currentColor" stroke-width="8"/><circle class="r2" cx="52" cy="24" r="20" stroke="currentColor" stroke-width="8"/></svg>'
ARR = '<span class="arr"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 8h12M9 3l5 5-5 5"/></svg></span>'
FEAT = {f["slug"]: f for f in FEATURES}
SOL = {s["slug"]: s for s in SOLUTIONS}
HLP = {h["slug"]: h for h in HELP}

def fl(slug): return f"/funciones/{slug}"
def sl(slug): return f"/soluciones/{slug}"
def hl(slug): return f"/ayuda/{slug}"

# ───────────── Shared chrome ─────────────
def nav_html(cur=""):
    def cu(href, sect=None):
        on = (cur == href) or (sect and (cur == sect or cur.startswith(sect + "/")))
        return ' aria-current="page"' if on else ""
    feats = "".join(f'<a href="{fl(f["slug"])}"{cu(fl(f["slug"]))}>{e(f["short"])}</a>' for f in FEATURES)
    sols = "".join(f'<a href="{sl(s["slug"])}"{cu(sl(s["slug"]))}>{e(s["short"])}</a>' for s in SOLUTIONS)
    m_f = "".join(f'<a href="{fl(f["slug"])}"{cu(fl(f["slug"]))}>{e(f["short"])}</a>' for f in FEATURES)
    m_s = "".join(f'<a href="{sl(s["slug"])}"{cu(sl(s["slug"]))}>{e(s["short"])}</a>' for s in SOLUTIONS)
    return f'''<a href="#main" class="skip">Saltar al contenido</a>
<a href="/" class="logo" aria-label="Vecinoo">vecin{RINGS}</a>
<header class="nav" id="nav">
  <nav class="nav-pill" aria-label="Principal">
    <div class="dd"><a href="/funciones" class="dd-t" aria-haspopup="true"{cu("/funciones", "/funciones")}>Funciones</a><div class="dd-p">{feats}</div></div>
    <div class="dd"><a href="{sl('administradores-de-residenciales')}" class="dd-t" aria-haspopup="true"{cu("", "/soluciones")}>Soluciones</a><div class="dd-p">{sols}</div></div>
    <a href="/precios"{cu("/precios")}>Precio</a>
    <a href="/ayuda"{cu("/ayuda", "/ayuda")}>Ayuda</a>
    <a href="/#demo" class="cta">Solicitar demo</a>
  </nav>
  <button type="button" class="burger" id="burger" aria-label="Abrir menú" aria-expanded="false" aria-controls="mnav"><span></span><span></span></button>
</header>
<div class="mnav" id="mnav" hidden>
  <div class="mnav-in">
    <p class="mnav-h">Funciones</p>{m_f}
    <p class="mnav-h">Soluciones</p>{m_s}
    <p class="mnav-h">Más</p>
    <a href="/precios"{cu("/precios")}>Precio</a><a href="/preguntas-frecuentes"{cu("/preguntas-frecuentes")}>Preguntas frecuentes</a><a href="/ayuda"{cu("/ayuda", "/ayuda")}>Centro de ayuda</a>
    <a href="/#demo" class="btn mnav-cta">Solicitar demo {ARR}</a>
  </div>
</div>'''

def footer_html():
    cols = [
      ("Funciones", [(fl(f["slug"]), f["short"]) for f in FEATURES]),
      ("Soluciones", [(sl(s["slug"]), s["short"]) for s in SOLUTIONS]),
      ("Ayuda", [("/preguntas-frecuentes","Preguntas frecuentes"),("/ayuda","Centro de ayuda")] + [(hl(h["slug"]), h["q"]) for h in HELP[:4]]),
      ("Vecinoo", [("/precios","Precio"),("/#demo","Solicitar demo"),("/terminos","Términos y condiciones"),("/privacidad","Política de privacidad"),("/eliminar-datos","Eliminar mis datos"),("mailto:hola@vecinoo.app","hola@vecinoo.app")]),
    ]
    c = "".join(f'<div class="fcol"><p class="fcol-h">{e(t)}</p><ul>' + "".join(f'<li><a href="{u}">{e(n)}</a></li>' for u, n in items) + '</ul></div>' for t, items in cols)
    return f'''<footer class="footer">
  <div class="wrap">
    <div class="fcols">{c}</div>
    <div class="footer-top">
      <p>Un residencial que funciona solo. Cobros, finanzas, visitas y reservas en una sola plataforma.</p>
      <p>© {datetime.date.today().year} Vecinoo · Desarrollado y mantenido por <a href="https://devsignx.com" target="_blank" rel="noopener">DEVSIGNX<span class="sr-only"> (se abre en una pestaña nueva)</span></a></p>
    </div>
  </div>
  <div class="mega" aria-hidden="true">vecin{RINGS}</div>
</footer>'''

TAIL = '''<script src="/site.js" defer></script>
<script>
  (function () {
    var logo = document.querySelector('.logo'), foot = document.querySelector('.footer');
    if (!logo || !foot) return;
    function t() { var b = foot.getBoundingClientRect(); logo.classList.toggle('on-dark', b.top <= 40); }
    addEventListener('scroll', t, { passive: true }); t();
  })();
</script>'''

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,500;12..96,600;12..96,700&family=Instrument+Serif:ital@0;1&family=Manrope:wght@500;600;700&display=swap" rel="stylesheet">'

def head(title, desc, path, extra_ld=None, image="/images/og-image.png", noindex=False):
    url = SITE + path
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (extra_ld or []))
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}" />
<meta name="author" content="Vecinoo" />
<meta name="robots" content="{'noindex' if noindex else 'index, follow, max-image-preview:large'}" />
<link rel="canonical" href="{url}" />
<link rel="icon" href="/favicon.ico" sizes="48x48" />
<link rel="icon" type="image/png" sizes="32x32" href="/images/icons/icon-32.png" />
<link rel="icon" type="image/png" sizes="192x192" href="/images/icons/icon-192.png" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="manifest" href="/site.webmanifest" />
<meta name="theme-color" content="#f3f1e8" />
<meta property="og:site_name" content="Vecinoo" />
<meta property="og:locale" content="es_ES" />
<meta property="og:type" content="website" />
<meta property="og:url" content="{url}" />
<meta property="og:title" content="{e(title)}" />
<meta property="og:description" content="{e(desc)}" />
<meta property="og:image" content="{SITE}{image}" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{e(title)}" />
<meta name="twitter:description" content="{e(desc)}" />
<meta name="twitter:image" content="{SITE}{image}" />
{ld}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{FONTS}
<link rel="stylesheet" href="/home.css" />
<link rel="stylesheet" href="/legal.css" />
<link rel="stylesheet" href="/site.css" />
</head>'''

def page(title, desc, path, main, ld=None, image="/images/og-image.png"):
    return f'''{head(title, desc, path, ld, image)}
<body class="legal site">

<div class="grain" aria-hidden="true"></div>
{nav_html(path)}

<main id="main">
{main}
</main>

{footer_html()}

{TAIL}
</body>
</html>
'''

HUBS = {"/funciones", "/ayuda"}

def write(path, content):
    if path in HUBS:
        p = os.path.join(ROOT, path.strip("/"), "index.html")
    else:
        p = os.path.join(ROOT, path.strip("/") + ".html")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)
    return p

# ───────────── Structured data ─────────────
def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}

def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

def crumbs_html(items):
    out = []
    for i, (n, u) in enumerate(items):
        out.append(f'<span aria-current="page">{e(n)}</span>' if i == len(items) - 1 else f'<a href="{u}">{e(n)}</a>')
    return '<nav class="crumbs" aria-label="Migas de pan">' + '<i>/</i>'.join(out) + '</nav>'

# ───────────── Blocks ─────────────
def btn(label, href, cls=""):
    return f'<a href="{href}" class="btn {cls}">{e(label)} {ARR}</a>'

def hero(kicker, h1, lede, crumbs, ctas=True):
    c = ""
    if ctas:
        c = f'<div class="s-cta">{btn("Solicitar una demo", "/#demo")}{btn("Ver precio", "/precios", "ghost")}</div>'
    return f'''<section class="l-hero s-hero">
  <div class="wrap">
    {crumbs_html(crumbs)}
    <p class="eyebrow">{e(kicker)}</p>
    <h1>{h1}</h1>
    <p class="l-lede">{lede}</p>
    {c}
  </div>
</section>'''

def faq_block(faq, title="Preguntas frecuentes", sub=None):
    items = "".join(f'<details class="qa"><summary><span>{e(q)}</span><i aria-hidden="true"></i></summary><div class="qa-a"><p>{e(a)}</p></div></details>' for q, a in faq)
    s = f'<p class="s-sub">{e(sub)}</p>' if sub else ""
    return f'''<section class="s-sec s-faq">
  <div class="wrap s-split">
    <div class="s-head"><p class="eyebrow">FAQ</p><h2>{title}</h2>{s}</div>
    <div class="qa-list">{items}</div>
  </div>
</section>'''

def cta_band(title="Una demo con tu comunidad en mente.", text="Cuéntanos qué administras y qué necesitas mejorar. Te mostramos los flujos que tienen sentido para ti. Incluye 30 días de prueba."):
    return f'''<section class="s-band">
  <div class="wrap s-band-in">
    <div><h2>{title}</h2><p>{text}</p></div>
    {btn("Solicitar una demo", "/#demo", "dark")}
  </div>
</section>'''

def cards_grid(items, title, eyebrow):
    cards = "".join(f'<article class="s-card"><span class="s-n">{i+1:02d}</span><h3>{e(h)}</h3><p>{e(p)}</p></article>' for i, (h, p) in enumerate(items))
    return f'''<section class="s-sec">
  <div class="wrap"><div class="s-head"><p class="eyebrow">{e(eyebrow)}</p><h2>{title}</h2></div>
  <div class="s-grid">{cards}</div></div>
</section>'''

def steps_block(steps, title="Así de simple"):
    li = "".join(f'<li><span class="s-n">{i+1}</span><h3>{e(h)}</h3><p>{e(p)}</p></li>' for i, (h, p) in enumerate(steps))
    return f'''<section class="s-sec s-steps-sec">
  <div class="wrap"><div class="s-head"><p class="eyebrow">Cómo funciona</p><h2>{title}</h2></div>
  <ol class="s-steps">{li}</ol></div>
</section>'''

def solves_block(solves):
    rows = "".join(f'<li><div class="p"><small>Problema</small><p>{e(p)}</p></div><div class="s"><small>Con Vecinoo</small><p>{e(s)}</p></div></li>' for p, s in solves)
    return f'''<section class="s-sec s-dark">
  <div class="wrap"><div class="s-head"><p class="eyebrow">Solución de problemas</p><h2>Problemas comunes que <span class="serif">se resuelven</span></h2></div>
  <ul class="s-solves">{rows}</ul></div>
</section>'''

def benefits_block(items):
    cols = "".join(f'<div class="s-ben"><h3>{e(h)}</h3><p>{e(p)}</p></div>' for h, p in items)
    return f'<section class="s-sec"><div class="wrap"><div class="s-bens">{cols}</div></div></section>'

def related_block(slugs, kind="f", title="Sigue explorando"):
    cards = ""
    for s in slugs:
        if kind == "f":
            f = FEAT[s]; cards += f'<a class="r-card" style="background:{f["tone"]}" href="{fl(s)}"><span>Función</span>{e(f["short"])} →</a>'
        else:
            f = SOL[s]; cards += f'<a class="r-card" style="background:{f["tone"]}" href="{sl(s)}"><span>Solución</span>{e(f["short"])} →</a>'
    return f'<section class="s-sec"><div class="wrap"><div class="s-head"><h2>{title}</h2></div><div class="l-related s-related">{cards}</div></div></section>'

def help_block(slugs):
    li = "".join(f'<li><a href="{hl(s)}"><span>{e(HLP[s]["cat"])}</span>{e(HLP[s]["q"])}<i>→</i></a></li>' for s in slugs)
    return f'''<section class="s-sec"><div class="wrap s-split">
  <div class="s-head"><p class="eyebrow">Ayuda</p><h2>¿Algo no funciona <span class="serif">como esperas?</span></h2><p class="s-sub">Estas guías resuelven los problemas más buscados.</p></div>
  <ul class="s-help">{li}<li><a href="/ayuda"><span>Centro de ayuda</span>Ver todas las guías<i>→</i></a></li></ul>
</div></section>'''


def imgsz(name):
    """width/height reales de /images/<name> (evita saltos de layout)"""
    fp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "images", name)
    try:
        out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", fp], capture_output=True, text=True).stdout
        w = re.search(r"pixelWidth: (\d+)", out).group(1); h = re.search(r"pixelHeight: (\d+)", out).group(1)
        return f' width="{w}" height="{h}"'
    except Exception:
        return ""

# ───────────── Page builders ─────────────
def build_feature(f):
    path = fl(f["slug"])
    crumbs = [("Inicio", "/"), ("Funciones", "/funciones"), (f["short"], path)]
    intro = "".join(f"<p>{e(p)}</p>" for p in f["intro"])
    visual = f'''<div class="s-visual" style="background:{f["tone"]}"><img src="/images/{f["img"]}"{imgsz(f["img"])} alt="{e(f["img_alt"])}" loading="lazy" /></div>'''
    main = hero("Funciones · " + f["short"], f["h1"], e(f["lede"]), crumbs)
    main += f'''<section class="s-sec"><div class="wrap s-feature"><div class="s-intro">{intro}</div>{visual}</div></section>'''
    main += cards_grid(f["what"], "Qué puedes <span class=\"serif\">hacer</span>", "Funcionalidad")
    main += steps_block(f["steps"])
    main += solves_block(f["solves"])
    main += benefits_block(f["benefits"])
    main += faq_block(f["faq"])
    main += help_block(f["help"])
    main += related_block(f["related"])
    main += cta_band()
    ld = [crumbs_ld(crumbs), faq_ld(f["faq"])]
    write(path, page(f["meta_title"], f["meta_desc"], path, main, ld))
    return path

def build_solution(s):
    path = sl(s["slug"])
    crumbs = [("Inicio", "/"), ("Soluciones", sl("administradores-de-residenciales")), (s["short"], path)]
    intro = "".join(f"<p>{e(p)}</p>" for p in s["intro"])
    visual = ""
    if s.get("img"):
        visual = f'<div class="s-visual" style="background:{s["tone"]}"><img src="/images/{s["img"]}"{imgsz(s["img"])} alt="{e(s["img_alt"])}" loading="lazy" /></div>'
    else:
        visual = f'<div class="s-visual s-visual-txt" style="background:{s["tone"]}"><p class="serif">{e(s["short"])}</p></div>'
    main = hero("Soluciones · " + s["short"], s["h1"], e(s["lede"]), crumbs)
    main += f'<section class="s-sec"><div class="wrap s-feature"><div class="s-intro">{intro}</div>{visual}</div></section>'
    main += cards_grid(s["what"], "Lo que <span class=\"serif\">obtienes</span>", "Beneficios")
    main += related_block(s["links"], "f", "Funciones que te ayudan")
    main += faq_block(s["faq"])
    others = [k for k in SOL if k != s["slug"]][:3]
    main += related_block(others, "s", "Otras soluciones")
    main += cta_band()
    write(path, page(s["meta_title"], s["meta_desc"], path, main, [crumbs_ld(crumbs), faq_ld(s["faq"])]))
    return path

def build_features_hub():
    path = "/funciones"
    crumbs = [("Inicio", "/"), ("Funciones", path)]
    cards = "".join(f'''<a class="hub-card" style="background:{f["tone"]}" href="{fl(f["slug"])}"><span class="s-n">{i+1:02d}</span><h3>{e(f["short"])}</h3><p>{e(f["lede"])}</p><i>Saber más →</i></a>''' for i, f in enumerate(FEATURES))
    main = hero("Funciones", "Todo lo que hace Vecinoo por <span class=\"serif\">tu residencial</span>", "Visitas con QR, reservas de amenidades, cuotas y pagos, finanzas, incidencias y comunicados. Seis herramientas conectadas entre la administración, los residentes y la seguridad.", crumbs)
    main += f'<section class="s-sec"><div class="wrap"><h2 class="sr-only">Todas las funciones</h2><div class="hub-grid">{cards}</div></div></section>'
    main += related_block(list(SOL)[:3], "s", "Encuentra tu solución")
    main += cta_band()
    write(path, page("Funciones de Vecinoo: accesos, reservas, cobros y finanzas", "Conoce las funciones de Vecinoo para residenciales y condominios: visitas con QR, reservas de amenidades, cuotas y pagos, incidencias y comunicados.", path, main, [crumbs_ld(crumbs)]))
    return path

def build_pricing():
    path = "/precios"
    crumbs = [("Inicio", "/"), ("Precio", path)]
    main = hero("Precio", "Un solo precio por <span class=\"serif\">apartamento</span>", "Todas las funciones incluidas. Sin planes, sin costo por usuario y sin costo para los residentes.", crumbs, ctas=False)
    main += '''<section id="calculadora" class="s-sec calc-lite">
    <div class="wrap">
      <div class="cl-card">
        <div class="cl-left">
          <p class="eyebrow">Calculadora</p>
          <h2>Calcula tu precio <span class="serif">al mes</span></h2>
          <div class="cl-slider">
            <label for="units-slider"><span>Apartamentos</span><output id="units-value" for="units-slider">60</output></label>
            <input type="range" id="units-slider" min="40" max="400" step="10" value="60" aria-label="Número de apartamentos" />
            <div class="calc-scale"><span>40</span><span>400</span></div>
          </div>
        </div>
        <div class="cl-right" data-base="0" data-per-unit="3.50" data-min="140">
          <p class="cl-tag">Total estimado</p>
          <p class="cl-total"><span class="price-amount">$210.00</span><small>/ mes</small></p>
          <p class="cl-per price-per-unit">≈ $3.50 por apartamento</p>
          <a href="/#demo" class="btn dark">Probar 30 días <span class="arr"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 8h12M9 3l5 5-5 5"/></svg></span></a>
        </div>
      </div>
      <p class="cl-note">Ejemplo para <span id="units-note">60</span> apartamentos. Mínimo de $140 al mes por residencial. Con pago anual son $35 por apartamento al año (2 meses gratis). Precios en USD.</p>
    </div>
  </section>
<script>
(function () {
  var slider = document.getElementById('units-slider'), val = document.getElementById('units-value'), note = document.getElementById('units-note');
  var box = document.querySelector('.cl-right');
  function money(v) { return '$' + v.toFixed(2); }
  function update() {
    var u = parseInt(slider.value, 10);
    val.textContent = u; note.textContent = u;
    slider.style.setProperty('--fill', ((u - slider.min) / (slider.max - slider.min) * 100) + '%');
    var t = Math.max(parseFloat(box.dataset.base) + parseFloat(box.dataset.perUnit) * u, parseFloat(box.dataset.min));
    box.querySelector('.price-amount').textContent = money(t);
    box.querySelector('.price-per-unit').textContent = '≈ ' + money(t / u) + ' por apartamento';
  }
  slider.addEventListener('input', update); update();
})();
</script>'''
    main += cards_grid([
      ("Cobros y morosidad","Cuotas mensuales por unidad, pagos individuales, masivos o importados y unidades en mora."),
      ("Finanzas y reportes","Cuentas, caja chica, gastos con aprobación, presupuesto, reportes y cierre de períodos."),
      ("Control de visitas con QR","Invitaciones con enlace, accesos frecuentes y validación en portería."),
      ("Reservas de amenidades","Salón social, piscina y más, con reglas, disponibilidad y aprobación."),
      ("Incidencias","Reportes de los vecinos con prioridad, responsable y seguimiento hasta resolverlos."),
      ("Comunicados y notificaciones","Boletines con imágenes y PDF, avisos para residentes y alertas para la administración."),
      ("Unidades y residentes","Torres, pisos o bloques, residentes por unidad y usuarios con rol de propietario, administrador o seguridad."),
      ("Onboarding y capacitación","Te acompañamos al empezar. Está incluido en el precio."),
    ], "Todo <span class=\"serif\">incluido</span>", "Qué incluye")
    main += related_block(["cuotas-y-pagos", "finanzas-del-residencial", "control-de-acceso-con-qr"], "f", "Qué hace cada función")
    main += faq_block(PRICING_FAQ, "Preguntas sobre el precio")
    main += cta_band()
    write(path, page("Precio de Vecinoo: $3.50 por apartamento, todo incluido", "Un solo precio por apartamento: $3.50 al mes con todas las funciones, mínimo $140 mensuales y 2 meses gratis con pago anual. 30 días de prueba.", path, main, [crumbs_ld(crumbs), faq_ld(PRICING_FAQ), {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Vecinoo", "applicationCategory": "BusinessApplication", "operatingSystem": "iOS, Android, Web", "offers": {"@type": "Offer", "priceCurrency": "USD", "price": "3.50", "priceSpecification": {"@type": "UnitPriceSpecification", "price": "3.50", "priceCurrency": "USD", "unitText": "apartamento al mes"}, "description": "Todas las funciones incluidas. Mínimo mensual de $140."}}]))
    return path

def build_faq():
    path = "/preguntas-frecuentes"
    crumbs = [("Inicio", "/"), ("Preguntas frecuentes", path)]
    allq = [qa for _, qs in FAQ_SECTIONS for qa in qs]
    secs = ""
    for title, qs in FAQ_SECTIONS:
        items = "".join(f'<details class="qa"><summary><span>{e(q)}</span><i aria-hidden="true"></i></summary><div class="qa-a"><p>{e(a)}</p></div></details>' for q, a in qs)
        secs += f'<section class="s-sec s-faq-sec"><div class="wrap s-split"><div class="s-head"><h2>{e(title)}</h2></div><div class="qa-list">{items}</div></div></section>'
    main = hero("Preguntas frecuentes", "Preguntas frecuentes sobre <span class=\"serif\">Vecinoo</span>", "Respuestas claras sobre cómo funciona la plataforma, el control de acceso, las reservas, los pagos y tu cuenta.", crumbs, ctas=False)
    main += secs
    main += help_block(["no-recibo-el-codigo-de-verificacion","como-invitar-a-una-visita","como-cancelar-o-cambiar-una-reserva"])
    main += cta_band("¿Tienes otra pregunta?", "Escríbenos a hola@vecinoo.app o solicita una demo y la resolvemos juntos.")
    write(path, page("Preguntas frecuentes sobre Vecinoo: visitas, reservas y pagos", "Respuestas a las preguntas más comunes sobre Vecinoo: cómo funciona el control de acceso con QR, reservas de amenidades, pagos, precio y tu cuenta.", path, main, [crumbs_ld(crumbs), faq_ld(allq)]))
    return path

def build_help_hub():
    path = "/ayuda"
    crumbs = [("Inicio", "/"), ("Centro de ayuda", path)]
    cats = {}
    for h in HELP: cats.setdefault(h["cat"], []).append(h)
    secs = ""
    for c, hs in cats.items():
        li = "".join(f'<li><a href="{hl(h["slug"])}">{e(h["q"])}<i>→</i></a></li>' for h in hs)
        secs += f'<section class="s-sec s-faq-sec"><div class="wrap s-split"><div class="s-head"><h2>{e(c)}</h2></div><ul class="s-help s-help-plain">{li}</ul></div></section>'
    main = hero("Centro de ayuda", "¿Necesitas <span class=\"serif\">ayuda</span> con Vecinoo?", "Guías paso a paso para resolver los problemas más comunes: iniciar sesión, invitar visitas, reservar amenidades, reportar incidencias y más.", crumbs, ctas=False)
    main += secs
    main += faq_block([qa for _, qs in FAQ_SECTIONS[:1] for qa in qs[:3]], "Antes de escribirnos", "Si no encuentras tu respuesta, consulta también las preguntas frecuentes.")
    main += cta_band("¿No encuentras lo que buscas?", "Escríbenos a hola@vecinoo.app y te ayudamos.")
    write(path, page("Centro de ayuda de Vecinoo: solución de problemas paso a paso", "Guías para resolver problemas con Vecinoo: no recibo el código, invitar visitas, reservas, incidencias, cambiar correo y eliminar tu cuenta.", path, main, [crumbs_ld(crumbs)]))
    return path

def build_help_article(h):
    path = hl(h["slug"])
    crumbs = [("Inicio", "/"), ("Centro de ayuda", "/ayuda"), (h["q"], path)]
    steps = "".join(f'<li><span class="s-n">{i+1}</span><p>{e(t)}</p></li>' for i, t in enumerate(h["steps"]))
    body = f'''<section class="s-sec"><div class="wrap h-art">
  <article class="h-main">
    <p class="h-answer">{e(h["answer"])}</p>
    <h2>Pasos para resolverlo</h2>
    <ol class="h-steps">{steps}</ol>
    <div class="h-contact"><p><b>¿Sigue sin funcionar?</b> Escríbenos a <a href="mailto:hola@vecinoo.app">hola@vecinoo.app</a> con una breve descripción y, si puedes, una captura de pantalla.</p></div>
  </article>
  <aside class="h-side"><p class="toc-title">Más ayuda</p><ul>''' + "".join(f'<li><a href="{hl(s)}">{e(HLP[s]["q"])}</a></li>' for s in h["related"]) + '''<li><a href="/preguntas-frecuentes">Preguntas frecuentes</a></li><li><a href="/ayuda">Todas las guías</a></li></ul></aside>
</div></section>'''
    main = hero(h["cat"], e(h["q"]), "", crumbs, ctas=False) + body + cta_band("¿Aún no usas Vecinoo en tu residencial?", "Solicita una demo y te mostramos cómo ordenamos visitas, reservas, pagos e incidencias.")
    ld = [crumbs_ld(crumbs), faq_ld([(h["q"], h["answer"] + " " + " ".join(h["steps"]))])]
    write(path, page(h["meta_title"], h["meta_desc"], path, main, ld))
    return path

# ───────────── Patch existing pages ─────────────
def patch_existing():
    for f in ["index.html", "terminos.html", "privacidad.html", "eliminar-datos.html"]:
        p = os.path.join(ROOT, f)
        s = open(p, encoding="utf-8").read()
        s = re.sub(r'(?:<a href="#main" class="skip">[^<]*</a>\s*)?<a href="[^"]*" class="logo" aria-label="Vecinoo">.*?</header>(\s*<div class="mnav".*?</div>\s*</div>)?', lambda m: nav_html("/" + f[:-5]), s, count=1, flags=re.S)
        s = re.sub(r'<footer class="footer">.*?</footer>', lambda m: footer_html(), s, count=1, flags=re.S)
        s = re.sub(r'<main(?! id)', '<main id="main"', s, count=1)
        if "/site.css" not in s:
            s = s.replace('</head>', '<link rel="stylesheet" href="/site.css" />\n</head>', 1)
        if "/site.js" not in s:
            s = s.replace('</body>', '<script src="/site.js" defer></script>\n</body>', 1)
        open(p, "w", encoding="utf-8").write(s)

def home_extras():
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    # FAQ section on the home
    faq = [qa for _, qs in FAQ_SECTIONS for qa in qs]
    by_q = {q: (q, a) for q, a in faq}
    home_q = [by_q[q] for q in (
        "¿Qué es Vecinoo?", "¿Cómo funciona el control de acceso con QR?",
        "¿Vecinoo cobra por reservar amenidades o procesa pagos?", "¿Cuánto cuesta Vecinoo?",
        "¿Puedo probarlo antes de contratar?", "¿En qué países funciona Vecinoo?",
        "¿Cómo descargan la app mis residentes?", "¿Puedo administrar varios residenciales?")]
    items = "".join(f'<details class="qa"><summary><span>{e(q)}</span><i aria-hidden="true"></i></summary><div class="qa-a"><p>{e(a)}</p></div></details>' for q, a in home_q)
    block = f'''<!--faq-->
  <section class="s-sec s-faq home-faq" id="preguntas">
    <div class="wrap s-split">
      <div class="s-head"><p class="eyebrow">FAQ</p><h2>Preguntas <span class="serif">frecuentes</span></h2><p class="s-sub">Lo que más nos preguntan administradores y vecinos.</p>
        <a href="/preguntas-frecuentes" class="btn ghost" style="margin-top:28px">Ver todas {ARR}</a></div>
      <div class="qa-list">{items}</div>
    </div>
  </section>
  <!--/faq-->'''
    if "<!--faq-->" in s:
        s = re.sub(r'<!--faq-->.*?<!--/faq-->', lambda m: block, s, flags=re.S)
    else:
        s = s.replace('  <section id="demo" class="demo">', block + '\n\n  <section id="demo" class="demo">', 1)
    # FAQPage JSON-LD on the home
    ld = '<script type="application/ld+json" id="ld-faq">' + json.dumps(faq_ld(home_q), ensure_ascii=False) + '</script>\n'
    if 'id="ld-faq"' in s:
        s = re.sub(r'<script type="application/ld\+json" id="ld-faq">.*?</script>\n', lambda m: ld, s, flags=re.S)
    else:
        s = s.replace('<link rel="preconnect" href="https://fonts.googleapis.com">', ld + '<link rel="preconnect" href="https://fonts.googleapis.com">', 1)
    # "Saber más" links on the feature cards (Finanzas and Visibilidad link to in-page anchors set in index.html)
    links = {"Accesos con QR": "control-de-acceso-con-qr", "Reservas organizadas": "reservas-de-amenidades", "Comunicación centralizada": "comunicados-y-anuncios"}
    for h, slug in links.items():
        s = re.sub(r'(<h3>' + re.escape(h) + r'</h3>.*?</ul>)(\s*<a class="more-link"[^>]*>.*?</a>)?', lambda m: m.group(1) + f'\n            <a class="more-link" href="{fl(slug)}">Saber más →</a>', s, count=1, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)

def sitemap(paths):
    urls = [("/", "1.0", "weekly")] + [(p, pr, "monthly") for p, pr in paths]
    body = "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>\n" for u, pr, cf in urls)
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '</urlset>\n')

if __name__ == "__main__":
    paths = []
    paths.append((build_features_hub(), "0.9"))
    for f in FEATURES: paths.append((build_feature(f), "0.8"))
    for s in SOLUTIONS: paths.append((build_solution(s), "0.8"))
    paths.append((build_pricing(), "0.8"))
    paths.append((build_faq(), "0.7"))
    paths.append((build_help_hub(), "0.7"))
    for h in HELP: paths.append((build_help_article(h), "0.6"))
    paths += [("/terminos", "0.3"), ("/privacidad", "0.3"), ("/eliminar-datos", "0.3")]
    patch_existing(); home_extras()
    sitemap(paths)
    print(len(paths), "pages")
