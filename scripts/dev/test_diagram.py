#!/usr/bin/env python3
"""Test the diagram viewer (docs/javascripts/diagram-viewer.js) in real browsers.

Usage: python scripts/dev/test_diagram.py [--site site] [--browser chromium] [--browser webkit]

Preparation: pip install -r requirements-test.txt && playwright install --with-deps chromium firefox webkit
Chromium creates real touch gestures. The other browsers test mouse, keyboard and the large view.
"""

import argparse
import functools
import http.server
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import Browser, Page, sync_playwright

# Part of the page that tells where the diagram is. The drawing itself is in a closed shadow root.
STATE = """() => {
  const stage = document.querySelector('.diagram-stage'), el = stage.firstElementChild;
  const s = stage.getBoundingClientRect(), r = el.getBoundingClientRect();
  return {left: r.left, top: r.top, width: r.width, height: r.height, scale: r.width / el.offsetWidth,
          stage: {left: s.left, top: s.top, width: s.width, height: s.height}, scroll: scrollY,
          open: !!document.querySelector('dialog[open]'), page: visualViewport.scale,
          fullscreen: !!(document.fullscreenElement || document.webkitFullscreenElement)};
}"""
NO_FULLSCREEN = "delete Element.prototype.requestFullscreen; delete Element.prototype.webkitRequestFullscreen;"
failures = 0


def check(name: str, passed: bool, detail: object = "") -> None:
    global failures
    failures += not passed
    print(f"{'ok  ' if passed else 'FAIL'} {name}{f': {detail}' if detail != '' else ''}")


def slip(before: dict, after: dict, start: tuple[float, float], end: tuple[float, float]) -> float:
    """How many pixels the point of the diagram under the fingers moved away from them."""
    x = after["left"] + (start[0] - before["left"]) / before["width"] * after["width"]
    y = after["top"] + (start[1] - before["top"]) / before["height"] * after["height"]
    return round(max(abs(x - end[0]), abs(y - end[1])), 2)


class Tester:
    def __init__(self, browser: Browser, url: str, touch: bool, script: str = "") -> None:
        name = browser.browser_type.name
        options: dict = {"viewport": {"width": 390, "height": 844}, "has_touch": True, "device_scale_factor": 3}
        if name != "firefox":
            options["is_mobile"] = True
        self.context = browser.new_context(**(options if touch else {"viewport": {"width": 1280, "height": 800}}))
        self.page: Page = self.context.new_page()
        self.errors: list[str] = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        if script:
            self.page.add_init_script(script)
        self.page.goto(url)
        self.page.wait_for_function("() => document.querySelector('.diagram-stage > div.mermaid')?.offsetHeight > 50")
        self.page.evaluate("document.querySelector('.diagram').scrollIntoView({block: 'center'})")
        self.settle()
        self.cdp = self.context.new_cdp_session(self.page) if name == "chromium" else None

    def settle(self) -> None:
        self.page.wait_for_timeout(300)

    def state(self) -> dict:
        return self.page.evaluate(STATE)

    def at(self, right: float, down: float) -> tuple[float, float]:
        """A point of the stage, as a share of its width and height."""
        box = self.state()["stage"]
        return box["left"] + box["width"] * right, box["top"] + box["height"] * down

    def touch(self, kind: str, points: list[tuple[float, float]]) -> None:
        self.cdp.send("Input.dispatchTouchEvent", {
            "type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in enumerate(points)]})

    def fingers(self, start: list[tuple[float, float]], end: list[tuple[float, float]], steps: int = 12) -> dict:
        """Move fingers from start to end, and return the state before they are lifted."""
        self.touch("touchStart", start)
        for step in range(1, steps + 1):
            self.touch("touchMove", [(a[0] + (b[0] - a[0]) * step / steps, a[1] + (b[1] - a[1]) * step / steps)
                                     for a, b in zip(start, end)])
        self.page.wait_for_timeout(50)
        state = self.state()
        self.touch("touchEnd", [])
        self.settle()
        return state

    def pinch(self, center: tuple[float, float], start: float, end: float, move: tuple[float, float] = (0, 0)) -> dict:
        (x, y), (dx, dy) = center, move
        return self.fingers([(x - start, y), (x + start, y)], [(x + dx - end, y + dy), (x + dx + end, y + dy)])

    def click(self, name: str) -> None:
        self.page.locator(f".diagram-{name}").click()
        self.settle()

    def finish(self, name: str) -> None:
        check(f"{name}: no script error", not self.errors, "; ".join(self.errors))
        self.context.close()


def test_touch(browser: Browser, url: str) -> None:
    name = f"{browser.browser_type.name} touch"
    t = Tester(browser, url, touch=True)
    x, y = t.at(0.5, 0.5)

    before = t.state()
    after = t.fingers([(x, y)], [(x, y - 120)])
    check(f"{name}: one finger scrolls the page", after["scroll"] - before["scroll"] > 60, after["scroll"] - before["scroll"])

    t.page.evaluate("document.querySelector('.diagram').scrollIntoView({block: 'center'})")
    t.settle()
    before, center = t.state(), t.at(0.3, 0.6)
    after = t.pinch(center, 30, 90)
    check(f"{name}: two fingers zoom", 2.8 < after["scale"] < 3.2, round(after["scale"], 2))
    check(f"{name}: the point under the fingers stays", slip(before, after, center, center) <= 1, slip(before, after, center, center))
    check(f"{name}: the page itself does not zoom or scroll", after["page"] == 1 and after["scroll"] == before["scroll"])

    before = t.state()
    after = t.fingers([(x, y)], [(x + 40, y)])
    check(f"{name}: one finger moves the zoomed diagram", abs(after["left"] - before["left"] - 40) <= 6, round(after["left"] - before["left"], 1))
    t.fingers([(x, y)], [(x, y + 300)])
    before = t.state()
    after = t.fingers([(x, y)], [(x, y + 100)])
    check(f"{name}: at the border, one finger scrolls the page", before["scroll"] - after["scroll"] > 50, before["scroll"] - after["scroll"])

    t.pinch(t.at(0.5, 0.5), 90, 10)
    check(f"{name}: two fingers zoom out to the whole diagram", abs(t.state()["scale"] - 1) < 0.01, t.state()["scale"])

    before, point = t.state(), t.at(0.7, 0.4)
    for _ in range(2):
        t.touch("touchStart", [point])
        t.touch("touchEnd", [])
    t.settle()
    after = t.state()
    check(f"{name}: a double tap zooms", 2.9 < after["scale"] < 3.1 and slip(before, after, point, point) <= 1, round(after["scale"], 2))
    t.click("reset")
    check(f"{name}: Reset shows the whole diagram", abs(t.state()["scale"] - 1) < 0.01)
    t.fingers([t.at(0.2, 0.5), t.at(0.5, 0.5), t.at(0.8, 0.5)], [t.at(0.1, 0.5), t.at(0.5, 0.2), t.at(0.9, 0.5)])
    t.finish(name)


def test_touch_large(browser: Browser, url: str) -> None:
    # iPhones have no fullscreen mode for a part of the page
    for name, script in (("with fullscreen mode", ""), ("like an iPhone", NO_FULLSCREEN)):
        name = f"{browser.browser_type.name} large view {name}"
        t = Tester(browser, url, touch=True, script=script)
        scroll = t.state()["scroll"]
        t.page.locator(".diagram-open").tap()
        t.settle()
        state = t.state()
        check(f"{name}: opens", state["open"] and state["fullscreen"] == (not script), state["fullscreen"])
        check(f"{name}: covers the window", state["stage"]["width"] == 390 and state["stage"]["height"] > 700, state["stage"])
        inside = state["width"] <= 391 and state["left"] >= -1 and state["top"] >= 0
        check(f"{name}: shows the whole diagram", inside, round(state["width"]))
        center = t.at(0.4, 0.5)
        after = t.pinch(center, 30, 120, (40, -80))
        moved = (center[0] + 40, center[1] - 80)
        check(f"{name}: two fingers zoom and move", slip(state, after, center, moved) <= 1, slip(state, after, center, moved))
        before = t.state()
        after = t.fingers([center], [(center[0] - 60, center[1] + 50)])
        gone = (after["left"] - before["left"], after["top"] - before["top"])
        check(f"{name}: one finger moves", abs(gone[0] + 60) <= 6 and abs(gone[1] - 50) <= 6, gone)
        t.page.locator(".diagram-close").tap()
        t.settle()
        state = t.state()
        check(f"{name}: closes", not state["open"] and not state["fullscreen"] and abs(state["scale"] - 1) < 0.01)
        check(f"{name}: the page is where it was", abs(state["scroll"] - scroll) <= 1, state["scroll"] - scroll)
        t.finish(name)


def test_desktop(browser: Browser, url: str) -> None:
    name = f"{browser.browser_type.name} desktop"
    t = Tester(browser, url, touch=False)
    mouse, keyboard, start = t.page.mouse, t.page.keyboard, t.state()
    point = t.at(0.3, 0.6)
    mouse.move(*point)
    mouse.wheel(0, 100)
    t.settle()
    state = t.state()
    check(f"{name}: the wheel scrolls the page", state["scroll"] - start["scroll"] > 50 and abs(state["scale"] - 1) < 0.01)
    t.page.evaluate("document.querySelector('.diagram').scrollIntoView({block: 'center'})")
    t.settle()
    before, point = t.state(), tuple(map(round, t.at(0.3, 0.6)))
    mouse.move(*point)
    keyboard.down("Control")
    for _ in range(5):
        mouse.wheel(0, -100)
    t.settle()
    keyboard.up("Control")
    after = t.state()
    check(f"{name}: Ctrl + wheel zooms", 3 < after["scale"] < 4, round(after["scale"], 2))
    check(f"{name}: the point under the mouse stays", slip(before, after, point, point) <= 1, slip(before, after, point, point))

    mouse.down()
    mouse.move(point[0] + 50, point[1] + 30, steps=5)
    moved = t.state()
    mouse.up()
    gone = (round(moved["left"] - after["left"], 1), round(moved["top"] - after["top"], 1))
    check(f"{name}: dragging moves the diagram", gone == (50, 30), gone)
    mouse.move(point[0], point[1], steps=2)
    check(f"{name}: it stops after the button is released", t.state()["left"] == moved["left"])

    t.click("reset")
    t.click("in")
    check(f"{name}: button + zooms in", abs(t.state()["scale"] - 1.5) < 0.01, t.state()["scale"])
    t.click("out")
    check(f"{name}: button - zooms out", abs(t.state()["scale"] - 1) < 0.01, t.state()["scale"])

    t.page.locator(".diagram-stage").focus()
    keyboard.press("+")
    keyboard.press("+")
    t.settle()
    before = t.state()
    keyboard.press("ArrowRight")
    t.settle()
    after = t.state()
    check(f"{name}: keys zoom and move", abs(after["scale"] - 2.25) < 0.01 and round(after["left"] - before["left"]) == -60, after["scale"])
    keyboard.press("0")
    t.settle()
    check(f"{name}: key 0 resets", abs(t.state()["scale"] - 1) < 0.01)

    scroll = t.state()["scroll"]
    t.click("open")
    state = t.state()
    check(f"{name}: the large view shows the whole diagram, larger", state["open"] and 1.2 < state["scale"] and state["height"] <= state["stage"]["height"] + 1, round(state["scale"], 2))
    point = t.at(0.5, 0.5)
    mouse.move(*point)
    mouse.dblclick(*point)
    t.settle()
    before = t.state()
    check(f"{name}: a double click zooms", 2.9 < before["scale"] / state["scale"] < 3.1, round(before["scale"] / state["scale"], 2))
    mouse.wheel(0, 100)
    t.settle()
    after = t.state()
    check(f"{name}: in the large view, the wheel moves the diagram", 40 < before["top"] - after["top"] < 200, round(before["top"] - after["top"]))
    keyboard.press("Escape")
    t.settle()
    if t.state()["open"]:  # a real browser leaves the fullscreen mode by itself, a test browser does not always
        t.page.evaluate("document.fullscreenElement && document.exitFullscreen()")
        t.settle()
    state = t.state()
    check(f"{name}: Esc closes the large view", not state["open"] and not state["fullscreen"] and abs(state["scroll"] - scroll) <= 1)
    check(f"{name}: the focus is back", t.page.evaluate("document.activeElement.classList.contains('diagram-open')"))
    t.finish(name)


def test_limits(browser: Browser, url: str) -> None:
    """Cases that a review found: each one once trapped the reader or lost the place."""
    name = f"{browser.browser_type.name} limits"
    if browser.browser_type.name == "chromium":
        t = Tester(browser, url, touch=True, script=NO_FULLSCREEN)
        t.cdp.send("Emulation.setPageScaleFactor", {"pageScaleFactor": 2.5})
        t.settle()
        t.pinch((200, 300), 90, 40)
        check(f"{name}: the page can be zoomed out over the diagram", t.state()["page"] < 2 and abs(t.state()["scale"] - 1) < 0.01, round(t.state()["page"], 2))
        t.cdp.send("Emulation.setPageScaleFactor", {"pageScaleFactor": 2.5})
        t.page.evaluate("document.querySelector('.diagram-open').click()")
        t.settle()
        for _ in range(3):
            t.pinch((200, 300), 120, 20)
        check(f"{name}: the page can be zoomed out in the large view", t.state()["page"] < 1.05, round(t.state()["page"], 2))
        t.page.evaluate("document.querySelector('.diagram-close').click()")
        t.settle()

        t.page.locator(".diagram-open").tap()
        t.settle()
        scroll = t.state()["scroll"]
        bar = t.page.locator(".diagram-hint").bounding_box()
        t.fingers([(195, bar["y"] + 5)], [(195, bar["y"] - 300)])
        check(f"{name}: a finger on the buttons does not scroll the page behind", t.state()["scroll"] == scroll, t.state()["scroll"] - scroll)

        # The browser cannot be told to lift one of two fingers, so send these events to the page itself
        x, y = t.at(0.5, 0.5)
        send = """([kind, points, changed]) => { const stage = document.querySelector('.diagram-stage');
          const all = list => list.map(([id, x, y]) => new Touch({identifier: id, target: stage, clientX: x, clientY: y}));
          stage.dispatchEvent(new TouchEvent(kind, {touches: all(points), changedTouches: all(changed), bubbles: true, cancelable: true})); }"""
        left, right = [0, x - 40, y], [1, x + 40, y]
        t.page.evaluate(send, ["touchstart", [left, right], [left, right]])
        left, right = [0, x - 100, y], [1, x + 100, y]
        t.page.evaluate(send, ["touchmove", [left, right], [left, right]])
        before = t.state()
        t.page.evaluate(send, ["touchend", [right], [left]])
        right = [1, x + 130, y + 20]
        t.page.evaluate(send, ["touchmove", [right], [right]])
        after = t.state()
        t.page.evaluate(send, ["touchend", [], [right]])
        gone = (round(after["left"] - before["left"]), round(after["top"] - before["top"]))
        check(f"{name}: after one of two fingers is lifted, the other one moves", gone == (30, 20), gone)

        def middle() -> tuple[float, float]:
            state = t.state()
            box = state["stage"]
            return ((box["left"] + box["width"] / 2 - state["left"]) / state["width"], (box["top"] + box["height"] / 2 - state["top"]) / state["height"])

        before_turn = middle()
        t.page.set_viewport_size({"width": 844, "height": 390})
        t.settle()
        turned = middle()
        check(f"{name}: turning the phone keeps the place", max(abs(a - b) for a, b in zip(before_turn, turned)) < 0.01, tuple(round(v, 2) for v in turned))
        t.finish(f"{name} touch")

    t = Tester(browser, url, touch=False, script=NO_FULLSCREEN)
    scroll = t.state()["scroll"]
    t.click("open")
    for key in ("ArrowDown", "PageDown", "End"):
        t.page.keyboard.press(key)
    t.page.locator(".diagram-hint").hover()
    t.page.mouse.wheel(0, 300)
    t.settle()
    check(f"{name}: keys and wheel do not scroll the page behind", t.state()["scroll"] == scroll, t.state()["scroll"] - scroll)
    t.finish(f"{name} page behind")

    t = Tester(browser, url, touch=False)
    t.click("open")
    t.page.evaluate("""() => { const old = document.querySelector('.diagram-stage').firstElementChild, el = document.createElement('div');
      el.className = 'mermaid'; el.innerHTML = '<div style="height: 200px"></div>'; old.replaceWith(el); }""")
    t.settle()
    state = t.state()
    check(f"{name}: a diagram that is drawn late fits", abs(state["width"] - state["stage"]["width"]) < 2 or abs(state["height"] - state["stage"]["height"]) < 2, round(state["width"]))
    if state["fullscreen"]:
        t.page.evaluate("(document.exitFullscreen || document.webkitExitFullscreen).call(document)")
        t.settle()
        check(f"{name}: the end of the fullscreen mode closes the large view", not t.state()["open"])
    else:
        t.click("close")
    t.page.evaluate("document.querySelector('.diagram-open').click(); document.querySelector('.diagram-close').click()")
    t.page.wait_for_timeout(1000)
    check(f"{name}: closing at once also ends the fullscreen mode", not t.state()["open"] and not t.state()["fullscreen"])
    t.finish(f"{name} desktop")

    t = Tester(browser, url, touch=False, script="delete HTMLDialogElement.prototype.showModal; delete window.ResizeObserver;")
    t.click("in")
    check(f"{name}: old browsers can zoom, and get no button that does not work", not t.page.locator(".diagram-open").is_visible() and abs(t.state()["scale"] - 1.5) < 0.01)
    t.finish(f"{name} old browser")


def serve(site: Path) -> str:
    prefix = "/immich-unraid-manual"

    class Handler(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path: str) -> str:
            return super().translate_path(path.removeprefix(prefix))

        def log_message(self, *_: object) -> None:
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}{prefix}/"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--site", type=Path, default=Path("site"), help="folder with the built site")
    parser.add_argument("--browser", action="append", choices=["chromium", "firefox", "webkit"])
    args = parser.parse_args()

    pages = [path for path in sorted(args.site.rglob("index.html")) if re.search(r'class="mermaid"', path.read_text(encoding="utf-8"))]
    if not pages:
        sys.exit(f"No page with a diagram in {args.site}")
    url = serve(args.site) + f"{pages[0].parent.relative_to(args.site).as_posix()}/"
    with sync_playwright() as playwright:
        for name in args.browser or ["chromium"]:
            browser = getattr(playwright, name).launch()
            if name == "chromium":
                test_touch(browser, url)
                test_touch_large(browser, url)
            test_desktop(browser, url)
            test_limits(browser, url)
            browser.close()
    print(f"{failures} problems found")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
