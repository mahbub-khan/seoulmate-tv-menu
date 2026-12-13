#!/usr/bin/env python3
"""
Renders the menu to a seamless looping MP4 (1920x1080, 30 fps).

  python scripts/render_video.py                 -> dist/menu-loop.mp4
  python scripts/render_video.py my-name.mp4     -> dist/my-name.mp4

Needs: pip install playwright  &&  python -m playwright install chromium
       ffmpeg on your PATH
It pauses every CSS animation and steps it frame by frame, so the video is exact and loops without a jump.
"""
import asyncio, json, subprocess, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
LOOP = float(json.loads((ROOT / 'data/menu.json').read_text(encoding='utf-8')).get('loop_seconds', 24))
name = sys.argv[1] if len(sys.argv) > 1 else 'menu-loop.mp4'
(ROOT / 'dist').mkdir(exist_ok=True)
out = ROOT / 'dist' / name


async def main():
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS),
                           '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1920, 'height': 1080})
        await page.goto((ROOT / 'index.html').as_uri() + '?video')
        await page.wait_for_timeout(800)
        frames = int(FPS * LOOP)
        for i in range(frames):
            await page.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={i * 1000 / FPS}}})")
            ff.stdin.write(await page.screenshot(type='jpeg', quality=95))
            if i % FPS == 0:
                print(f'\r{i // FPS}/{int(LOOP)} s', end='', flush=True)
        await browser.close()
    ff.stdin.close(); ff.wait()
    print(f'\nwrote {out}')

asyncio.run(main())
