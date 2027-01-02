"""Check the real local review entry point, both detail links and orbit."""

import json, threading, os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
from io import BytesIO


def check(engine, executable=None):
    options = (
        dict(
            executable_path=executable,
            args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
        )
        if executable
        else {}
    )
    browser = engine.launch(**options)
    report = {"version": browser.version}
    errors = []
    for lod, size in [("small", (390, 844)), ("near", (1080, 900))]:
        page = browser.new_page(viewport=dict(zip(("width", "height"), size)))
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda e: print(e.text) if e.type == "error" else None)
        page.goto(url)
        if lod == "near":
            page.get_by_text("Detail", exact=True).click()
        page.wait_for_function("window.proof !== undefined", timeout=20000)
        res = page.evaluate("window.proof")
        print(res)
        assert (
            not errors
            and res["lod"] == lod
            and res["triangles"] == metrics[lod]["triangles"]
        )
        assert res["textures"] == 3 and res["error"] == 0 and res["calls"] == 2
        canvas = page.locator("canvas")

        def frame(name):
            shot = canvas.screenshot(path=f"work/{engine.name}-{lod}-{name}.png")
            return Image.open(BytesIO(shot)).convert("RGB")

        canvas.focus()
        a = frame("start")
        assert min(a.convert("L").getextrema()) < 70
        b = canvas.bounding_box()
        x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x - b["width"] / 8, y, steps=6)
        page.mouse.up()
        assert ImageChops.difference(a, frame("orbit")).getbbox()
        canvas.press("Home")
        assert not ImageChops.difference(a, frame("return")).getbbox()
        report[lod] = res
        page.close()
    browser.close()
    return report


Path("work").mkdir(exist_ok=True)
metrics = json.loads(Path("geometry.json").read_text())
server = ThreadingHTTPServer(("127.0.0.1", 0), SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"
with sync_playwright() as pw:
    report = {
        "chromium": check(pw.chromium, os.environ.get("CHROMIUM", "/usr/bin/chromium"))
    }
    if os.environ.get("WEBKIT"):
        report["webkit"] = check(pw.webkit)
    Path("browser.json").write_text(json.dumps(report, indent=2) + "\n")
server.shutdown()
