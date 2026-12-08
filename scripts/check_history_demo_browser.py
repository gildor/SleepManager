"""Exercise the offline demo with Playwright in an isolated Chromium context."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    errors = []
    requests = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 393, "height": 720}, device_scale_factor=1)
        context.route("**/*", lambda route: route.abort())
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: requests.append(request.url))
        page.set_content(args.html.read_text(encoding="utf-8"), wait_until="load")
        assert page.locator("#duration").inner_text() == "40 min"
        assert page.locator("#loss").inner_text() == "6 pp"
        assert page.locator("#battery-range").inner_text() == "89.8% → 83.8%"
        assert page.locator("#chart").evaluate("e => e.viewBox.baseVal.width") < 400
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=str(args.output / "phone-full.png"), full_page=True)
        page.locator("#chart").scroll_into_view_if_needed()
        page.screenshot(path=str(args.output / "phone-chart.png"))

        page.locator('[data-session="0"]').click()
        assert page.locator("#duration").inner_text() == "2 min"
        assert page.locator("#loss").inner_text() == "0.1 pp"
        page.locator("#statistics summary").click()
        assert "Too brief" in page.locator("#rate").inner_text()
        page.locator('[data-session="4"]').click()
        assert page.locator("#duration").inner_text() == "6 h 58 min"
        assert "2 protected wakes" in page.locator("#selection-context").inner_text()

        page.locator('[data-session="2"]').click()
        page.locator('[data-layer="dock"]').click()
        page.locator('[data-layer="lid"]').click()
        assert page.locator("#loss").inner_text() == "+13 pp"
        assert "18:05" in page.locator("#selection-context").inner_text()
        assert "Lid" in page.locator("#chart").text_content()
        page.locator("#zoom").click()
        assert page.evaluate("windowEnd - windowStart") == 180
        page.locator("#chart").scroll_into_view_if_needed()
        page.screenshot(path=str(args.output / "phone-docked.png"))

        page.locator('[data-range="week"]').click()
        assert page.locator("#awake-total").inner_text() == "22h 24m"
        page.locator('[data-day="2"]').click()
        page.locator('[data-session="3"]').click()
        assert page.locator("#duration").inner_text() == "4 h 45 min"
        assert "Partial coverage" in page.locator("#selection-note").inner_text()
        assert "Unavailable" in page.locator("#rate").inner_text()
        page.locator("#zoom").click()
        gap = page.locator("#chart [data-gap]").evaluate("e => [e.x.baseVal.value, e.width.baseVal.value]")
        lines = page.locator('#chart > path[stroke="#dce7ff"]').evaluate_all("es => es.map(e => e.getAttribute('d'))")
        import re
        for line in lines:
            coordinates = [float(value) for value in re.findall(r"-?[0-9.]+", line)]
            assert not (coordinates[0] < gap[0] and coordinates[2] > sum(gap))

        page.locator("#reset").click()
        assert page.locator('[data-range="day"]').get_attribute("aria-pressed") == "true"
        assert page.locator('[data-layer="dock"]').get_attribute("aria-pressed") == "false"
        assert page.locator("#duration").inner_text() == "40 min"
        assert not page.locator("#statistics").evaluate("e => e.open")
        page.locator("#chart").scroll_into_view_if_needed()
        point = page.locator("#chart").evaluate("""e => {
            const r=e.getBoundingClientRect(), v=e.viewBox.baseVal;
            const x=40+(8640+1110-windowStart)/(windowEnd-windowStart)*(v.width-48);
            return {x:r.left+x/v.width*r.width, y:r.top+100/v.height*r.height};
        }""")
        page.mouse.click(point["x"], point["y"])
        assert "18:00–20:00" in page.locator("#selection-title").inner_text()
        assert page.locator("#loss").inner_text() == "+13 pp"
        page.locator("#reset").click()
        page.locator("#chart").focus()
        page.keyboard.press("ArrowRight")
        assert "12:55–18:00" in page.locator("#selection-title").inner_text()
        page.keyboard.press("Enter")
        assert page.locator("#zoom").inner_text() == "Reset zoom"

        for width, height in [(320, 640), (720, 420), (1080, 720)]:
            page.set_viewport_size({"width": width, "height": height})
            page.wait_for_timeout(100)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.screenshot(path=str(args.output / f"viewport-{width}.png"), full_page=True)
        assert not errors, errors
        assert not requests, requests
        browser.close()
    (args.output / "results.json").write_text(json.dumps({"passed": True, "page_errors": errors, "network_requests": requests}, indent=2))
    print("PASS: session selection, charging/dock/lid, week/gap, zoom, reset, keyboard and responsive offline demo")


if __name__ == "__main__":
    main()
