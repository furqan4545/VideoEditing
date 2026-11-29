"""Serve a live VIDEO.md composition, collect review notes, and capture approved video."""

import argparse
import json
import math
import mimetypes
import re
import shutil
import subprocess
import sys
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock, Thread
from time import sleep
from urllib.parse import quote, unquote, urlsplit

HOST = "127.0.0.1"
ASSETS = Path(__file__).parent
APP_FILES = {"/": "review.html", "/viewer.js": "viewer.js"}
APP_TYPES = {"/": "text/html; charset=utf-8", "/viewer.js": "text/javascript; charset=utf-8"}


def within(root, candidate):
    """Resolve symlinks as well as '..' before serving or reading a project path."""
    path = (root / candidate).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Path is outside the selected project.")
    return path


def local_url(host, path):
    return f"http://{host}/project/{quote(path)}"


def write_json(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    temp.replace(path)


def numbered_files(output, prefix):
    matches = ((path.stem.removeprefix(prefix), path) for path in output.glob(f"{prefix}*.json"))
    return sorted((int(number), path) for number, path in matches if number.isdecimal())


def wait_for_event(output, after):
    if after is None:
        after = max((number for number, _ in numbered_files(output, "event-")), default=0)
    print(f"Waiting after review event {after}", flush=True)
    while True:
        for number, path in numbered_files(output, "event-"):
            if number > after:
                print(path.read_text().strip(), flush=True)
                return
        sleep(0.25)


def valid_region(region):
    return (
        isinstance(region, list)
        and len(region) == 4
        and all(type(v) in (int, float) and 0 <= v <= 1 for v in region)
        and region[2] > 0
        and region[3] > 0
        and region[0] + region[2] <= 1.000001
        and region[1] + region[3] <= 1.000001
    )


def group_notes(notes):
    if not isinstance(notes, list) or not 1 <= len(notes) <= 200:
        raise ValueError("Send between 1 and 200 notes per round.")
    groups = {}
    for note in notes:
        if not isinstance(note, dict):
            raise ValueError("Each note must be an object.")
        seconds, text = note.get("seconds"), note.get("text")
        if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0:
            raise ValueError("Each note needs a nonnegative time.")
        if not isinstance(text, str) or not 1 <= len(text.strip()) <= 4000:
            raise ValueError("Each note needs text of at most 4000 characters.")
        scene = note.get("scene")
        if not isinstance(scene, str) or not 1 <= len(scene) <= 160:
            raise ValueError("Each note needs a scene or a whole-video label.")
        scene_id = note.get("sceneId")
        if scene_id is not None and (not isinstance(scene_id, str) or not 1 <= len(scene_id) <= 160):
            raise ValueError("Scene IDs must be short strings.")
        region = note.get("region")
        if region is not None and not valid_region(region):
            raise ValueError("The selected region must fit inside the frame.")
        group = groups.setdefault((scene_id, scene), [])
        group.append({"seconds": seconds, "text": text.strip(), "region": region})
    return [
        {"scene": scene, "sceneId": scene_id, "notes": sorted(items, key=lambda note: note["seconds"])}
        for (scene_id, scene), items in sorted(groups.items(), key=lambda pair: min(n["seconds"] for n in pair[1]))
    ]


class ReviewServer(ThreadingHTTPServer):
    def __init__(self, project, entry, port):
        super().__init__((HOST, port), ReviewRequest)
        self.project, self.entry = project, entry
        self.output = within(project, ".video-review")
        self.host = f"{HOST}:{self.server_port}"
        self.url = local_url(self.host, entry)
        self.lock = Lock()
        self.job = {"state": "idle"}

    def record_event(self, event):
        cursor = max((number for number, _ in numbered_files(self.output, "event-")), default=0) + 1
        write_json(self.output / f"event-{cursor:06d}.json", {"cursor": cursor, **event})

    def send_notes(self, notes):
        groups = group_notes(notes)
        with self.lock:
            self.output.mkdir(exist_ok=True)
            number = max((number for number, _ in numbered_files(self.output, "notes-")), default=0) + 1
            path = self.output / f"notes-{number:03d}.json"
            write_json(path, {"entry": self.entry, "groups": groups})
            result = {"path": str(path), "count": len(notes)}
            self.record_event({"type": "notes", **result})
        return result

    def approve_render(self):
        with self.lock:
            if self.job["state"] == "rendering":
                raise ValueError("A render is already running.")
            self.output.mkdir(exist_ok=True)
            result = next(
                self.output / f"approved-{index:03d}.mp4"
                for index in range(1, sys.maxsize)
                if not (self.output / f"approved-{index:03d}.mp4").exists()
            )
            self.job = {"state": "rendering"}
        Thread(target=self.render, args=(result,), daemon=True).start()
        return self.job

    def render(self, result):
        try:
            save_video(self.project, self.url, result)
            status = {"state": "done", "path": str(result)}
        except Exception as exc:
            status = {"state": "error", "message": str(exc)}
        with self.lock:
            try:
                self.record_event({"type": "render", **status})
            finally:
                self.job = status


class ReviewRequest(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_json(self, value, status=200):
        data = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_file(self, path, mime, head):
        size = path.stat().st_size
        start, end = 0, size - 1
        request_range = self.headers.get("Range")
        if request_range:
            match = re.fullmatch(r"bytes=(\d*)-(\d*)", request_range)
            if not match or not any(match.groups()) or not size:
                self.send_error(416)
                return
            first, last = match.groups()
            if first:
                start = int(first)
                end = min(end, int(last)) if last else end
            else:
                start = max(0, size - int(last))
            if start > end:
                self.send_error(416)
                return
        self.send_response(206 if request_range else 200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Accept-Ranges", "bytes")
        if request_range:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if head:
            return
        try:
            with path.open("rb") as source:
                source.seek(start)
                remaining = end - start + 1
                while remaining:
                    data = source.read(min(remaining, 128 * 1024))
                    if not data:
                        break
                    self.wfile.write(data)
                    remaining -= len(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def get(self, head=False):
        if self.headers.get("Host") != self.server.host:
            self.send_error(403)
            return
        route = urlsplit(self.path).path
        if route in APP_FILES:
            self.send_file(ASSETS / APP_FILES[route], APP_TYPES[route], head)
        elif route == "/api/project" and not head:
            self.send_json({"entry": self.server.url})
        elif route == "/api/render" and not head:
            self.send_json(self.server.job)
        elif route.startswith("/project/"):
            try:
                relative = unquote(route.removeprefix("/project/"))
                path = within(self.server.project, relative)
                if any(part.startswith(".") for part in path.relative_to(self.server.project).parts):
                    raise ValueError("Hidden path")
                if not path.is_file():
                    raise ValueError("Missing file")
            except (ValueError, OSError):
                self.send_error(404)
                return
            content_type = mimetypes.guess_type(path)[0] or "application/octet-stream"
            self.send_file(path, content_type, head)
        else:
            self.send_error(404)

    def do_GET(self):
        self.get()

    def do_HEAD(self):
        self.get(head=True)

    def do_POST(self):
        origin = f"http://{self.server.host}"
        if self.headers.get("Origin") != origin or self.headers.get("Host") != self.server.host:
            self.send_error(403)
            return
        try:
            route = urlsplit(self.path).path
            if self.headers.get_content_type() != "application/json":
                raise ValueError("The request must contain JSON.")
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1024 * 1024:
                raise ValueError("Missing or oversized request.")
            data = json.loads(self.rfile.read(size))
            if route == "/api/notes":
                self.send_json(self.server.send_notes(data), 201)
            elif route == "/api/render" and data == {"approved": True}:
                self.send_json(self.server.approve_render(), 202)
            else:
                self.send_error(404)
        except ValueError as exc:
            self.send_json({"message": str(exc)}, 400)
        except OSError as exc:
            self.send_json({"message": str(exc)}, 500)


@contextmanager
def composition(url):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
            page.goto(url, wait_until="load")
            page.wait_for_function("typeof window.__video?.seek === 'function'")
            info = page.evaluate("""async () => {
                const {duration, width, height, fps, ready, audio} = window.__video;
                await Promise.race([
                    Promise.all([ready, document.fonts.ready]),
                    new Promise((_, reject) => setTimeout(() => reject(new Error("Composition assets are still loading.")), 30000)),
                ]);
                return {duration, width, height, fps, audio: audio && new URL(audio, document.baseURI).href};
            }""")
            for key in ("duration", "width", "height", "fps"):
                value = info[key]
                if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                    raise ValueError(f"window.__video.{key} must be a positive number.")
            if any(int(info[key]) != info[key] for key in ("width", "height")):
                raise ValueError("Composition width and height must be whole pixels.")
            page.set_viewport_size({key: int(info[key]) for key in ("width", "height")})
            yield page, info
        finally:
            browser.close()


def grab(page, seconds, *, region=None, quality=92):
    page.evaluate("""async seconds => {
        let timer;
        try {
            await Promise.race([
                Promise.resolve(window.__video.seek(seconds)),
                new Promise((_, reject) => {
                    timer = setTimeout(() => reject(new Error("The composition did not finish seeking.")), 15000);
                }),
            ]);
        } finally {
            clearTimeout(timer);
        }
    }""", seconds)
    clip = None
    if region:
        size = page.viewport_size
        clip = dict(zip(("x", "y", "width", "height"), (v * size[k] for v, k in zip(
            region, ("width", "height", "width", "height")
        ))))
    return page.screenshot(type="jpeg", quality=quality, clip=clip, timeout=15000)


def resolve_audio(project, url, audio):
    parsed = urlsplit(audio)
    if parsed.netloc != urlsplit(url).netloc or not parsed.path.startswith("/project/"):
        raise ValueError("The soundtrack must be a local file inside the project.")
    path = within(project, unquote(parsed.path.removeprefix("/project/")))
    if not path.is_file():
        raise ValueError(f"Soundtrack is missing: {path}")
    return path


def save_video(project, url, result):
    temp = result.with_suffix(".partial.mp4")
    try:
        with composition(url) as (page, info):
            fps = info["fps"]
            frames = math.ceil(info["duration"] * fps - 1e-9)
            command = [
                "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                "-f", "image2pipe", "-framerate", str(fps), "-vcodec", "mjpeg", "-i", "pipe:0",
            ]
            if info.get("audio"):
                audio = resolve_audio(project, url, info["audio"])
                command += ["-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "256k"]
            command += [
                "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", "-t", str(info["duration"]), str(temp),
            ]
            with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
                try:
                    for frame in range(frames):
                        encoder.stdin.write(grab(page, frame / fps))
                except BaseException:
                    encoder.kill()
                    raise
                finally:
                    encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError("FFmpeg failed to write the approved video. See the server log.")
        temp.replace(result)
    finally:
        temp.unlink(missing_ok=True)


def inspect(server, at, region):
    from io import BytesIO
    from PIL import Image, ImageDraw

    server.output.mkdir(exist_ok=True)
    with composition(server.url) as (page, info):
        if at is not None:
            if not math.isfinite(at) or not 0 <= at < info["duration"]:
                raise ValueError("Choose a timestamp inside the animation.")
            dest = server.output / f"frame-{at:g}{'-crop' if region else ''}.jpg"
            dest.write_bytes(grab(page, at, region=region))
            return dest
        frames = math.ceil(info["duration"])
        columns = min(5, frames)
        tile_w = 240
        tile_h = round(tile_w * info["height"] / info["width"])
        tile_h = min(270, max(1, tile_h))
        row_h = tile_h + 24
        sheet = Image.new("RGB", (columns * tile_w, math.ceil(frames / columns) * row_h), "#17191c")
        labels = ImageDraw.Draw(sheet)
        for t in range(frames):
            x, y = t % columns * tile_w, t // columns * row_h
            with Image.open(BytesIO(grab(page, t, quality=84))) as frame:
                frame.thumbnail((tile_w, tile_h))
                sheet.paste(frame, (x + (tile_w - frame.width) // 2, y + (tile_h - frame.height) // 2))
            labels.text((x + 8, y + tile_h + 5), f"{t // 60:02}:{t % 60:02}", fill="#f1f3f5")
        dest = server.output / "contact-sheet.jpg"
        sheet.save(dest, quality=90)
        return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("serve", "inspect", "wait"))
    parser.add_argument("project", type=Path)
    parser.add_argument("--entry", default="video/index.html")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--after", type=int, help="Wait after this event cursor. Defaults to the latest event.")
    parser.add_argument("--at", type=float, help="Inspect one frame at this time in seconds.")
    parser.add_argument("--region", type=float, nargs=4, metavar=("X", "Y", "W", "H"))
    args = parser.parse_args()

    project = args.project.resolve()
    entry = within(project, args.entry)
    if not entry.is_file() or not any((project / name).is_file() for name in ("VIDEO.md", "video.md")):
        parser.error("Expected a project with VIDEO.md and a composition at the --entry path.")
    if args.region and (args.at is None or not valid_region(args.region)):
        parser.error("--region requires --at and a nonempty normalized rectangle inside the frame.")
    if args.action == "wait":
        if args.after is not None and args.after < 0:
            parser.error("--after must be a nonnegative cursor.")
        wait_for_event(within(project, ".video-review"), args.after)
        return
    if args.action == "serve" and not shutil.which("ffmpeg"):
        parser.error("FFmpeg is needed for Approve & render.")

    with ReviewServer(project, entry.relative_to(project).as_posix(), args.port) as server:
        print(f"Review: http://{server.host}/", flush=True)
        print(f"Composition: {server.url}", flush=True)
        if args.action == "serve":
            server.serve_forever()
        else:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                print(inspect(server, args.at, args.region))
            finally:
                server.shutdown()
                worker.join()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, ImportError) as error:
        sys.exit(str(error))
