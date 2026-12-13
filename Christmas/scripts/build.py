#!/usr/bin/env python3
"""
Builds the Seoulmate TV menu from data/menu.json.

  python scripts/build.py            -> writes index.html and css/timings.css
  python scripts/build.py --single   -> also writes dist/menu-single-file.html
                                        (everything embedded, for a TV / USB stick)

Edit prices, names, descriptions and sauces in data/menu.json, then run this script.
"""
import base64, json, mimetypes, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = 'assets/images/'

menu = json.loads((ROOT / 'data/menu.json').read_text(encoding='utf-8'))
LOOP = float(menu.get('loop_seconds', 24))
CHRISTMAS = menu.get('theme') == 'christmas'


def price(p):
    euros, cents = p.split(',')
    return f'{euros}<span>,{cents}</span>'


def keyframes(name, points):
    """points: list of (seconds, css) inside one loop -> @keyframes with % positions."""
    points = sorted(points)
    return '@keyframes %s{%s}\n' % (name, ''.join('%.3f%%{%s}' % (t / LOOP * 100, css) for t, css in points))


# ------------------------------------------------------------------ top row
HID_DN = 'transform:translateY(110%);opacity:0'
SHOW = 'transform:translateY(0);opacity:1'
HID_UP = 'transform:translateY(-110%);opacity:0'
SAUCE_SLOT = 6.0          # a sauce card starts every 6 s (K2 at 0 s, K4 at 6 s, ...)
SAUCE_STEP = 1.4          # each sauce name is shown for ~1.4 s

timings = ''
cards = ''
sauce_index = 0
for k, d in enumerate(menu['top_row']):
    cid = d['code'].lower()
    sauce_html = ''
    if d.get('homemade_sauce'):
        t0 = sauce_index * SAUCE_SLOT
        sauce_index += 1
        # "HOMEMADE SAUCES" slides up and out, the three sauces come in from below one by one, then the label returns
        timings += keyframes('lbl-' + cid, [(0, SHOW), (t0, SHOW), (t0 + .3, HID_UP), (t0 + 4.28, HID_UP),
                                            (t0 + 4.29, HID_DN), (t0 + 4.6, SHOW), (LOOP, SHOW)])
        items = ''
        for i, s in enumerate(menu['sauces']):
            a = t0 + .15 + SAUCE_STEP * i
            timings += keyframes(f'sx-{cid}-{i}', [(0, HID_DN), (a, HID_DN), (a + .3, SHOW), (a + 1.1, SHOW),
                                                   (a + 1.4, HID_UP), (a + 1.41, HID_DN), (LOOP, HID_DN)])
            items += (f'<span style="animation-name:sx-{cid}-{i}"><span class="pill" '
                      f'style="background:{s["color"]};color:{s["text_color"]}">{s["name"]}</span></span>')
        sauce_html = (f'<div class="sauce"><span class="pl">+</span><div class="slot">'
                      f'<span style="animation-name:lbl-{cid}">HOMEMADE SAUCES</span>{items}</div></div>')
    cards += f'''<div class="cell in" style="animation-delay:{.3 + k * .08:.2f}s"><div class="card">
  <div class="name"><span class="code">{d["code"]}</span>{d["name"]}</div>
  <div class="bowlwrap" style="--d:-{k % 6:.0f}s"><div class="pop"><div class="float"><img src="{IMG}{d["image"]}" alt="{d["name"]}"></div></div><div class="price">{price(d["price"])}</div></div>
  <div class="desc">{d["description"]}</div>{sauce_html}
</div></div>
'''

# ------------------------------------------------------------------ bottom row
SPICY = (f'<span class="spicy"><img class="fire" src="{IMG}fire.png" alt=""><img class="fire f2" src="{IMG}fire.png" alt="">'
         f'<img class="chili" src="{IMG}chili.png" alt="scharf"></span>')
LEAF = ('<svg viewBox="0 0 24 24"><path fill="#fff" d="M21 3C10 3 4 8 4 15c0 2 .6 3.6 1.5 4.8L3 22l1.4 1.4 2.6-2.6C8.3 21.6 9.6 '
        '22 11 22c7 0 10-7 10-19zM8 18c2-5 5-8 9-10-3 3-6 6-9 10z"/></svg>')
specials = ''
for j, d in enumerate(menu['bottom_row']):
    if d.get('code_image'):
        code = f'<span class="code ko"><img src="{IMG}{d["code_image"]}" alt="{d.get("code_alt", "")}"></span>'
    else:
        code = f'<span class="code">{d["code"]}</span>'
    if d.get('description'):
        cls = 'd nw' if d.get('description_nowrap') else 'd'
        desc = f'<div class="{cls}">{d["description"]}</div>'
    else:
        desc = '<div style="height:10px"></div>'
    opts = ''
    for o in d.get('options', []):
        badge = f'<span class="vegan">{LEAF}VEGAN</span>' if o.get('vegan') else ''
        opts += f'<div class="opt">{o["label"]}{badge}<span class="x">{o.get("extra", "")}</span></div>'
    specials += f'''<div class="cell in" style="animation-delay:{1.2 + j * .12:.2f}s"><div class="sp">
  <div class="bowlwrap" style="--d:-{(6 + j) % 6:.0f}s"><div class="pop"><div class="float"><img src="{IMG}{d["image"]}" alt="{d["name"]}"></div></div><div class="price">{price(d["price"])}</div></div>
  <div class="txt"><div class="name">{code}{d["name"]}{SPICY if d.get("spicy") else ""}</div>{desc}{opts}</div>
</div></div>
'''

# ------------------------------------------------------------------ info bar
filling = ''.join(f'<span class="it">{f}</span>' for f in menu['filling'])
saucebar = ''.join(f'<span class="it"><i style="background:{s["color"]}"></i>{s["name"]}</span>' for s in menu['sauces'])

html = (ROOT / 'templates/index.template.html').read_text(encoding='utf-8')
logo = (ROOT / IMG / 'logo-animated.svg').read_text(encoding='utf-8')
logo = re.sub(r'<metadata>.*?</metadata>', '', logo, flags=re.S)  # editors sometimes add invisible metadata
logo = re.sub(r'\s+xmlns:c2pa="[^"]*"', '', logo)
html = (html.replace('{{cards6}}', cards).replace('{{specials}}', specials)
            .replace('{{filling}}', filling).replace('{{saucebar}}', saucebar))

# ------------------------------------------------------------------ Christmas layer
if CHRISTMAS:
    random.seed(7)  # fixed seed = the same snowfall every build

    def flake(size, col, op):
        arms = ''.join(f'<g transform="rotate({a} 12 12)"><path d="M12 12V1.5M12 5l-3-3M12 5l3-3M12 8.5l-2.4-2.4M12 8.5l2.4-2.4"/></g>'
                       for a in range(0, 360, 60))
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="1.6" '
                f'stroke-linecap="round" style="opacity:{op}">{arms}</svg>')

    snow = ''
    for i in range(34):
        x = random.uniform(10, 1900); dur = random.choice([12, 12, 24]); dl = -random.uniform(0, dur)
        sw = random.choice([4, 6, 8]); sd = -random.uniform(0, sw)
        if i % 4 == 0:
            inner = flake(random.uniform(12, 18), '#F6EDDC', round(random.uniform(.35, .55), 2))
        else:
            r = random.uniform(2, 4.2)
            inner = (f'<svg width="{2 * r:.1f}" height="{2 * r:.1f}"><circle cx="{r:.1f}" cy="{r:.1f}" r="{r:.1f}" '
                     f'fill="#F6EDDC" opacity="{random.uniform(.35, .7):.2f}"/></svg>')
        snow += (f'<div class="flk" style="left:{x:.0f}px;animation-duration:{dur}s;animation-delay:{dl:.2f}s">'
                 f'<i style="animation-duration:{sw}s;animation-delay:{sd:.2f}s">{inner}</i></div>')

    # Santa hats on the two logo characters (inside the SVG so they bob with them)
    hat = f'<image href="{IMG}santa-hat.png" x="-307" y="-277" width="494" height="380"/>'
    hats = (f'<g transform="translate(470 186) rotate(-8)">{hat}</g>'
            f'<g transform="translate(1180 164) rotate(8) scale(-1 1)">{hat}</g>')
    # insert the hats just before the end of the animated "scene" group (the </g> right after the last heart);
    # this works whether or not an editor has added <metadata> to the SVG
    i = logo.index('id="lg-heart-r"'); j = logo.index('</g>', i)
    logo = logo[:j] + hats + logo[j:]
    logo = logo.replace('viewBox="-15 -25 1670 815"', 'viewBox="-15 -122 1670 912"', 1)

    def ornament(x, string_len, w, src, delay):
        return (f'<div class="orn" style="left:{x - w / 2:.0f}px;width:{w}px;animation-delay:{delay}s">'
                f'<div style="width:1.5px;height:{string_len}px;margin:0 auto;background:#F4F1EC;opacity:.7"></div>'
                f'<img src="{IMG}{src}" style="display:block;width:{w}px;margin-top:-{w * 0.03:.0f}px" alt=""></div>')

    ornaments = (ornament(230, 6, 92, 'bauble-red.png', 0) + ornament(1690, 6, 92, 'bauble-gold.png', -2)
                 + ornament(1560, 12, 68, 'bauble-red.png', -1))
    santa = f'<img class="hand" src="{IMG}santa-hand.png" alt=""><img src="{IMG}santa-body.png" alt="Santa">'
    peek = f'<img class="hand" src="{IMG}santa-hand.png" alt=""><img src="{IMG}santa-body.png" alt="">'
    html = (html.replace('{{snow}}', snow).replace('{{ornaments}}', ornaments)
                .replace('{{qhat}}', f'<img class="qhat" src="{IMG}santa-hat.png" alt="">')
                .replace('{{flakeicon}}', f'<div class="santa">{santa}</div>')
                .replace('{{peek}}', f'<div class="peek">{peek}</div>'))

html = html.replace('{{logo}}', logo)
left = re.findall(r'\{\{\w+\}\}', html)
assert not left, f'unfilled placeholders: {left}'

(ROOT / 'index.html').write_text(html, encoding='utf-8')
(ROOT / 'css/timings.css').write_text('/* Generated by scripts/build.py – do not edit by hand. */\n' + timings, encoding='utf-8')
print('wrote index.html and css/timings.css')

# ------------------------------------------------------------------ optional single-file build
if '--single' in sys.argv:
    def data_uri(path):
        mime = mimetypes.guess_type(str(path))[0] or ('image/webp' if path.suffix == '.webp' else 'application/octet-stream')
        if path.suffix == '.ttf':
            mime = 'font/ttf'
        return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()

    css = ''
    for name in ['style.css', 'timings.css']:
        c = (ROOT / 'css' / name).read_text(encoding='utf-8')
        css += re.sub(r'url\("\.\./([^"]+)"\)', lambda m: f'url({data_uri(ROOT / m.group(1))})', c)
    js = (ROOT / 'js/main.js').read_text(encoding='utf-8')
    single = html.replace('<link rel="stylesheet" href="css/style.css">\n<link rel="stylesheet" href="css/timings.css">',
                          f'<style>\n{css}</style>')
    single = single.replace('<script src="js/main.js"></script>', f'<script>\n{js}</script>')
    single = re.sub(r'(src|href)="(assets/[^"]+)"', lambda m: f'{m.group(1)}="{data_uri(ROOT / m.group(2))}"', single)
    (ROOT / 'dist').mkdir(exist_ok=True)
    (ROOT / 'dist/menu-single-file.html').write_text(single, encoding='utf-8')
    print('wrote dist/menu-single-file.html')
