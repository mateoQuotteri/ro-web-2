# -*- coding: utf-8 -*-
"""
Generador del sitio POI & Asociados.
Uso (desde la raíz del repo):   python3 _build/build.py
Lee _build/content.py y escribe los .html en la raíz del repo (es / en / zh).
Header, footer y menú están definidos UNA sola vez acá.
"""
import os, sys, re, html, json, math, datetime
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content import CONTACT, SITE_URL, AREAS, TEAM, CLIENTS, ASSOCIATIONS, REVIEWS, T, LANGS

e = html.escape
VERSION = datetime.datetime.now().strftime("%Y%m%d%H%M")
LANG_LABEL = {"es": "ES", "en": "EN", "zh": "中文"}
HREFLANG = {"es": "es", "en": "en", "zh": "zh-Hans"}

# ---------------------------------------------------------------- rutas
PAGES = {
    "home":    {"es": "index.html",         "en": "en/index.html",            "zh": "zh/index.html"},
    "about":   {"es": "nosotros.html",      "en": "en/about.html",            "zh": "zh/about.html"},
    "areas":   {"es": "areas.html",         "en": "en/practice-areas.html",   "zh": "zh/practice-areas.html"},
    "intl":    {"es": "internacional.html", "en": "en/international.html",    "zh": "zh/international.html"},
    "team":    {"es": "equipo.html",        "en": "en/team.html",             "zh": "zh/team.html"},
    "contact": {"es": "contacto.html",      "en": "en/contact.html",          "zh": "zh/contact.html"},
}
for a in AREAS:
    PAGES["area:" + a["id"]] = {"es": f"areas/{a['slug']['es']}.html",
                                "en": f"en/practice-areas/{a['slug']['en']}.html",
                                "zh": f"zh/practice-areas/{a['slug']['zh']}.html"}

def rel(frm, to):
    return "../" * frm.count("/") + to

def canonical(path):
    p = path[:-len("index.html")] if path.endswith("index.html") else path
    return f"{SITE_URL}/{p}"

# ---------------------------------------------------------------- íconos
ICONS = {
 "shield": '<path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
 "building": '<path d="M4 21V5l8-2v18M12 8h8v13M2 21h20M7.5 8h1M7.5 12h1M7.5 16h1M15.5 12h1M15.5 16h1"/>',
 "network": '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="M12 7.5v4M12 11.5l-5.5 5.5M12 11.5l5.5 5.5"/>',
 "bag": '<path d="M5 8h14l-1 13H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
 "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-3.6 3.2-5.5 6.5-5.5s5.9 1.9 6.5 5.5"/><circle cx="17" cy="9" r="2.5"/><path d="M17.5 14.5c2.2.3 3.6 1.9 4 4.5"/>',
 "chart": '<path d="M3 21h18M6 17v-4M10 17V9M14 17v-6M18 17V5"/>',
 "file": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
 "arrow": '<path d="M7 17L17 7M9 7h8v8"/>',
 "arrow-r": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "arrow-l": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
 "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/>',
 "chev": '<path d="M6 9l6 6 6-6"/>',
}
def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'

SOCIAL = {
 "whatsapp": '<path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2Zm5.8 14.2c-.3.7-1.4 1.3-2 1.4-.5.1-1.1.1-1.8-.1-.4-.1-1-.3-1.7-.6-3-1.3-5-4.3-5.1-4.5-.1-.2-1.2-1.6-1.2-3s.7-2.1 1-2.4c.3-.3.6-.4.8-.4h.6c.2 0 .4 0 .6.5.2.5.8 2 .9 2.1.1.2.1.4 0 .6-.5 1-.9 1-.6 1.5.9 1.6 1.8 2.2 3.2 2.9.2.1.4.1.6-.1.2-.2.7-.8.9-1.1.2-.3.4-.2.7-.1.3.1 1.8.9 2.1 1 .3.2.5.2.6.4.1.2.1.9-.2 1.6Z"/>',
 "telegram": '<path d="m21.5 4.5-3 15.2c-.2 1-.9 1.2-1.7.8l-4.7-3.5-2.3 2.2c-.3.3-.5.5-1 .5l.4-4.9 8.9-8c.4-.3-.1-.5-.6-.2L6.6 13 1.9 11.5c-1-.3-1-1 .2-1.5L20.3 3.3c.8-.3 1.6.2 1.2 1.2Z"/>',
 "wechat": '<path d="M8.5 3C4.9 3 2 5.5 2 8.6c0 1.8 1 3.3 2.5 4.4l-.6 1.9 2.2-1.1c.7.2 1.5.3 2.4.3h.3a5.9 5.9 0 0 1-.2-1.5c0-3.5 3.3-6.3 7.4-6.3h.3C15.6 4.3 12.4 3 8.5 3Zm-2.4 3.9c.6 0 1 .4 1 .9 0 .6-.4 1-1 1-.5 0-1-.4-1-1 0-.5.5-.9 1-.9Zm5 0c.5 0 1 .4 1 .9 0 .6-.5 1-1 1-.6 0-1-.4-1-1 0-.5.4-.9 1-.9ZM16.3 8.2c-3.5 0-6.3 2.4-6.3 5.4S12.8 19 16.3 19c.7 0 1.4-.1 2-.3l1.9 1-.5-1.7c1.3-.9 2.1-2.2 2.1-3.7 0-3-2.8-5.4-6.3-5.4Zm-2 3.2c.5 0 .8.3.8.8 0 .4-.3.8-.8.8-.4 0-.8-.4-.8-.8 0-.5.4-.8.8-.8Zm4 0c.5 0 .8.3.8.8 0 .4-.3.8-.8.8-.4 0-.8-.4-.8-.8 0-.5.4-.8.8-.8Z"/>',
 "instagram": '<path d="M12 7.3A4.7 4.7 0 1 0 12 16.7 4.7 4.7 0 0 0 12 7.3Zm0 7.7a3 3 0 1 1 0-6 3 3 0 0 1 0 6Zm6-7.9a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0ZM21.9 8c-.1-1.6-.4-3-1.6-4.2S17.6 2.2 16 2.1C14.4 2 9.6 2 8 2.1 6.4 2.2 5 2.5 3.8 3.7S2.2 6.4 2.1 8C2 9.6 2 14.4 2.1 16c.1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.6.1 6.4.1 8 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.6.1-6.4 0-8Zm-2 9.7a3.3 3.3 0 0 1-1.9 1.9c-1.3.5-4.4.4-5.9.4s-4.6.1-5.9-.4a3.3 3.3 0 0 1-1.9-1.9C3.8 16.4 3.9 13.4 3.9 12s-.1-4.6.4-5.9A3.3 3.3 0 0 1 6.2 4.2C7.5 3.7 10.6 3.8 12 3.8s4.6-.1 5.9.4a3.3 3.3 0 0 1 1.9 1.9c.5 1.3.4 4.4.4 5.9s.1 4.6-.4 5.9Z"/>',
 "linkedin": '<path d="M20.4 20.5h-3.6v-5.6c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9v5.7H9.3V9h3.4v1.6h.1c.5-.9 1.6-1.8 3.4-1.8 3.6 0 4.3 2.4 4.3 5.5v6.2ZM5.3 7.4a2.1 2.1 0 1 1 0-4.2 2.1 2.1 0 0 1 0 4.2ZM7.1 20.5H3.5V9h3.6v11.5ZM22.2 0H1.8C.8 0 0 .8 0 1.7v20.6c0 .9.8 1.7 1.8 1.7h20.4c1 0 1.8-.8 1.8-1.7V1.7C24 .8 23.2 0 22.2 0Z"/>',
 "google": '<path d="M21.6 12.2c0-.7-.1-1.4-.2-2H12v3.8h5.4a4.6 4.6 0 0 1-2 3v2.5h3.2c1.9-1.7 3-4.3 3-7.3Z" fill="#4285F4"/><path d="M12 22c2.7 0 5-.9 6.6-2.4l-3.2-2.5c-.9.6-2 1-3.4 1-2.6 0-4.8-1.8-5.6-4.1H3.1v2.6A10 10 0 0 0 12 22Z" fill="#34A853"/><path d="M6.4 14c-.2-.6-.3-1.3-.3-2s.1-1.4.3-2V7.4H3.1a10 10 0 0 0 0 9.2L6.4 14Z" fill="#FBBC05"/><path d="M12 5.9c1.5 0 2.8.5 3.8 1.5l2.9-2.9A10 10 0 0 0 3.1 7.4L6.4 10c.8-2.4 3-4.1 5.6-4.1Z" fill="#EA4335"/>',
}
def sicon(name, size=18):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="currentColor" aria-hidden="true">{SOCIAL[name]}</svg>'

def img_size(path):
    with Image.open(os.path.join(ROOT, path)) as im:
        return im.size

# ---------------------------------------------------------------- piezas comunes
def logo(path, lang, white=False):
    name = T[lang]["logo"] + ("-white" if white else "")
    return f'<img class="logo" src="{rel(path, "assets/img/" + name + ".png")}" alt="{e(T[lang]["firm"])}" width="497" height="279">'

def area_link(path, a, lang):
    return rel(path, PAGES["area:" + a["id"]][lang])

def wechat_btn(path, name, wid, qr, cls, inner, link=""):
    return (f'<button type="button" class="{cls}" data-wechat-qr="{rel(path, "assets/team/wechat/" + qr)}" '
            f'data-wechat-name="{e(name)}" data-wechat-id="{wid}" data-wechat-link="{e(link)}">{inner}</button>')

def header(path, key, lang):
    t = T[lang]; n = t["nav"]
    def nl(k):
        cur = ' aria-current="page"' if key == k else ""
        return f'<a href="{rel(path, PAGES[k][lang])}" class="nav__link"{cur}>{n[k]}</a>'
    areas_cur = ' aria-current="page"' if (key == "areas" or key.startswith("area:")) else ""
    dd = "".join(
        f'<li><a href="{area_link(path, a, lang)}"{" aria-current=\"page\"" if key=="area:"+a["id"] else ""}>'
        f'<span class="dd__num">{a["num"]}</span>{e(a["name"][lang])}</a></li>' for a in AREAS)
    sw = '<span aria-hidden="true">|</span>'.join(
        f'<a href="{rel(path, PAGES[key][l])}" hreflang="{HREFLANG[l]}" lang="{T[l]["lang"]}"{" aria-current=\"true\"" if l==lang else ""}>{LANG_LABEL[l]}</a>'
        for l in LANGS)
    return f'''<a class="skip" href="#main">{t["skip"]}</a>
<header class="nav" id="nav">
  <div class="nav__inner">
    <a href="{rel(path, PAGES["home"][lang])}" class="nav__brand">{logo(path, lang)}</a>
    <nav class="nav__menu" id="navMenu" aria-label="{t["nav_label"]}">
      <ul class="nav__list">
        <li>{nl("about")}</li>
        <li class="nav__dd" data-dd>
          <a href="{rel(path, PAGES["areas"][lang])}" class="nav__link"{areas_cur}>{n["areas"]}</a>
          <button class="nav__dd-btn" type="button" aria-expanded="false" aria-label="{n["areas"]}" data-dd-btn>{icon("chev")}</button>
          <div class="dd" data-dd-panel>
            <ul>{dd}</ul>
            <a class="dd__all" href="{rel(path, PAGES["areas"][lang])}">{t["all_areas"]} {icon("arrow-r","ico ico--s")}</a>
          </div>
        </li>
        <li>{nl("intl")}</li>
        <li>{nl("team")}</li>
        <li>{nl("contact")}</li>
      </ul>
      <div class="nav__mobile-extra">
        <a href="{rel(path, PAGES["contact"][lang])}" class="btn btn--blue">{t["cta"]}</a>
      </div>
    </nav>
    <div class="lang" role="group" aria-label="Idioma / Language / 语言">{sw}</div>
    <a href="{rel(path, PAGES["contact"][lang])}" class="btn btn--blue nav__cta">{t["cta"]}</a>
    <button class="nav__burger" id="navBurger" type="button" aria-label="{t["menu_open"]}" aria-controls="navMenu" aria-expanded="false" data-open="{t["menu_open"]}" data-close="{t["menu_close"]}"><span></span><span></span><span></span></button>
  </div>
</header>'''

def contact_links(path, lang, cls="links"):
    wa = CONTACT["whatsapp"][lang]; w = CONTACT["wechat"]
    items = [f'<a href="mailto:{CONTACT["email"]}">{icon("mail","ico ico--s")}<span>{CONTACT["email"]}</span></a>',
             f'<a href="https://wa.me/{wa}" target="_blank" rel="noopener">{sicon("whatsapp",16)}<span>WhatsApp</span></a>']
    wechat = wechat_btn(path, T[lang]["firm"], w["id"], w["qr"], "linkbtn", f'{sicon("wechat",16)}<span>WeChat</span>', w.get("link", ""))
    if lang == "zh":
        items.insert(1, wechat)
    else:
        items.append(wechat)
    items.append(f'<a href="{CONTACT["linkedin"]}" target="_blank" rel="noopener">{sicon("linkedin",16)}<span>LinkedIn</span></a>')
    items.append(f'<a href="{CONTACT["instagram"]}" target="_blank" rel="noopener">{sicon("instagram",16)}<span>Instagram</span></a>')
    return f'<div class="{cls}">' + "".join(items) + '</div>'

def footer(path, lang):
    t = T[lang]; f = t["footer"]; n = t["nav"]
    areas = "".join(f'<li><a href="{area_link(path,a,lang)}">{e(a["name"][lang])}</a></li>' for a in AREAS)
    firm = "".join(f'<li><a href="{rel(path, PAGES[k][lang])}">{n[k]}</a></li>' for k in ("about","intl","team","contact"))
    year = datetime.date.today().year
    return f'''<footer class="footer">
  <div class="footer__inner">
    <div class="footer__brand">
      {logo(path, lang, white=True)}
      <p class="footer__eyebrow">{t["eyebrow"]}</p>
      <p class="footer__slogan">{t["slogan1"]}<br><em>{t["slogan2"]}</em></p>
    </div>
    <div class="footer__col"><h2>{f["areas"]}</h2><ul>{areas}</ul></div>
    <div class="footer__col"><h2>{f["firm"]}</h2><ul>{firm}</ul></div>
    <div class="footer__col"><h2>{f["contact"]}</h2>{contact_links(path, lang, "footer__links")}</div>
  </div>
  <div class="footer__bottom"><p>© {year} {e(t["firm"])}. {f["rights"]}</p><p>{f["city"]}</p></div>
</footer>'''

def wechat_modal(lang):
    s = T[lang]["team"]
    return f'''<div class="wechat-modal" id="wechatModal" hidden>
  <div class="wechat-modal__backdrop" data-wechat-close></div>
  <div class="wechat-modal__panel" role="dialog" aria-modal="true" aria-labelledby="wechatModalName">
    <button type="button" class="wechat-modal__close" data-wechat-close aria-label="{s["close"]}">✕</button>
    <p class="wechat-modal__name" id="wechatModalName"></p>
    <img class="wechat-modal__qr" id="wechatModalImg" src="" alt="WeChat QR">
    <a class="btn btn--blue wechat-modal__open" id="wechatModalLink" href="#" target="_blank" rel="noopener" hidden>{sicon("wechat",16)}{s["wechat_open"]}</a>
    <p class="wechat-modal__hint">{s["wechat_hint"]}</p>
    <button type="button" class="wechat-modal__copy" id="wechatModalCopy" data-copied="{s["copied"]}"><span id="wechatModalId"></span></button>
  </div>
</div>'''

FONT_URL = "https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap"

def page(path, key, lang, title, desc, body, body_class=""):
    t = T[lang]
    css = rel(path, "assets/css/site.css") + "?v=" + VERSION
    js = rel(path, "assets/js/site.js") + "?v=" + VERSION
    alts = "\n".join(f'<link rel="alternate" hreflang="{HREFLANG[l]}" href="{canonical(PAGES[key][l])}">' for l in LANGS)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{canonical(PAGES[key]["es"])}">'
    wa = CONTACT["whatsapp"][lang]
    labels = json.dumps(t["contact"]["labels"], ensure_ascii=False)
    return f'''<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical(path)}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(t["firm"])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical(path)}">
<meta property="og:image" content="{SITE_URL}/assets/img/{t["logo"]}.png">
<meta property="og:locale" content="{t["locale"]}">
<meta name="theme-color" content="#123F7A">
<link rel="icon" href="{rel(path, "favicon.svg")}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONT_URL}" rel="stylesheet">
<link rel="stylesheet" href="{css}">
</head>
<body class="lang-{lang} {body_class}" data-lang="{lang}" data-whatsapp="{wa}" data-labels='{e(labels)}'>
{header(path, key, lang)}
<main id="main">
{body}
</main>
{footer(path, lang)}
{wechat_modal(lang)}
<script src="{js}" defer></script>
</body>
</html>
'''

def paras(lst, cls=""):
    c = f' class="{cls}"' if cls else ""
    return "".join(f"<p{c}>{e(p)}</p>" for p in lst)

def btn(href, label, kind="blue", arrow=True, extra=""):
    a = icon("arrow-r", "ico ico--s") if arrow else ""
    return f'<a href="{href}" class="btn btn--{kind}"{extra}>{e(label)}{a}</a>'

def contact_href(path, lang, area_id=None):
    h = rel(path, PAGES["contact"][lang])
    return h + (f"?area={area_id}" if area_id else "") + "#form"

# ---------------------------------------------------------------- secciones
def sec_hero(path, lang):
    t = T[lang]; h = t["hero"]
    return f'''<section class="hero">
  <div class="hero__map" aria-hidden="true"><img src="{rel(path, "assets/img/world-map.svg")}" alt=""></div>
  <div class="wrap hero__inner">
    <p class="eyebrow eyebrow--light">{t["eyebrow"]}</p>
    <h1 class="hero__title">{e(h["title"])}</h1>
    <div class="hero__sub">{paras(h["sub"])}</div>
    <div class="hero__actions">
      {btn(rel(path, PAGES["areas"][lang]), h["b1"], "white")}
      {btn(contact_href(path, lang), h["b2"], "outline-light", arrow=False)}
    </div>
  </div>
</section>'''

def sec_clients(path, lang):
    """Franja de logos de clientes que pasa sola (como Eguía). Tamaños igualados por superficie visual."""
    items = []
    for slug, name in CLIENTS:
        src = f"assets/img/clientes/{slug}.png"
        w, h = img_size(src)
        ratio = w / h
        area = 2900.0                              # px² de "tinta" objetivo por logo
        hh = min(56.0, math.sqrt(area / ratio)); ww = hh * ratio
        if ww > 150: ww = 150.0; hh = ww / ratio
        alt = name if name != "Cliente" else f"Cliente de {T['es']['firm']}"
        items.append(f'<li><img src="{rel(path, src)}" alt="{e(alt)}" width="{ww:.0f}" height="{hh:.0f}" loading="eager" decoding="async"></li>')
    row = "".join(items)
    dup = row.replace('<li>', '<li aria-hidden="true">').replace(' alt="', ' data-alt="').replace(' data-alt="', ' alt="" data-alt="')
    return f'''<section class="clients" aria-label="{e(T[lang]["clients"]["title"])}">
  <p class="clients__title">{T[lang]["clients"]["title"]}</p>
  <div class="clients__viewport">
    <ul class="clients__track">{row}{dup}</ul>
  </div>
</section>'''

def team_cards(path, lang, full=False):
    out = []
    for m in TEAM:
        lines = "".join(f'<span>{e(x)}</span>' for x in m["lines"][lang])
        area = f'<span class="tm__area">{e(m["area"][lang])}</span>' if m.get("area") else ""
        links = ""
        if full:
            ch = []
            if m.get("whatsapp"):
                ch.append(f'<a href="https://wa.me/{m["whatsapp"]}" class="chip" target="_blank" rel="noopener" aria-label="WhatsApp {e(m["name"])}">{sicon("whatsapp",14)}</a>')
            if m.get("telegram"):
                ch.append(f'<a href="https://t.me/{m["telegram"]}" class="chip" target="_blank" rel="noopener" aria-label="Telegram {e(m["name"])}">{sicon("telegram",14)}</a>')
            if m.get("wechat"):
                w = m["wechat"]
                ch.append(wechat_btn(path, m["name"], w["id"], w["qr"], "chip", sicon("wechat",14), w.get("link", "")).replace('<button', f'<button aria-label="WeChat {e(m["name"])}"', 1))
            if ch:
                links = '<div class="tm__links">' + "".join(ch) + '</div>'
        out.append(f'''<article class="tm reveal">
  <div class="tm__photo"><img src="{rel(path, "assets/team/" + m["photo"])}" alt="{e(m["name"])}" loading="lazy"></div>
  <h3 class="tm__name">{e(m["name"])}</h3>
  <p class="tm__lines">{lines}{area}</p>
  {links}
</article>''')
    return f'<div class="team-grid{" team-grid--full" if full else ""}">' + "".join(out) + '</div>'

def sec_team(path, lang):
    s = T[lang]["team"]
    return f'''<section class="section section--team" id="equipo">
  <div class="wrap">
    <div class="split split--head reveal">
      <div>
        <p class="eyebrow">{s["eyebrow"]}</p>
        <h2 class="h2">{e(s["title"])}</h2>
      </div>
      <div class="prose">{paras(s["body"][:1])}</div>
    </div>
    {team_cards(path, lang)}
    <div class="center reveal">{btn(rel(path, PAGES["team"][lang]), s["button"], "outline")}</div>
  </div>
</section>'''

def sec_about(path, lang, full=False):
    a = T[lang]["about"]
    more = "" if full else f'<a class="link-arrow" href="{rel(path, PAGES["about"][lang])}">{T[lang]["learn_more"]} {icon("arrow-r","ico ico--s")}</a>'
    return f'''<section class="section section--ivory">
  <div class="wrap split split--about">
    <div class="since reveal">
      <span class="since__label">{a["since_label"]}</span>
      <span class="since__year">{a["since"]}</span>
    </div>
    <div class="reveal">
      <p class="eyebrow">{a["eyebrow"]}</p>
      <h2 class="h2">{e(a["title"])}</h2>
      <div class="prose">{paras(a["body"])}</div>
      {more}
    </div>
  </div>
</section>'''

def area_cards(path, lang):
    out = []
    for a in AREAS:
        title = a.get("card_title", a["name"])[lang]
        out.append(f'''<a class="card reveal" href="{area_link(path,a,lang)}">
  <div class="card__top">{icon(a["icon"], "ico ico--lg")}<span class="card__num">{a["num"]}</span></div>
  <h3 class="card__title">{e(title)}</h3>
  <p class="card__text">{e(a["card"][lang])}</p>
  <span class="card__more">{T[lang]["learn_more"]} {icon("arrow","ico ico--s")}</span>
</a>''')
    return '<div class="cards">' + "".join(out) + '</div>'

def sec_areas(path, lang):
    s = T[lang]["areas"]
    return f'''<section class="section" id="areas">
  <div class="wrap">
    <div class="section__head reveal">
      <p class="eyebrow">{s["eyebrow"]}</p>
      <h2 class="h2">{e(s["title"])}</h2>
      <p class="lede">{e(s["text"])}</p>
    </div>
    {area_cards(path, lang)}
  </div>
</section>'''

def sec_intl(path, lang, full=False):
    s = T[lang]["intl"]
    lis = "".join(f'<li>{icon("check","ico ico--s")}<span>{e(x)}</span></li>' for x in s["services"])
    more = "" if full else f'<a class="link-arrow link-arrow--light" href="{rel(path, PAGES["intl"][lang])}">{T[lang]["learn_more"]} {icon("arrow-r","ico ico--s")}</a>'
    return f'''<section class="section section--blue intl">
  <div class="wrap">
    <div class="intl__grid">
      <div class="reveal">
        <p class="eyebrow eyebrow--light">{s["eyebrow"]}</p>
        <h2 class="h2">{e(s["title"])}</h2>
        <div class="prose prose--light">{paras(s["body"])}</div>
        {more}
      </div>
      <div class="intl__services reveal">
        <h3 class="intl__services-title">{s["services_title"]}</h3>
        <ul class="checklist checklist--light">{lis}</ul>
      </div>
    </div>
    <div class="intl__map reveal" aria-hidden="true"><img src="{rel(path, "assets/img/world-map.svg")}" alt="" loading="lazy"></div>
  </div>
</section>'''

def sec_foreign(path, lang):
    s = T[lang]["foreign"]
    exp = next(a for a in AREAS if a["id"] == "expansion")
    return f'''<section class="section section--ivory">
  <div class="wrap split">
    <div class="reveal">
      <p class="eyebrow">{s["eyebrow"]}</p>
      <h2 class="h2">{e(s["title"])}</h2>
    </div>
    <div class="reveal">
      <div class="prose">{paras(s["body"])}</div>
      {btn(area_link(path, exp, lang), s["button"], "blue")}
    </div>
  </div>
</section>'''

def sec_external(path, lang):
    s = T[lang]["external"]
    return f'''<section class="section">
  <div class="wrap">
    <div class="panel reveal">
      <div>
        <p class="eyebrow eyebrow--light">{s["eyebrow"]}</p>
        <h2 class="h2">{e(s["title"])}</h2>
      </div>
      <div>
        <div class="prose prose--light">{paras(s["body"])}</div>
        {btn(contact_href(path, lang, "corporativo"), s["button"], "white")}
      </div>
    </div>
  </div>
</section>'''

def sec_reviews(path, lang):
    r = T[lang]["reviews"]
    cards = "".join(f'''<article class="review">
  <p class="review__stars" aria-label="5/5">★★★★★</p>
  <p class="review__text">{e(txt)}</p>
  <p class="review__author"><span class="review__avatar" aria-hidden="true">{e(name[0])}</span>{e(name)}</p>
</article>''' for name, txt in REVIEWS)
    note = f'<p class="reviews__note">{r["note"]}</p>' if r["note"] else ""
    return f'''<section class="section section--ivory reviews">
  <div class="wrap">
    <div class="reviews__head reveal">
      <div>
        <p class="eyebrow">{sicon("google",14)} {r["eyebrow"]}</p>
        <h2 class="h2">{e(r["title"])}</h2>
        {note}
      </div>
      <div class="reviews__actions">
        <button type="button" class="round-btn" data-rev-prev aria-label="{r["prev"]}">{icon("arrow-l","ico ico--s")}</button>
        <button type="button" class="round-btn" data-rev-next aria-label="{r["next"]}">{icon("arrow-r","ico ico--s")}</button>
      </div>
    </div>
    <div class="reviews__track" data-rev-track tabindex="0">{cards}</div>
    <div class="reviews__links">
      <a class="link-arrow" href="{CONTACT["google_reviews"]}" target="_blank" rel="noopener">{r["all"]} {icon("arrow","ico ico--s")}</a>
      <a class="link-arrow" href="{CONTACT["google_reviews"]}" target="_blank" rel="noopener">{r["leave"]} {icon("arrow","ico ico--s")}</a>
    </div>
  </div>
</section>'''

def sec_assoc(path, lang):
    out = []
    for slug, alt in ASSOCIATIONS:
        src = f"assets/img/instituciones/{slug}.png"
        w, h = img_size(src); ratio = w / h
        hh = min(78.0, math.sqrt(7200 / ratio)); ww = hh * ratio
        if ww > 210: ww = 210.0; hh = ww / ratio
        out.append(f'<li><img src="{rel(path, src)}" alt="{e(alt)}" width="{ww:.0f}" height="{hh:.0f}" loading="lazy"></li>')
    return f'''<section class="assoc">
  <div class="wrap">
    <p class="assoc__title">{T[lang]["assoc"]["title"]}</p>
    <ul class="assoc__logos">{"".join(out)}</ul>
  </div>
</section>'''

def sec_cta(path, lang, title=None, text=None, area_id=None):
    c = T[lang]["contact"]
    return f'''<section class="cta">
  <div class="wrap cta__inner reveal">
    <div>
      <h2 class="h2">{e(title or c["title"])}</h2>
      <p>{e(text or c["text"])}</p>
    </div>
    {btn(contact_href(path, lang, area_id), T[lang]["cta"], "white")}
  </div>
</section>'''

def page_hero(lang, eyebrow, title, lede=None, extra=""):
    l = f'<p class="page-hero__lede">{e(lede)}</p>' if lede else ""
    return f'''<section class="page-hero">
  <div class="wrap">
    <p class="eyebrow eyebrow--light">{eyebrow}</p>
    <h1 class="page-hero__title">{e(title)}</h1>
    {l}{extra}
  </div>
</section>'''

def contact_form(lang):
    c = T[lang]["contact"]; f = c["fields"]
    opts = "".join(f'<option value="{a["id"]}">{e(a["name"][lang])}</option>' for a in AREAS)
    msgs = json.dumps({"sending": c["sending"], "ok": c["ok"], "err": c["err"], "wa": c["wa_redirect"]}, ensure_ascii=False)
    return f'''<form class="form" id="form" novalidate data-msgs='{e(msgs)}'>
  <div class="form__row">
    <label class="field"><span>{f["name"]} *</span><input type="text" name="nombre" autocomplete="name" required></label>
    <label class="field"><span>{f["company"]}</span><input type="text" name="empresa" autocomplete="organization"></label>
  </div>
  <div class="form__row">
    <label class="field"><span>{f["country"]}</span><input type="text" name="pais" autocomplete="country-name"></label>
    <label class="field"><span>{f["email"]} *</span><input type="email" name="email" autocomplete="email" required></label>
  </div>
  <label class="field"><span>{f["area"]}</span>
    <select name="area"><option value="">{c["area_placeholder"]}</option>{opts}<option value="otra">{c["area_other"]}</option></select>
  </label>
  <label class="field"><span>{f["message"]} *</span><textarea name="mensaje" rows="5" required></textarea></label>
  <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <button type="submit" class="btn btn--blue btn--full">{c["submit"]}{icon("arrow-r","ico ico--s")}</button>
  <p class="form__note" role="status" aria-live="polite"></p>
</form>'''

# ---------------------------------------------------------------- páginas
def build_home(lang):
    path = PAGES["home"][lang]; m = T[lang]["meta"]["home"]
    body = (sec_hero(path, lang) + sec_clients(path, lang) + sec_team(path, lang) + sec_about(path, lang)
            + sec_areas(path, lang) + sec_intl(path, lang) + sec_foreign(path, lang) + sec_external(path, lang)
            + sec_reviews(path, lang) + sec_assoc(path, lang) + sec_cta(path, lang))
    return path, page(path, "home", lang, m[0], m[1], body, "is-home")

def build_about(lang):
    path = PAGES["about"][lang]; m = T[lang]["meta"]["about"]; t = T[lang]
    about = sec_about(path, lang, full=True).replace(
        '<h2 class="h2">' + e(t["about"]["title"]) + '</h2>', '<h2 class="h2">' + e(t["slogan1"]) + '</h2>', 1)
    body = (page_hero(lang, t["about"]["eyebrow"], t["about"]["title"], t["slogan2"])
            + about + sec_external(path, lang) + sec_reviews(path, lang) + sec_assoc(path, lang) + sec_cta(path, lang))
    return path, page(path, "about", lang, m[0], m[1], body)

def build_areas(lang):
    path = PAGES["areas"][lang]; m = T[lang]["meta"]["areas"]; s = T[lang]["areas"]
    cards = f'<section class="section"><div class="wrap">{area_cards(path, lang)}</div></section>'
    body = page_hero(lang, s["eyebrow"], s["title"], s["text"]) + cards + sec_cta(path, lang)
    return path, page(path, "areas", lang, m[0], m[1], body)

def build_intl(lang):
    path = PAGES["intl"][lang]; m = T[lang]["meta"]["intl"]; s = T[lang]["intl"]
    body = (page_hero(lang, s["eyebrow"], s["title"], T[lang]["slogan2"])
            + sec_intl(path, lang, full=True) + sec_foreign(path, lang) + sec_cta(path, lang))
    return path, page(path, "intl", lang, m[0], m[1], body)

def build_team(lang):
    path = PAGES["team"][lang]; m = T[lang]["meta"]["team"]; s = T[lang]["team"]
    body = (page_hero(lang, s["eyebrow"], s["title"]) +
            f'''<section class="section"><div class="wrap">
  <div class="prose prose--wide reveal">{paras(s["body"])}</div>
  {team_cards(path, lang, full=True)}
</div></section>''' + sec_assoc(path, lang) + sec_cta(path, lang))
    return path, page(path, "team", lang, m[0], m[1], body)

def build_contact(lang):
    path = PAGES["contact"][lang]; m = T[lang]["meta"]["contact"]; c = T[lang]["contact"]
    body = (page_hero(lang, c["eyebrow"], c["title"], c["text"]) +
            f'''<section class="section section--ivory"><div class="wrap contact">
  <aside class="contact__info">
    <a class="contact__mail" href="mailto:{CONTACT["email"]}">{CONTACT["email"]}</a>
    <p class="contact__label">{c["channels"]}</p>
    {contact_links(path, lang, "contact__links")}
  </aside>
  {contact_form(lang)}
</div></section>''')
    return path, page(path, "contact", lang, m[0], m[1], body)

def build_area(a, lang):
    key = "area:" + a["id"]; path = PAGES[key][lang]; t = T[lang]; ap = t["area_page"]
    sub = a.get("subname", {}).get(lang, "")
    extra_hero = f'<p class="page-hero__alt">{e(sub)}</p>' if sub else ""
    hero = f'''<section class="page-hero page-hero--area">
  <div class="wrap">
    <a class="crumb" href="{rel(path, PAGES["areas"][lang])}">{t["nav"]["areas"]}</a>
    <div class="page-hero__area">
      <span class="page-hero__num">{a["num"]}</span>
      <div>
        <h1 class="page-hero__title">{e(a["name"][lang])}</h1>
        {extra_hero}
      </div>
    </div>
  </div>
</section>'''
    lis = "".join(f'<li>{icon("check","ico ico--s")}<span>{e(x)}</span></li>' for x in a["services"][lang])
    extra = ""
    if a.get("extra"):
        x = a["extra"]
        extra = f'''<div class="callout reveal">
  <h2 class="callout__title">{e(x["title"][lang])}</h2>
  <p>{e(x["text"][lang])}</p>
  {btn(contact_href(path, lang, a["id"]), x["button"][lang], "blue")}
</div>'''
    others = "".join(f'<li><a href="{area_link(path,o,lang)}"><span class="dd__num">{o["num"]}</span>{e(o["name"][lang])}</a></li>' for o in AREAS if o["id"] != a["id"])
    body = hero + f'''<section class="section">
  <div class="wrap area">
    <article class="area__main">
      <div class="area__intro reveal">
        {icon(a["icon"], "ico ico--xl")}
        <h2 class="h2">{e(a["headline"][lang])}</h2>
        <div class="prose">{paras(a["body"][lang])}</div>
      </div>
      <div class="reveal">
        <h2 class="h3">{ap["services"]}</h2>
        <ul class="checklist checklist--cols">{lis}</ul>
      </div>
      {extra}
    </article>
    <aside class="area__side">
      <div class="side-box">
        <p class="side-box__title">{ap["cta_title"]}</p>
        <p>{ap["cta_text"]}</p>
        {btn(contact_href(path, lang, a["id"]), t["cta"], "white")}
      </div>
      <nav class="side-nav" aria-label="{ap["other"]}">
        <p class="side-nav__title">{ap["other"]}</p>
        <ul>{others}</ul>
      </nav>
    </aside>
  </div>
</section>''' + sec_cta(path, lang, ap["cta_title"], ap["cta_text"], a["id"])
    title = f'{a["name"][lang]} — {t["firm"]}'
    return path, page(path, key, lang, title, a["card"][lang], body)

def build_404():
    lang = "es"; t = T[lang]; nf = t["notfound"]
    path = "404.html"
    btns = "".join(btn("/" + PAGES["home"][l].replace("index.html", ""), T[l]["notfound"][2], "white" if l == "es" else "outline-light", arrow=(l == "es")) for l in LANGS)
    body = f'''<section class="page-hero page-hero--404"><div class="wrap">
  <p class="eyebrow eyebrow--light">404</p>
  <h1 class="page-hero__title">{nf[0]}</h1>
  <p class="page-hero__lede">{nf[1]}<br>{T["en"]["notfound"][1]}<br>{T["zh"]["notfound"][1]}</p>
  <div class="hero__actions">{btns}</div>
</div></section>'''
    h = page(path, "home", lang, "404 — " + t["firm"], nf[1], body)
    # la 404 se sirve en cualquier ruta: links absolutos
    h = re.sub(r'(href|src)="(?!https?:|mailto:|/|#)([^"]+)"', r'\1="/\2"', h)
    h = re.sub(r'data-wechat-qr="(?!/)([^"]+)"', r'data-wechat-qr="/\1"', h)
    return path, h

def redirect(target):
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><title>POI & Asociados</title>
<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{SITE_URL}/{target.replace("index.html","")}">
<meta name="robots" content="noindex"></head><body><a href="{target}">POI & Asociados</a></body></html>'''

def sitemap():
    urls = []
    for key, d in PAGES.items():
        for l in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HREFLANG[x]}" href="{canonical(d[x])}"/>' for x in LANGS)
            urls.append(f"<url><loc>{canonical(d[l])}</loc>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")

def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(content)

def main():
    out = []
    for lang in LANGS:
        for fn in (build_home, build_about, build_areas, build_intl, build_team, build_contact):
            out.append(fn(lang))
        for a in AREAS:
            out.append(build_area(a, lang))
    out.append(build_404())
    for p, c in out:
        write(p, c)
    write("argentina.html", redirect("index.html"))
    write("estados-unidos.html", redirect("en/index.html"))
    write("sitemap.xml", sitemap())
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"OK: {len(out)} páginas generadas")

if __name__ == "__main__":
    main()
