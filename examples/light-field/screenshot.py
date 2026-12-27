"""Open index.html from disk (no network), wait for the depth estimate, save screenshot.png at 1600x900.
Optional: python screenshot.py out.png "i0,j0,R,Zf,px,py" to capture another state."""
import sys, pathlib
from playwright.sync_api import sync_playwright

here = pathlib.Path(__file__).parent
out = sys.argv[1] if len(sys.argv) > 1 else str(here / "screenshot.png")
state = sys.argv[2] if len(sys.argv) > 2 else None

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    errs, bad = [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("request", lambda r: bad.append(r.url) if not r.url.startswith("file:") and not r.url.startswith("data:") else None)
    pg.goto((here / "index.html").as_uri())
    pg.wait_for_selector("body[data-ready='1']", timeout=60000)
    if state:
        i0, j0, R, Zf, px, py = [float(v) for v in state.split(",")]
        pg.evaluate("s => LFApp.setState(s)", dict(i0=i0, j0=j0, R=R, Zf=Zf, px=px, py=py))
        pg.wait_for_selector("body[data-ready='1']", timeout=60000)
    pg.wait_for_timeout(500)
    pg.screenshot(path=out)
    print("checks:", pg.inner_text("#chkTxt"))
    print("errors:", errs, "external requests:", bad)
    b.close()
