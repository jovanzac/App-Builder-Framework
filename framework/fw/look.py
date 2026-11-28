"""fw look: the design directions side by side, so the user chooses from real pages, not descriptions."""
import html
import webbrowser
from types import SimpleNamespace

from fw.core import Stop
from fw.shot import Files, browser, file_path, local

DESIGN = "docs/design"
SIZES = {"phone": "390x844", "desktop": "1280x800"}
THEMES = ("light", "dark")


def directions(root):
    """[(folder, screens, note)]: every folder of docs/design with pages, the current look first."""
    d = root / DESIGN
    found = []
    for f in sorted(d.iterdir()) if d.is_dir() else []:
        if f.is_dir() and f.name != "explored":
            screens = sorted(x.stem for x in f.glob("*.html"))
            if screens:
                found.append((f.name, screens, note(f)))
    return sorted(found, key=lambda x: x[0] != "chosen")


def note(folder):
    f = folder / "note.md"
    if not f.exists():
        return ""
    lines = [x.lstrip("#-* ").strip() for x in f.read_text(encoding="utf-8").splitlines()]
    return " ".join(x for x in lines if x)[:400]


def title(name):
    if name == "chosen":
        return "Current look"
    head, _, rest = name.partition("-")
    return f"{head.upper()} · {rest.replace('-', ' ')}" if len(head) == 1 and rest else name.replace("-", " ")


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Design directions</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root {{ --bg: #f4f4f2; --card: #fff; --text: #1d1d1b; --muted: #6b6b66; --line: #dcdcd6; --act: #1d1d1b; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg: #151514; --card: #1f1f1d; --text: #ececea; --muted: #9a9a94; --line: #34342f; --act: #ececea; }} }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font: 15px/1.5 system-ui, sans-serif; background: var(--bg); color: var(--text); }}
header {{ position: sticky; top: 0; z-index: 1; display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: center;
  padding: 14px 24px; background: var(--bg); border-bottom: 1px solid var(--line); }}
h1 {{ font-size: 17px; margin: 0 auto 0 0; }}
.seg {{ display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }}
.seg button {{ font: inherit; padding: 5px 12px; border: 0; background: transparent; color: var(--muted); cursor: pointer; }}
.seg button[aria-pressed="true"] {{ background: var(--act); color: var(--bg); }}
main {{ padding: 8px 24px 48px; }}
h2 {{ font-size: 15px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin: 32px 0 12px; }}
.row {{ display: flex; gap: 20px; overflow-x: auto; padding-bottom: 8px; }}
.dir {{ flex: none; background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 14px; }}
.dir h3 {{ font-size: 16px; margin: 0 0 2px; }} .dir h3 a {{ color: inherit; }}
.dir p {{ margin: 0 0 12px; max-width: 60ch; color: var(--muted); font-size: 13px; }}
.views {{ display: flex; gap: 14px; align-items: flex-start; }}
.frame {{ overflow: hidden; border: 1px solid var(--line); border-radius: 6px; background: #fff; }}
.frame iframe {{ border: 0; transform-origin: 0 0; display: block; }}
.phone {{ width: 273px; height: 591px; }} .phone iframe {{ width: 390px; height: 844px; transform: scale(.7); }}
.desktop {{ width: 640px; height: 400px; }} .desktop iframe {{ width: 1280px; height: 800px; transform: scale(.5); }}
.missing {{ color: var(--muted); font-size: 13px; }}
body[data-size="phone"] .desktop, body[data-size="desktop"] .phone {{ display: none; }}
</style></head>
<body data-size="phone">
<header><h1>Design directions</h1>
<span class="seg" data-set="theme"><button aria-pressed="true" data-v="light">Light</button><button data-v="dark">Dark</button></span>
<span class="seg" data-set="size"><button aria-pressed="true" data-v="phone">Phone</button><button data-v="desktop">Desktop</button><button data-v="both">Both</button></span>
</header>
<main>{body}</main>
<script>
const state = {{ theme: "light", size: "phone" }};
document.querySelectorAll(".seg").forEach(seg => seg.addEventListener("click", e => {{
  const b = e.target.closest("button"); if (!b) return;
  seg.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
  state[seg.dataset.set] = b.dataset.v;
  document.body.dataset.size = state.size;
  if (seg.dataset.set === "theme") document.querySelectorAll("iframe").forEach(f => f.src = f.dataset.src + "?theme=" + state.theme);
}}));
</script>
</body></html>
"""


def cell(name, screen, screens, about):
    head = f'<h3><a href="{html.escape(name)}/{html.escape(screen)}.html" target="_blank">{html.escape(title(name))}</a></h3>'
    head += f"<p>{html.escape(about)}</p>" if about else ""
    if screen not in screens:
        return f'<div class="dir">{head}<span class="missing">no {html.escape(screen)} screen here</span></div>'
    src = html.escape(f"{name}/{screen}.html")
    views = "".join(f'<div class="frame {k}"><iframe loading="lazy" title="{html.escape(title(name))}, {k}" '
                    f'data-src="{src}" src="{src}?theme=light"></iframe></div>' for k in SIZES)
    return f'<div class="dir">{head}<div class="views">{views}</div></div>'


def cmd_look(root, _, args):
    found = directions(root)
    if not found:
        raise Stop(f"no directions yet: one folder per direction in {DESIGN}/ (a-calm/, b-dense/, …), each with .html screens")
    screens = sorted({s for _, ss, _ in found for s in ss})
    body = "".join(f"<h2>{html.escape(s)}</h2><div class=\"row\">" + "".join(cell(n, s, ss, a) for n, ss, a in found) + "</div>"
                   for s in screens)
    out = root / DESIGN / "compare.html"
    out.write_text(PAGE.format(body=body), encoding="utf-8", newline="\n")
    print(f"wrote {DESIGN}/compare.html: {len(found)} directions ({', '.join(n for n, _, _ in found)}), screens: {', '.join(screens)}")
    if args.shots:
        shots(root, found)
    print(f"open it in a browser: {out.resolve().as_uri()}")
    if args.open:
        webbrowser.open(out.resolve().as_uri())
    return 0


def shots(root, found):
    """Every screen of every direction at phone and desktop, light and dark, into .fw/look/ (not in git)."""
    if not browser():
        raise Stop("no Edge, Chrome or Chromium found for --shots")
    with Files(root) as base:
        for name, screens, _ in found:
            for s in screens:
                page = file_path(root, (root / DESIGN / name / f"{s}.html").resolve())
                for size, dims in SIZES.items():
                    for theme in THEMES:
                        out = f".fw/look/{name}/{s}-{size}-{theme}.png"
                        local(root, base, f"{page}?theme={theme}", SimpleNamespace(size=dims, cookie=None, out=out))
    print("pictures are in .fw/look/<direction>/<screen>-<phone|desktop>-<light|dark>.png: open each with Read")
