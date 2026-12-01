#!/usr/bin/env python3
"""Re-render the kiosk screen illustrations in public/assets/screens/.

The marketing site shows STATIC images of the kiosk screens (no React on the
live site). They come from tools/screens-source/liftline-screens.jsx, compiled
to screens-render.js with the building renamed to the fictional "Riverside
Court" and a neutral lead news story. Needs playwright + Pillow:

    python3 -m http.server 8793 --directory tools/screens-source &
    python3 tools/render_screens.py
"""
import asyncio, datetime, io, pathlib
from playwright.async_api import async_playwright
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parent.parent / "public/assets/screens"
COMPS = {"news": "NewsScreen", "weather": "WeatherScreen", "tube": "TubeScreen", "departures": "DeparturesScreen",
         "notice": "NoticeManager", "notice-maint": "NoticeMaintenance", "notice-safety": "NoticeSafety"}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1440})
        await pg.clock.set_fixed_time(datetime.datetime(2026, 11, 24, 8, 12))
        for k, c in COMPS.items():
            await pg.goto(f"http://127.0.0.1:8793/render.html?c={c}")
            await pg.wait_for_timeout(1500)
            png = await pg.locator("#s").screenshot()
            Image.open(io.BytesIO(png)).convert("RGB").resize((600, 800), Image.LANCZOS).save(OUT / f"screen-{k}.webp", "WEBP", quality=80)
        await b.close()

asyncio.run(main())
