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
        page = browser.new_page(viewport={"width": width, "height": 960}, reduced_motion="reduce", has_touch=width <= 390)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda res: errors.append(res.url) if res.status >= 400 else None)
        page.goto(url)
        page.evaluate("document.fonts.ready")
        page.screenshot(path=screenshots / f"portfolio-{width}.png")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        assert page.locator(".portrait-stage").is_visible()
        assert page.locator(".direction-ne").count() > 0
        assert "↗" not in page.locator("body").inner_text()
        logos = page.locator("#companies img")
        assert logos.count() == 6
        for logo in logos.all():
            logo.scroll_into_view_if_needed()
            logo.evaluate("(image) => image.decode()")
        slider = page.get_by_role("slider", name="Reveal hacker illustration")
        for portrait in page.locator(".portrait-stage img").all():
            portrait.evaluate("(image) => image.decode()")
        assert slider.input_value() == "100"
        for side, title in (("Coder", "The coder in me"), ("Hacker", "The hacker in me")):
            button = page.get_by_role("button", name=side, exact=True)
            if width <= 390:
                button.tap()
            else:
                button.focus()
                button.press("Enter")
            assert button.get_attribute("aria-pressed") == "true"
            assert page.get_by_text(title, exact=True).is_visible()
        slider.focus()
        slider.press("Home")
        assert slider.input_value() == "0"
        slider.press("ArrowRight")
        assert slider.input_value() == "1"
        slider.press("End")
        assert slider.input_value() == "100"
        slider.scroll_into_view_if_needed()
        frame = slider.bounding_box()
        center_y = frame["y"] + frame["height"] / 2
        page.mouse.move(frame["x"] + frame["width"] - 9, center_y)
        page.mouse.down()
        page.mouse.move(frame["x"] + frame["width"] * .4, center_y, steps=6)
        page.mouse.up()
        assert 30 <= int(slider.input_value()) <= 50
        assert page.locator(".persona-controls [aria-pressed=true]").count() == 0
        assert page.locator(".portrait-hacker").evaluate("(image) => getComputedStyle(image).clipPath !== 'none'")
        if width in (390, 1440):
            page.locator(".identity-card").screenshot(path=screenshots / f"portrait-compare-{width}.png")
        page.get_by_role("link", name="Inside my security lab").click()
        reply = page.locator(".trace details").nth(1)
        reply.locator("summary").click()
        assert reply.get_by_text("192.0.2.24").is_visible()
        for company in ("Codementor", "Periscope Engineering", "K & P Engineering", "Feshcom Tech"):
            assert page.get_by_role("heading", name=company, exact=True).is_visible()
        assert page.get_by_text("C, C++, Rust and Go (Golang)", exact=True).is_visible()
        assert page.locator("#terrain .plate").is_visible()
        assert page.locator("#terrain").get_by_role("heading", name="Terrain study.").is_visible()
        page.get_by_role("button", name="Mesh", exact=True).click()
        page.wait_for_function("document.querySelector('.mesh').naturalWidth > 0")
        assert page.locator(".plate").get_attribute("data-view") == "mesh"
        assert page.locator(".plate-foot .figlabel").inner_text() == "Wire mesh"
        if width in (390, 1440):
            page.locator("#terrain").screenshot(path=screenshots / f"terrain-mesh-{width}.png")
        page.get_by_role("button", name="Relief", exact=True).click()
        assert page.locator(".plate").get_attribute("data-view") == "relief"
        if width == 1440:
            scene = page.locator(".scene")
            page.emulate_media(reduced_motion="no-preference")
            scene.hover(position={"x": 15, "y": 18})
            assert scene.evaluate("(node) => node.style.getPropertyValue('--dx') !== ''")
            page.mouse.move(0, 0)
            assert scene.evaluate("(node) => node.style.getPropertyValue('--dx') === ''")
            page.emulate_media(reduced_motion="reduce")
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
            page.get_by_role("link", name="Selected work", exact=True).click()
        assert not errors, errors
        print(f"Passed portfolio navigation and controls at {width}px")
        page.close()

    page = browser.new_page(java_script_enabled=False)
    page.goto(url)
    assert page.locator(".app-index details").count() == 8
    assert not page.locator(".persona-controls").is_visible()
    assert page.get_by_text("The hacker in me", exact=True).is_visible()
    assert page.get_by_text("The coder in me", exact=True).is_visible()
    assert not page.locator(".reveal-input").is_visible()
    assert page.get_by_role("link", name="View the mesh image").is_visible()
    assert not page.locator(".filters").is_visible()
    assert not page.locator(".switcher").is_visible()
    page.get_by_text("Pawscribe", exact=True).click()
    assert page.locator(".app-index details[open]").count() == 1
    browser.close()

server.shutdown()
