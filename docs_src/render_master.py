from playwright.sync_api import sync_playwright
import pathlib
src = pathlib.Path("/home/claude/pc-p25-appliance/docs_src/master_system_diagram.html").resolve()
out = "/home/claude/pc-p25-appliance/docs/images/master_system_diagram.png"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":2400,"height":1780}, device_scale_factor=2)
    pg.goto(src.as_uri())
    pg.locator("#card").screenshot(path=out)
    b.close()
print("wrote", out)
