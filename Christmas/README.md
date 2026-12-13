# Seoulmate TV Menu – Christmas

Animated 1920×1080 menu board for the TV at Seoulmate (Frankfurt). Christmas edition: Santa hats on the logo and the "?", falling snow, swinging baubles, a waving Santa in the info bar and a Santa who peeks up in the bottom-right corner.

## Open it
Open `index.html` in a browser (keep the folders next to it). Press F11 for full screen.
On GitHub Pages it works as is – the page is `index.html`.

## Folder structure
```
index.html              generated page (do not edit by hand – edit the template/data and rebuild)
css/style.css           layout, colours, fonts and all looping animations
css/timings.css         generated sauce-animation timings
js/main.js              screen scaling + entrance animation
data/menu.json          dishes, prices, descriptions, sauces, fillings  <- edit this
templates/index.template.html   page skeleton with {{placeholders}}
assets/images/          bowls, logo, icons, Santa, hat, baubles
assets/fonts/           Montserrat + Anton (SIL Open Font License)
scripts/build.py        builds index.html + css/timings.css from menu.json
scripts/render_video.py renders the looping MP4
```

## Change a price, name or description
1. Edit `data/menu.json` (e.g. `"price": "12,90"`).
2. Run `python scripts/build.py`
3. Refresh the browser.

Bowl images go in `assets/images/` and are referenced by file name in `menu.json`.

## Make the TV files
- Single HTML with everything embedded: `python scripts/build.py --single` → `dist/menu-single-file.html`
- Video loop (24 s, seamless): `python scripts/render_video.py` → `dist/menu-loop.mp4`
  Needs `pip install playwright`, `python -m playwright install chromium` and ffmpeg.

`dist/` is ignored by git (large generated files).

## Timing
The whole board loops every 24 s. The sauce animation runs on K2, K4, K5 and K7 in turn,
starting at 0 s, 6 s, 12 s and 18 s; each shows Yangnyeom → Soy Garlic → Cream Onion.
Every other animation repeats a whole number of times in 24 s, so the loop has no jump.
The peeking Santa appears at about 19.5 s and is gone by 23 s. The Christmas layer (snow, hats, baubles, Santas) is added by `build.py` when `"theme": "christmas"` in `menu.json`.
