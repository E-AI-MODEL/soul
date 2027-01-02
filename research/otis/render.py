import io
import json
import os
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
out = Path("proof")
out.mkdir(exist_ok=True)
stats = {}
with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path=os.getenv("CHROMIUM"), args=["--enable-unsafe-swiftshader"]
    )
    page = b.new_page(viewport={"width": 1000, "height": 915})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    url = f"http://127.0.0.1:{server.server_port}/"
    page.goto(url)
    for name in ["portrait", "light"] + (
        ["trellis"] if "--compare" in sys.argv else []
    ):
        if name == "trellis":
            page.goto(url + "?trellis")
        elif name == "light":
            page.select_option("select", name)
        canvas = page.locator(f'canvas[data-model="{name}"]')
        canvas.wait_for(timeout=15000)
        stats[name] = json.loads(canvas.get_attribute("data-stats"))
        print(name, stats[name], flush=True)
        for angle in json.loads(Path("baseline.json").read_text())["camera"]["yaw"] + [
            "face"
        ]:
            page.locator(
                "#face" if angle == "face" else f'[data-turn="{angle}"]'
            ).click()
            data = canvas.evaluate('el=>el.toDataURL().split(",")[1]')
            import base64

            im = Image.open(io.BytesIO(base64.b64decode(data)))
            assert im.getbbox() and im.size == (768, 768)
            im.save(out / f"{name}-{angle}.png")
        if name == "portrait":
            page.locator('[data-turn="180"]').click()
            page.check("#upright")
            (out / "upright-180.png").write_bytes(
                base64.b64decode(canvas.evaluate("el=>el.toDataURL().split(',')[1]"))
            )
            page.uncheck("#upright")
    assert not errors, errors
    stats["browser"] = b.version
    b.close()
server.shutdown()
(out / "browser.json").write_text(json.dumps(stats, indent=2))
