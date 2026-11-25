"""fw shot: a screenshot with the browser that is already installed, so lanes can see their own work."""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from fw.core import Stop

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


def cmd_shot(root, _, args):
    size = re.fullmatch(r"(\d{2,4})x(\d{2,4})", args.size)
    if not size:
        raise Stop("--size looks like 390x844")
    page = target(root, args.url)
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
                            f"--user-data-dir={profile}", f"--window-size={size[1]},{size[2]}",
                            f"--screenshot={out}", page], capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            raise Stop("the browser did not finish in 60s", 1)
    if not out.exists() or out.stat().st_mtime_ns == before:
        raise Stop("no picture was taken: is the page up?", 1)
    print(f"wrote {args.out} ({out.stat().st_size // 1024} KB)"
          + ("  note: browsers may not go narrower than 500" if int(size[1]) < 500 else ""))
    return 0
