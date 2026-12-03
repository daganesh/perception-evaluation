#!/usr/bin/env python3
"""Local debug viewer for the world model.

    python viewer/server.py --inputs <dir> --outputs <dir> [--port 8765]

Serves on 127.0.0.1 only. See viewer/README.md.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from viewer import frames, sessions  # noqa: E402

STATIC = Path(__file__).resolve().parent / "static"
TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css"}


class State:
    def __init__(self, export_dir: Path):
        self.inputs: Path | None = None
        self.outputs: Path | None = None
        self.sessions: dict[str, sessions.Session] = {}
        self.errors: list[str] = []
        self.export_dir = export_dir
        self.lock = threading.Lock()

    def load(self, inputs: str, outputs: str | None) -> dict:
        ip = Path(inputs).expanduser()
        if not ip.is_dir():
            raise ValueError(f"inputs folder not found: {inputs}")
        op = Path(outputs).expanduser() if outputs else None
        if op is not None and not op.is_dir():
            raise ValueError(f"outputs folder not found: {outputs}")
        with self.lock:
            self.inputs, self.outputs = ip, op
            self.sessions, self.errors = sessions.load_all(ip, op)
        return self.listing()

    def listing(self) -> dict:
        return {"inputs": str(self.inputs or ""), "outputs": str(self.outputs or ""),
                "sessions": [{"name": n, "has_gt": s.gt is not None,
                              "frames": len(s.frames),
                              "runs": {r.name: r.error for r in s.runs.values()}}
                             for n, s in self.sessions.items()],
                "errors": self.errors}


def make_handler(state: State):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body: bytes, ctype="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code=200):
            self._send(code, json.dumps(obj).encode())

        def _session(self, name):
            s = state.sessions.get(name)
            if s is None:
                raise KeyError(f"unknown session {name!r}")
            return s

        def do_GET(self):
            url = urlparse(self.path)
            parts = [p for p in url.path.split("/") if p]
            try:
                if not parts:
                    return self._static("index.html")
                if parts[0] != "api":
                    return self._static("/".join(parts))
                if parts[1:] == ["state"]:
                    return self._json(state.listing())
                if parts[1:] == ["browse"]:
                    return self._json(browse(parse_qs(url.query).get("path", [""])[0]))
                if parts[1] == "session" and len(parts) == 3:
                    return self._json(frames.session_summary(self._session(parts[2])))
                if parts[1] == "session" and len(parts) == 5:
                    s = self._session(parts[2])
                    i = int(parts[4])
                    if not 0 <= i < len(s.frames):
                        raise KeyError(f"no frame {i}")
                    if parts[3] == "frame":
                        return self._json(frames.build_frame(s, i))
                    if parts[3] == "image":
                        return self._send(200, s.frames[i]["image"].read_bytes(), "image/png")
                self._json({"error": "not found"}, 404)
            except (KeyError, ValueError) as exc:
                self._json({"error": str(exc)}, 404)
            except Exception as exc:  # keep the server alive, tell the page
                self._json({"error": f"{type(exc).__name__}: {exc}"}, 500)

        def do_POST(self):
            url = urlparse(self.path)
            parts = [p for p in url.path.split("/") if p]
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n)
            try:
                if parts == ["api", "load"]:
                    req = json.loads(body or b"{}")
                    return self._json(state.load(req.get("inputs", ""), req.get("outputs") or None))
                if len(parts) == 4 and parts[:2] == ["api", "export"]:
                    s = self._session(parts[2])
                    out = state.export_dir / s.name
                    out.mkdir(parents=True, exist_ok=True)
                    if parts[3] == "finish":
                        return self._json(finish_export(out))
                    if not re.fullmatch(r"\d+", parts[3]):
                        raise ValueError("bad frame number")
                    (out / f"frame_{int(parts[3]):04d}.png").write_bytes(body)
                    return self._json({"ok": True})
                self._json({"error": "not found"}, 404)
            except (KeyError, ValueError) as exc:
                self._json({"error": str(exc)}, 400)
            except Exception as exc:
                self._json({"error": f"{type(exc).__name__}: {exc}"}, 500)

        def _static(self, rel):
            p = (STATIC / rel).resolve()
            if STATIC.resolve() not in p.parents or not p.is_file():
                return self._json({"error": "not found"}, 404)
            self._send(200, p.read_bytes(), TYPES.get(p.suffix, "application/octet-stream"))

    return Handler


def browse(path: str) -> dict:
    p = Path(path).expanduser() if path else Path.cwd()
    p = p.resolve()
    if not p.is_dir():
        raise ValueError(f"not a folder: {path}")
    subs = sorted(c.name for c in p.iterdir() if c.is_dir() and not c.name.startswith("."))
    return {"path": str(p), "parent": str(p.parent), "folders": subs}


def finish_export(out: Path) -> dict:
    result = {"folder": str(out), "frames": len(list(out.glob("frame_*.png"))), "mp4": None}
    if shutil.which("ffmpeg") and result["frames"]:
        mp4 = out / "video.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "10", "-i",
                        str(out / "frame_%04d.png"), "-pix_fmt", "yuv420p", str(mp4)], check=True)
        result["mp4"] = str(mp4)
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--inputs", help="folder of session folders")
    ap.add_argument("--outputs", help="folder of <session>/<run>.jsonl")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--export-dir", type=Path, default=Path("viewer_export"))
    args = ap.parse_args(argv)
    state = State(args.export_dir)
    if args.inputs:
        state.load(args.inputs, args.outputs)
        print(f"loaded {len(state.sessions)} session(s); {len(state.errors)} error(s)")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(state))
    print(f"http://127.0.0.1:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
