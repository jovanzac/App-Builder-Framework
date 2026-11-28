"""fw shot: a screenshot with the browser that is already installed, so lanes can see their own work."""
import os
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, urlparse

from fw.core import Stop, load_project

NAMES = ("msedge", "google-chrome", "chromium", "chromium-browser", "chrome")
PLACES = [
    r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe",
    r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe",
    r"%ProgramFiles%\Google\Chrome\Application\chrome.exe",
    r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe",
    r"%LocalAppData%\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


def browser():
    for n in NAMES:
        if path := shutil.which(n):
            return path
    return next((p for p in map(os.path.expandvars, PLACES) if Path(p).exists()), None)


def target(root, url):
    """Only this machine: a local server, or a file of the project."""
    parts = urlparse(url)
    if parts.scheme in ("http", "https"):
        if parts.hostname not in ("localhost", "127.0.0.1", "::1"):
            raise Stop("only local pages: http://127.0.0.1:… or a file in the project")
        return url
    f = (root / url).resolve()
    if not f.is_file() or not f.is_relative_to(root.resolve()):
        raise Stop(f"no such file in the project: {url}")
    return f.as_uri()


class App:
    """The app from project.json "run", on a free port with its own data folder."""

    def __init__(self, root):
        self.root, self.run = root, load_project(root).get("run") or {}
        if not self.run.get("cmd"):
            raise Stop('project.json has no "run" (cmd, env, ready), so the app cannot be started here')

    def __enter__(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.data = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)

        def fill(x):
            return str(x).replace("{port}", str(self.port)).replace("{data}", self.data.name)

        env = {**os.environ, "PYTHONUTF8": "1", **{k: fill(v) for k, v in self.run.get("env", {}).items()}}
        log = self.root / ".fw/logs/run.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        self.log = log.open("wb")
        own = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
        self.proc = subprocess.Popen(fill(self.run["cmd"]), shell=True, cwd=self.root, env=env,
                                     stdin=subprocess.DEVNULL, stdout=self.log, stderr=subprocess.STDOUT, **own)
        url = f"http://127.0.0.1:{self.port}"
        end = time.time() + 60
        while time.time() < end:
            try:
                urllib.request.urlopen(url + self.run.get("ready", "/"), timeout=3).close()
                return url
            except urllib.error.HTTPError:
                return url
            except OSError:
                if self.proc.poll() is not None:
                    break
                time.sleep(0.3)
        self.__exit__()
        raise Stop(f"the app did not come up, see {log}", 1)

    def __exit__(self, *args):
        # the shell's children too
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.proc.pid)], capture_output=True)
        else:
            import signal
            try:
                os.killpg(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.proc.wait()
        self.log.close()
        self.data.cleanup()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Proxy:
    """In front of a local page: adds a cookie, and frames it so phone widths are true."""

    def __init__(self, base, cookie, size):
        opener = urllib.request.build_opener(NoRedirect)
        w, h = size

        class Handler(BaseHTTPRequestHandler):
            def forward(self):
                if self.path.startswith("/__frame?"):
                    body = (f'<!doctype html><body style="margin:0"><iframe src="{self.path[9:]}" width="{w}" '
                            f'height="{h}" style="border:0"></iframe>').encode()
                    return self.answer(200, [("Content-Type", "text/html")], body)
                data = self.rfile.read(int(self.headers.get("Content-Length") or 0)) or None
                heads = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "cookie", "accept-encoding", "connection")}
                cookies = [c for c in (self.headers.get("Cookie"), cookie) if c]
                if cookies:
                    heads["Cookie"] = "; ".join(cookies)
                req = urllib.request.Request(base + self.path, data, heads, method=self.command)
                try:
                    r = opener.open(req, timeout=30)
                except urllib.error.HTTPError as e:
                    r = e
                except OSError:
                    return self.answer(502, [], b"")
                drop = ("x-frame-options", "content-security-policy", "transfer-encoding", "connection", "content-length")
                self.answer(r.status, [(k, v) for k, v in r.headers.items() if k.lower() not in drop], r.read())

            def answer(self, code, heads, body):
                self.send_response(code)
                for k, v in heads:
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            do_GET = do_POST = do_HEAD = forward

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.server.server_port}"

    def __exit__(self, *args):
        self.server.shutdown()
        self.server.server_close()


def cmd_shot(root, _, args):
    if not re.fullmatch(r"\d{2,4}x\d{2,4}", args.size):
        raise Stop("--size looks like 390x844")
    if args.url[:1] in ("/", "@"):          # @board: Git Bash rewrites a leading slash
        with App(root) as url:
            return local(root, url, "/" + args.url[1:].lstrip("/"), args)
    parts = urlparse(args.url)
    if parts.scheme == "http":
        target(root, args.url)
        path = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
        return local(root, f"http://{parts.netloc}", path, args)
    if parts.scheme not in ("", "file"):
        return take(root, args.url, args)
    target(root, parts.path)                         # a project file: served, so phone widths are true
    page = (root / parts.path).resolve()
    with Files(root) as base:
        return local(root, base, file_path(root, page) + (f"?{parts.query}" if parts.query else ""), args)


def file_path(root, page):
    return "/" + quote(page.relative_to(root.resolve()).as_posix())


class Files:
    """The project folder on a local port, for as long as the pictures take."""

    def __init__(self, root):
        folder = str(root.resolve())

        class Handler(SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=folder, **kw)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.server.server_port}"

    def __exit__(self, *args):
        self.server.shutdown()
        self.server.server_close()


def local(root, base, path, args):
    size = [int(x) for x in args.size.split("x")]
    if size[0] >= 500 and not args.cookie:
        return take(root, base + path, args)
    with Proxy(base, args.cookie, size) as url:
        return take(root, url + (f"/__frame?{path}" if size[0] < 500 else path), args)


def take(root, url, args):
    size = re.fullmatch(r"(\d{2,4})x(\d{2,4})", args.size)
    page = target(root, url)
    out = (root / args.out).resolve()
    if not out.is_relative_to(root.resolve()) or out.suffix != ".png":
        raise Stop("the picture must be a .png inside the project")
    exe = browser()
    if not exe:
        raise Stop("no Edge, Chrome or Chromium found")
    out.parent.mkdir(parents=True, exist_ok=True)
    before = out.stat().st_mtime_ns if out.exists() else None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        try:
            subprocess.run([exe, "--headless", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
                            f"--user-data-dir={profile}", f"--window-size={max(500, int(size[1]))},{size[2]}", "--virtual-time-budget=4000",
                            f"--screenshot={out}", page], capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            raise Stop("the browser did not finish in 60s", 1)
    if not out.exists() or out.stat().st_mtime_ns == before:
        raise Stop("no picture was taken: is the page up?", 1)
    print(f"wrote {args.out} ({out.stat().st_size // 1024} KB)")
    return 0
