# Seoulmate TV Menu

Animated 1920×1080 menu board for the TV screen at **Seoulmate** (Korean restaurant, Frankfurt).
Built with plain HTML, CSS and a little JavaScript; a small Python script generates the page from one data file.

The repo has two versions:

| Folder | What it is |
|---|---|
| [`Regular/`](Regular/) | Year-round menu |
| [`Christmas/`](Christmas/) | Christmas edition: Santa hats on the logo and the "?", falling snow, swinging baubles, a waving Santa in the info bar and a Santa who peeks up in the bottom-right corner |

`index.html` in the root is a start page with a live preview of both versions.

## View it

- **Online (GitHub Pages):** Settings → Pages → *Deploy from a branch* → `main` / `/ (root)`.
  The site is then at `https://<username>.github.io/<repo-name>/`.
- **Locally:** open `index.html` (or `Regular/index.html`, `Christmas/index.html`) in a browser. Keep the folders next to it.
- **On the TV:** open a version and press **F11** for full screen, or use the single-file HTML / video (see below).

## Folder structure (same in `Regular/` and `Christmas/`)

```
index.html                    generated page – don't edit by hand
data/menu.json                dishes, prices, descriptions, sauces, fillings   ← edit this
templates/index.template.html page skeleton with {{placeholders}}
css/style.css                 layout, colours, fonts and all looping animations
css/timings.css               generated sauce-animation timings
js/main.js                    screen scaling + entrance animation
assets/images/                bowls, logo, icons, favicon (Christmas: also Santa, hat, baubles)
assets/fonts/                 Montserrat + Anton (SIL Open Font License)
scripts/build.py              builds index.html + css/timings.css from menu.json
scripts/render_video.py       renders the looping MP4
```

## Change the menu

1. Edit `data/menu.json` in the version you want to change, e.g. `"price": "12,90"` or `"name": "FRIED SHRIMP"`.
2. Run the build from inside that folder:
   ```
   cd Regular
   python scripts/build.py
   ```
3. Refresh the browser.

New bowl images go in `assets/images/` and are referenced by file name in `menu.json`.
Whether the Christmas layer is added is controlled by `"theme": "christmas"` in `menu.json`.

> Both folders have their own `menu.json` – if a price changes, update it in both.

## Files for the TV

Run these inside `Regular/` or `Christmas/`:

| Command | Output |
|---|---|
| `python scripts/build.py --single` | `dist/menu-single-file.html` – one HTML file with everything embedded (works offline, e.g. from a USB stick) |
| `python scripts/render_video.py` | `dist/menu-loop.mp4` – 24-second seamless video loop, 1920×1080, 30 fps |

The video script needs:
```
pip install playwright
python -m playwright install chromium
```
and [ffmpeg](https://ffmpeg.org/) on your PATH.

`dist/` is ignored by git, because these files are large and can always be regenerated.

## Animation timing

- The whole board loops every **24 seconds**; every animation repeats a whole number of times in that span, so the loop has no visible jump.
- The sauce animation runs on **K2, K4, K5 and K7** in turn, starting at 0 s, 6 s, 12 s and 18 s. Each card's "HOMEMADE SAUCES" label slides away and Yangnyeom → Soy Garlic → Cream Onion come up one by one.
- Christmas: the peeking Santa appears at about 19.5 s and is gone by 23 s.

## Credits

- Logo and food photos: [Seoulmate](https://maps.app.goo.gl/htHVdUZz5g2RkU9i6).
- Fonts: [Montserrat](https://fonts.google.com/specimen/Montserrat) and [Anton](https://fonts.google.com/specimen/Anton), SIL Open Font License (licence files in `assets/fonts/`).
- 🔥 and 🌶️ icons rendered from [Noto Color Emoji](https://github.com/googlefonts/noto-emoji) (SIL Open Font License).
