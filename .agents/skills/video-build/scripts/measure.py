"""Report composition geometry, timeline, text, fonts, and audio without screenshots."""

import argparse
import json
import math
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def is_local(url):
    parts = urlsplit(url)
    return parts.scheme in ("http", "https") and parts.hostname in (
        "localhost", "127.0.0.1", "::1"
    )


def validate_timeline(meta):
    required = ("duration", "width", "height", "fps")
    for field in required:
        value = meta.get(field)
        if type(value) not in (float, int) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{field} must be a positive finite number")
    if meta["width"] % 1 or meta["height"] % 1:
        raise ValueError("width and height must be whole pixels")
    if not math.isclose(meta["duration"] * meta["fps"], round(meta["duration"] * meta["fps"])):
        raise ValueError("duration must align to the frame rate")
    if not meta.get("scenes"):
        raise ValueError("scenes must cover the timeline")

    ids = set()
    previous_end = 0
    for scene in meta["scenes"]:
        if not scene.get("id") or scene["id"] in ids or not scene.get("label"):
            raise ValueError("scenes need unique IDs and labels")
        ids.add(scene["id"])
        start, end = scene["start"], scene["end"]
        if not math.isclose(start, previous_end, abs_tol=1e-6) or end <= start:
            raise ValueError(f"{scene['id']} does not follow the preceding scene")
        previous_end = end
    if not math.isclose(previous_end, meta["duration"], abs_tol=1e-6):
        raise ValueError("last scene must end at duration")


MEASURE_FRAME = """
async (time) => {
    await Promise.race([
        Promise.resolve(window.__video.seek(time)),
        new Promise((_, reject) => setTimeout(() => reject(new Error("seek timeout")), 15000)),
    ]);
    const bounds = element => {
        const { x, y, width, height } = element.getBoundingClientRect();
        return { x, y, width, height };
    };
    const stage = document.querySelector("[data-video-stage]") ?? document.documentElement;
    const checks = Array.from(document.querySelectorAll("[data-video-check]"))
        .filter(element => element.checkVisibility({opacityProperty: true, visibilityProperty: true}))
        .map(element => {
            const style = getComputedStyle(element);
            return {
                element: element.dataset.videoCheck || element.id || element.tagName,
                bounds: bounds(element),
                text: element.textContent.trim(),
                font: style.fontFamily,
                fontSize: style.fontSize,
                textOverflow: element.scrollWidth > element.clientWidth + 1
                    || (style.overflowY !== "visible"
                        && element.scrollHeight > element.clientHeight + 1),
            };
        });
    return { stage: bounds(stage), checks };
}
"""


def measure(page, url, extra_times):
    errors = []
    aborted_media = []

    def request_failed(request):
        if request.resource_type == "media" and request.failure == "net::ERR_ABORTED":
            aborted_media.append(request.url)
        else:
            errors.append(f"{request.failure} {request.url}")

    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", request_failed)
    page.on("response", lambda response: errors.append(f"{response.status} {response.url}")
            if response.status >= 400 else None)
    page.goto(url)
    page.wait_for_function("typeof window.__video?.seek === 'function'")
    meta = page.evaluate("""
        () => {
            const { duration, width, height, fps, scenes, audio } = window.__video;
            return { duration, width, height, fps, scenes, audio };
        }
    """)
    validate_timeline(meta)
    width, height, duration = meta["width"], meta["height"], meta["duration"]
    page.set_viewport_size({"width": int(width), "height": int(height)})
    page.evaluate("""
        () => Promise.race([
            Promise.all([window.__video.ready, document.fonts.ready]),
            new Promise((_, reject) => setTimeout(() => reject(new Error("assets not ready")), 15000)),
        ]).then(() => null)
    """)
    if not all(math.isfinite(time) and 0 <= time <= duration for time in extra_times):
        raise ValueError("--at must be inside the composition duration")

    times = {0, duration, *extra_times}
    for scene in meta["scenes"]:
        start, end = scene["start"], scene["end"]
        times.update([start, (start + end) / 2, max(start, end - 1 / meta["fps"])])
    frames = []
    for time in sorted(times):
        frame = page.evaluate(MEASURE_FRAME, time)
        frames.append({"time": time, **frame})
        stage = frame["stage"]
        if max(abs(stage["x"]), abs(stage["y"]), abs(stage["width"] - width),
               abs(stage["height"] - height)) > 1:
            errors.append(f"{time:g}s: stage bounds do not match the full frame")
        for item in frame["checks"]:
            rect = item["bounds"]
            if (rect["x"] < -1 or rect["y"] < -1 or rect["x"] + rect["width"] > width + 1
                    or rect["y"] + rect["height"] > height + 1 or item["textOverflow"]):
                errors.append(f"{time:g}s: {item['element']} overflows its box or the frame")

    first_frame = {key: frames[0][key] for key in ("stage", "checks")}
    if page.evaluate(MEASURE_FRAME, 0) != first_frame:
        errors.append("Measured frame-zero state changed after seeking to the end and back")

    audio_duration = None
    audio_url = None
    if audio := meta.get("audio"):
        audio_url = page.evaluate("audio => new URL(audio, document.baseURI).href", audio)
        if not is_local(audio_url) or urlsplit(audio_url).netloc != urlsplit(url).netloc:
            raise ValueError("audio must resolve to the loopback project server")
        audio_duration = page.evaluate("""
            (url) => new Promise((resolve, reject) => {
                const audio = new Audio();
                const timeout = setTimeout(() => reject(new Error("audio metadata timeout")), 15000);
                audio.onloadedmetadata = () => {
                    clearTimeout(timeout);
                    resolve(audio.duration);
                };
                audio.onerror = () => {
                    clearTimeout(timeout);
                    reject(new Error("could not load audio: " + url));
                };
                audio.preload = "metadata";
                audio.src = url;
            })
        """, audio_url)

    # Chromium can stop the metadata-only request once it has the audio duration.
    errors.extend(f"net::ERR_ABORTED {url}" for url in aborted_media if url != audio_url)

    fonts = page.evaluate("Array.from(document.fonts, font => ({ family: font.family, status: font.status }))")
    return {"composition": meta, "audioDuration": audio_duration, "fonts": fonts,
            "samples": frames, "errors": list(dict.fromkeys(errors))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Composition URL on the local preview server")
    parser.add_argument("--at", type=float, action="append", default=[], help="Extra time to sample")
    args = parser.parse_args()
    if not is_local(args.url):
        parser.error("use a loopback preview URL")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            result = measure(browser.new_page(), args.url, args.at)
        except Exception as error:
            parser.exit(1, f"Measurement failed: {error}\n")
        finally:
            browser.close()
    print(json.dumps(result, indent=2))
    return bool(result["errors"])


if __name__ == "__main__":
    raise SystemExit(main())
