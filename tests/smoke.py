"""Check the built portfolio at a project-path URL in Chromium."""
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
screenshots = Path(os.environ.get("SCREENSHOT_DIR", ROOT / "screenshots"))
screenshots.mkdir(parents=True, exist_ok=True)
handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/build/"

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    for width in (1440, 768, 390, 320):
        page = browser.new_page(viewport={"width": width, "height": 960}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda res: errors.append(res.url) if res.status >= 400 else None)
        page.goto(url)
        page.evaluate("document.fonts.ready")
        page.screenshot(path=screenshots / f"portfolio-{width}.png")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        page.get_by_role("button", name="Mesh", exact=True).click()
        page.wait_for_function("document.querySelector('.mesh').naturalWidth > 0")
        assert page.locator(".plate").get_attribute("data-view") == "mesh"
        page.get_by_role("button", name="Relief", exact=True).click()
        for name, count in (("Tools", 3), ("Product apps", 5), ("All apps", 8)):
            page.get_by_role("button", name=name, exact=True).click()
            assert page.locator(".app-index details:visible").count() == count
        page.get_by_text("Pawscribe", exact=True).click()
        assert page.get_by_role("link", name="View the public source").filter(visible=True).count() == 1
        for slug in ("realtor-nova", "wellsight"):
            page.locator(f'.project[href="{slug}.html"]').click()
            assert page.get_by_role("heading", name="An engineering choice").is_visible()
            assert page.locator("figure img").evaluate("(img) => img.complete && img.naturalWidth > 0")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, slug)
            page.get_by_role("link", name="← Selected work").click()
        assert not errors, errors
        print(f"Passed portfolio navigation and controls at {width}px")
        page.close()

    page = browser.new_page(java_script_enabled=False)
    page.goto(url)
    assert page.locator(".app-index details").count() == 8
    assert not page.locator(".filters").is_visible()
    assert not page.locator(".switcher").is_visible()
    page.get_by_text("Pawscribe", exact=True).click()
    assert page.locator(".app-index details[open]").count() == 1
    browser.close()

server.shutdown()
