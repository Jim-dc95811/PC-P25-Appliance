#!/usr/bin/env python3
"""Render system_technical_reference.html -> PDF (house style, Chromium page.pdf).
Usage: python3 render_str.py [in.html] [out.pdf]"""
import sys, pathlib, asyncio
from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).resolve().parent
src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "system_technical_reference.html"
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "System_Technical_Reference.pdf"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.goto(src.as_uri(), wait_until="networkidle")
        await pg.pdf(path=str(out), format="Letter", print_background=True,
                     prefer_css_page_size=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await b.close()
    print("wrote", out, out.stat().st_size, "bytes")

asyncio.run(main())
