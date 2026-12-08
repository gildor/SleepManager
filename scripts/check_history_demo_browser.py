"""Exercise the offline demo and compact landscape layout in isolated Chromium."""

import argparse
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    errors, requests = [], []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 760, "height": 400}, device_scale_factor=1)
        context.route("**/*", lambda route: route.abort())
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: requests.append(request.url))
        page.set_content(args.html.read_text(encoding="utf-8"), wait_until="load")

        def choose_range(value):
            page.locator("#range-picker").click()
            page.locator("#range-preset").select_option(value)
            page.get_by_role("button", name="Apply range", exact=True).click()

        def chart_tap(time):
            point = page.locator("#chart").evaluate("""(e,t) => {
                const r=e.getBoundingClientRect(),v=e.viewBox.baseVal;
                const x=69+(t-windowStart)/(windowEnd-windowStart)*(v.width-75);
                return {x:r.left+x/v.width*r.width,y:r.top+40};
            }""", time)
            page.mouse.click(point["x"], point["y"])

        assert page.locator("#duration").inner_text() == "40m"
        assert page.locator("#awake-total").inner_text() == "4h 12m"
        assert page.locator("#chart").bounding_box()["height"] <= 205
        assert page.locator("#chart").bounding_box()["y"] + page.locator("#chart").bounding_box()["height"] < 320
        assert page.locator("#chart circle, #chart [stroke-dasharray]").count() == 0
        assert all(label in page.locator("#chart").text_content() for label in ["Power", "Dock", "Lid open"])
        assert "Green = awake" in page.locator(".legend").inner_text()
        assert "Blue = standby" in page.locator(".legend").inner_text()
        page.screenshot(path=str(args.output / "thor-landscape.png"), full_page=True)
        chart_tap(6 * 1440 + 419)
        assert page.locator("#duration").inner_text() == "2m"
        page.locator("#statistics summary").click()
        assert "Too brief" in page.locator("#rate").inner_text()
        chart_tap(6 * 1440 + 1110)
        assert "18:00–20:00" in page.locator("#selection-title").inner_text()
        assert page.locator("#loss").inner_text().startswith("+")
        assert "Docked" in page.locator("#selection-context").inner_text()
        page.locator("#zoom").click()
        assert page.evaluate("windowEnd - windowStart") == 180
        page.locator("#zoom").click()
        choose_range("week")
        assert page.locator("#range-picker").inner_text() == "Last 7 days ▾"
        assert page.locator("#awake-total").inner_text() != "4h 12m"
        # Every day must have a different usage schedule, rather than a repeated template.
        schedules = page.evaluate("configs.map(c=>JSON.stringify(c.awake))")
        assert len(set(schedules)) == 7
        chart_tap(2 * 1440 + 650)
        assert page.locator("#selection-title").inner_text().startswith("Unknown")
        assert "not assigned" in page.locator("#selection-context").inner_text()
        page.locator("#zoom").click()
        gap = page.locator("#chart [data-gap]").evaluate("e => [e.x.baseVal.value, e.width.baseVal.value]")
        for line in page.locator("#chart [data-battery-segment]").evaluate_all("es => es.map(e => e.getAttribute('d'))"):
            coords = [float(v) for v in re.findall(r"-?[0-9.]+", line)]
            assert not (coords[0] < sum(gap) and coords[2] > gap[0])
        page.locator("#range-picker").click()
        page.locator("#range-preset").select_option("custom")
        dates = page.evaluate("dates.map(dateInput)")
        page.locator("#range-from").fill(dates[4])
        page.locator("#range-to").fill(dates[2])
        page.get_by_role("button", name="Apply range", exact=True).click()
        assert "on or after" in page.locator("#range-error").inner_text()
        page.locator("#range-to").fill(dates[5])
        page.get_by_role("button", name="Apply range", exact=True).click()
        assert page.evaluate("windowEnd-windowStart") == 2880
        assert not page.locator("#range-dialog").is_visible()
        page.locator("#reset").click()
        assert page.locator("#duration").inner_text() == "40m"
        assert not page.locator("#statistics").evaluate("e => e.open")
        page.locator("#chart").focus()
        page.keyboard.press("ArrowRight")
        assert page.locator("#selection-title").inner_text().startswith("Standby")
        page.keyboard.press("Enter")
        assert page.locator("#zoom").inner_text() == "Reset zoom"
        page.locator("#reset").click()
        choose_range("week")
        page.screenshot(path=str(args.output / "thor-week.png"), full_page=True)
        for width, height in [(320, 640), (393, 720), (720, 360), (960, 480), (1080, 540)]:
            page.set_viewport_size({"width": width, "height": height})
            page.wait_for_timeout(100)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if width > height:
                assert page.locator("#chart").bounding_box()["height"] <= 205
            page.screenshot(path=str(args.output / f"viewport-{width}.png"), full_page=True)
        assert not errors, errors
        assert not requests, requests
        browser.close()
    (args.output / "results.json").write_text(json.dumps({"passed": True, "page_errors": errors, "network_requests": requests}, indent=2))
    print("PASS: compact landscape, solid trend, always-visible context, varied week, range picker, gap, selection, keyboard and offline responsiveness")


if __name__ == "__main__":
    main()
