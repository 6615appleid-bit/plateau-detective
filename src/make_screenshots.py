#!/usr/bin/env python3
"""Render demo screenshots + video scenes with headless Chromium.

Direction B (premium minimal) is a typographic design, so screenshots
must be real browser renders of the actual pages — never PIL drawings.
Uses the Playwright-bundled Chromium headless shell when present,
otherwise a system chromium/google-chrome on PATH.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from analysis import analyze  # noqa: E402
from adapter import MockAdapter  # noqa: E402
from build_demo import CSS, _bar, lift_section, render  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "assets" / "screenshots"
SCENES = ROOT / "assets" / "video-scenes"


def find_chromium() -> str:
    cache = Path.home() / ".cache" / "ms-playwright"
    for pattern in ("chromium_headless_shell-*/chrome-headless-shell-linux64"
                    "/chrome-headless-shell",
                    "chromium-*/chrome-linux/chrome"):
        hits = sorted(cache.glob(pattern))
        if hits:
            return str(hits[-1])
    for name in ("chromium", "chromium-browser", "google-chrome",
                 "google-chrome-stable"):
        path = shutil.which(name)
        if path:
            return path
    sys.exit("No Chromium found for screenshots")


def shoot(browser: str, url: str, out: Path, width: int, height: int):
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [browser, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
           "--force-device-scale-factor=1",
           f"--window-size={width},{height}",
           "--virtual-time-budget=4000",
           f"--screenshot={out}", url]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    print(f"{out.relative_to(ROOT)}  {width}x{height}")


def main() -> None:
    browser = find_chromium()
    index = (ROOT / "index.html").resolve()
    if not index.exists():
        sys.exit("index.html missing; run build_demo.py first")
    base = index.as_uri()

    empty = analyze({"source": "hevy", "athlete": "mill0910",
                     "workouts": []})
    report = analyze(MockAdapter(
        ROOT / "data" / "mock_workouts.json").fetch_workouts())
    bench = next(d for d in report["diagnoses"]
                 if d["exercise"] == "Barbell Bench Press")
    # Anchor screenshots capture blank in the headless shell, so the
    # detail/limits scenes render the same components on their own page.
    def component_page(body: str, extra_css: str = "") -> str:
        return ("<!DOCTYPE html><html lang=\"en\"><head><meta charset="
                "\"utf-8\"><style>" + CSS + extra_css
                + "</style></head><body>"
                + _bar(demo=True) + "<main class=\"wrap\">" + body
                + "</main></body></html>")
    limits_body = (
        '<section class="limits" style="padding-top:150px">'
        "<h2>What the log<br>cannot <em>show.</em></h2><p>A training log "
        "does not contain " + ", ".join(report["unmeasured_factors"])
        + ". Any of those can stall a lift. Causes are ranked from the "
        "log alone, each with its evidence and confidence, and "
        "“not enough data” is a first-class answer.</p></section>")
    with tempfile.TemporaryDirectory() as tmp:
        empty_page = Path(tmp) / "empty.html"
        empty_page.write_text(render(empty, demo=False), encoding="utf-8")
        empty_url = empty_page.resolve().as_uri()
        detail_page = Path(tmp) / "detail.html"
        detail_page.write_text(
            component_page(lift_section(bench).replace(
                'class="lift"', 'class="lift" style="padding-top:64px"')),
            encoding="utf-8")
        detail_url = detail_page.resolve().as_uri()
        scene_detail = Path(tmp) / "scene-detail.html"
        scene_detail.write_text(component_page(
            lift_section(bench).replace(
                'class="lift"', 'class="lift" style="padding-top:24px"'),
            ".focus{margin-top:34px}.chart{margin-top:28px}"
            ".volume{margin-top:20px}.bottom{margin-top:34px}"),
            encoding="utf-8")
        scene_detail_url = scene_detail.resolve().as_uri()
        limits_page = Path(tmp) / "limits.html"
        limits_page.write_text(component_page(limits_body),
                               encoding="utf-8")
        limits_url = limits_page.resolve().as_uri()

        # Submission screenshots, 1600 wide.
        shoot(browser, base, SHOTS / "01-demo-overview.png", 1600, 1100)
        shoot(browser, detail_url,
              SHOTS / "02-bench-plateau-detail.png", 1600, 1420)
        shoot(browser, empty_url,
              SHOTS / "03-empty-state-new-account.png", 1600, 1000)

        # Video scenes, 1920x1080.
        shoot(browser, base, SCENES / "scene-1-overview.png", 1920, 1080)
        shoot(browser, detail_url,
              SCENES / "scene-2-detail.png", 1920, 1080)
        shoot(browser, empty_url, SCENES / "scene-3-empty.png", 1920, 1080)
        shoot(browser, limits_url,
              SCENES / "scene-4-limits.png", 1920, 1080)


if __name__ == "__main__":
    main()
