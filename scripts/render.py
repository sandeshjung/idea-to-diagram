#!/usr/bin/env python3
"""Check, export and share Mermaid diagrams.

Usage:
    python render.py flow.mmd --check                        # validate only; prints errors to fix
    python render.py flow.mmd states.mmd --title "Coffee shop" --out out/diagram.html
    python render.py flow.mmd --export png,pdf               # also write image files (needs the renderer)
    python render.py design.md --offline                     # Markdown input; page works offline

What it produces:
  * An HTML page (always): every diagram with Print, Download PNG/SVG, Copy code and
    Edit online buttons. With --offline the Mermaid library is embedded so the page
    works without internet (downloaded once, then cached).
  * Image files (with --export): <name>.png / .svg / .pdf next to the HTML page.

--check and --export need the Mermaid renderer (Mermaid CLI, "mmdc"). It is found on PATH,
in $MMDC, in ~/.cache/idea-to-diagram/renderer/ (install there with scripts/setup_renderer.sh), or on PATH.
If it isn't available these steps exit with code 3 and say so, and the HTML page is still written.

Exit codes: 0 ok · 1 a diagram has errors · 2 bad input · 3 renderer not available.
Titles come from a first-line comment `%% title: My title`, the Markdown heading above a
```mermaid block, or the file name. Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import webbrowser
import zlib
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
# Pinned to the Mermaid version bundled with the pinned Mermaid CLI in setup_renderer.sh, so the page
# and the exported images draw diagrams the same way. Bump both together, then re-run the examples.
MERMAID_VERSION = "12.4.0"
MERMAID_ESM = f"https://cdn.jsdelivr.net/npm/mermaid@{MERMAID_VERSION}/dist/mermaid.esm.min.mjs"
MERMAID_UMD = f"https://cdn.jsdelivr.net/npm/mermaid@{MERMAID_VERSION}/dist/mermaid.min.js"


def data_home() -> Path:
    """Where the renderer and caches live. Outside the skill folder, so plugin updates don't wipe them."""
    if os.environ.get("IDEA_TO_DIAGRAM_HOME"):
        return Path(os.environ["IDEA_TO_DIAGRAM_HOME"]).expanduser()
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "idea-to-diagram"
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "idea-to-diagram"


DATA_HOME = data_home()
CACHE_DIR = DATA_HOME / "cache"
# Renderer installs, newest location first. <skill>/.renderer is where versions before 0.2 put it.
RENDERER_DIRS = [DATA_HOME / "renderer", SKILL_DIR / ".renderer"]
FENCE_RE = re.compile(r"```mermaid[ \t]*\n(.*?)```", re.DOTALL)
TITLE_COMMENT_RE = re.compile(r"^\s*%%\s*title\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
THEMES = ("mono", "default", "neutral", "dark", "forest", "base")
FRONTMATTER_RE = re.compile(r"\A\s*---\s*\n(.*?)\n---\s*\n", re.DOTALL)

# House style: one monochrome look for every diagram type, so a set of diagrams reads as one family.
_G = ["#FFFFFF", "#F2F2F2", "#E6E6E6", "#D9D9D9"]
MONO_VARS = {
    "background": "#FFFFFF", "textColor": "#111111", "lineColor": "#111111", "titleColor": "#111111",
    "primaryColor": "#FFFFFF", "primaryTextColor": "#111111", "primaryBorderColor": "#111111",
    "secondaryColor": "#F2F2F2", "secondaryTextColor": "#111111", "secondaryBorderColor": "#111111",
    "tertiaryColor": "#F7F7F7", "tertiaryTextColor": "#111111", "tertiaryBorderColor": "#666666",
    "mainBkg": "#FFFFFF", "nodeBorder": "#111111", "nodeTextColor": "#111111",
    "clusterBkg": "#F7F7F7", "clusterBorder": "#888888", "edgeLabelBackground": "#FFFFFF",
    "noteBkgColor": "#F2F2F2", "noteBorderColor": "#666666", "noteTextColor": "#111111",
    "actorBkg": "#FFFFFF", "actorBorder": "#111111", "actorTextColor": "#111111", "actorLineColor": "#888888",
    "signalColor": "#111111", "signalTextColor": "#111111", "labelBoxBkgColor": "#F2F2F2",
    "labelBoxBorderColor": "#111111", "labelTextColor": "#111111", "loopTextColor": "#111111",
    "activationBkgColor": "#E6E6E6", "activationBorderColor": "#111111", "sequenceNumberColor": "#FFFFFF",
    "sectionBkgColor": "#F7F7F7", "altSectionBkgColor": "#FFFFFF", "sectionBkgColor2": "#EFEFEF",
    "taskBkgColor": "#D9D9D9", "taskBorderColor": "#111111", "taskTextColor": "#111111",
    "taskTextOutsideColor": "#111111", "taskTextLightColor": "#111111", "taskTextDarkColor": "#111111",
    "activeTaskBkgColor": "#BFBFBF", "activeTaskBorderColor": "#111111",
    "doneTaskBkgColor": "#F2F2F2", "doneTaskBorderColor": "#999999",
    "critBkgColor": "#333333", "critBorderColor": "#111111", "todayLineColor": "#111111", "gridColor": "#DDDDDD",
    "pie1": "#111111", "pie2": "#555555", "pie3": "#888888", "pie4": "#AAAAAA", "pie5": "#CCCCCC", "pie6": "#E6E6E6",
    "pieStrokeColor": "#FFFFFF", "pieOuterStrokeColor": "#111111", "pieTitleTextColor": "#111111",
    "pieSectionTextColor": "#FFFFFF", "pieLegendTextColor": "#111111",
    "attributeBackgroundColorOdd": "#FFFFFF", "attributeBackgroundColorEven": "#F7F7F7",
    **{f"cScale{i}": _G[i % 4] for i in range(12)},
    **{f"cScaleLabel{i}": "#111111" for i in range(12)},
    **{f"cScalePeer{i}": "#111111" for i in range(12)},
    **{f"fillType{i}": _G[i % 4] for i in range(8)},
}
# Standard box styles. Use them by name (A:::key); render.py adds the definitions automatically.
HOUSE_CLASSES = {
    "term":  "fill:#111111,stroke:#111111,color:#FFFFFF",                       # start / end
    "key":   "fill:#E6E6E6,stroke:#111111,stroke-width:2px,color:#111111",      # key result, output, loss
    "param": "fill:#F2F2F2,stroke:#111111,color:#111111",                       # learnable parameter / input data
    "warn":  "fill:#FFFFFF,stroke:#111111,stroke-width:2px,stroke-dasharray:6 3,color:#111111",  # watch out
    "muted": "fill:#F7F7F7,stroke:#999999,color:#444444",                       # external / optional
}


def theme_config(theme: str) -> dict:
    if theme == "mono":
        return {"theme": "base", "themeVariables": MONO_VARS,
                "flowchart": {"curve": "basis", "padding": 12},
                "sequence": {"mirrorActors": False}}
    return {"theme": theme}


def _first_statement(code: str) -> str:
    body = FRONTMATTER_RE.sub("", code, count=1)
    for line in body.splitlines():
        t = line.strip()
        if t and not t.startswith("%%"):
            return t
    return ""


def readability_warnings(code: str) -> list[str]:
    """Cheap checks for diagrams that will render but be hard to read as an image."""
    head = (_first_statement(code).split() or [""])[0]
    body = re.sub(r'"[^"]*"', '""', FRONTMATTER_RE.sub("", code, count=1))  # ignore label text
    warns = []
    if head in {"flowchart", "graph"}:
        ids = set(re.findall(r"(?:^|[\s>|-])([A-Za-z_][\w]*)\s*(?:\[|\(|\{|>)", body, re.M))
        ids -= {"subgraph", "end", "direction", "classDef", "class", "style", "linkStyle"}
        if len(ids) > 22:
            warns.append(f"{len(ids)} boxes: too many to read in one image. Split it into an overview "
                         "(one box per phase) plus one diagram per phase, about 8-15 boxes each.")
    if head == "gantt":
        dates = sorted(re.findall(r"\b(20\d\d-\d\d-\d\d)\b", body))
        if "tickInterval" not in body and len(dates) >= 2:
            from datetime import date
            span = (date.fromisoformat(dates[-1]) - date.fromisoformat(dates[0])).days
            if span > 45:
                warns.append(f"Gantt spans about {span} days with no tickInterval: axis labels will overlap. "
                             "Add 'tickInterval 1month' and 'axisFormat %b %Y'.")
    return warns


def add_house_classes(code: str) -> str:
    """Append classDef lines for house class names a flowchart/state diagram uses but doesn't define."""
    head = _first_statement(code).split()[0] if _first_statement(code) else ""
    if head not in {"flowchart", "graph", "stateDiagram-v2", "stateDiagram"}:
        return code
    extra = []
    for name, style in HOUSE_CLASSES.items():
        used = re.search(rf":::{name}\b", code) or re.search(rf"^\s*class\s+\S+\s+{name}\s*;?\s*$", code, re.M)
        defined = re.search(rf"^\s*classDef\s+{name}\b", code, re.M)
        if used and not defined:
            extra.append(f"    classDef {name} {style}")
    return code + ("\n" + "\n".join(extra) if extra else "")


SYSTEM_BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


# ---------- loading ----------

def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "diagram"


def pretty_name(path: Path) -> str:
    name = re.sub(r"^\d+[-_ ]*", "", path.stem)
    return name.replace("-", " ").replace("_", " ").strip().capitalize() or "Diagram"


def load_diagrams(paths: list[Path]) -> list[dict]:
    diagrams = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if path.suffix.lower() in {".md", ".markdown"}:
            for i, match in enumerate(FENCE_RE.finditer(text), start=1):
                headings = re.findall(r"^#{1,6}\s+(.+)$", text[: match.start()], re.MULTILINE)
                title = headings[-1].strip() if headings else f"{pretty_name(path)} {i}"
                diagrams.append({"title": title, "code": match.group(1).strip(), "source": f"{path} (block {i})"})
        else:
            code = text.strip()
            m = TITLE_COMMENT_RE.search(code)
            diagrams.append({"title": m.group(1).strip() if m else pretty_name(path), "code": code, "source": str(path)})
    for d in diagrams:
        fm = FRONTMATTER_RE.match(d["code"])
        t = re.search(r"^title:\s*(.+)$", fm.group(1), re.M) if fm else None
        if t:
            d["title"] = t.group(1).strip().strip('"\'')
        # A diagram that sets its own look (person asked for colours) is left alone: no house theme leaks in.
        d["own_style"] = bool((fm and re.search(r"^config:", fm.group(1), re.M)) or "%%{init" in d["code"])
        d["code"] = add_house_classes(d["code"])
    seen: dict[str, int] = {}
    for d in diagrams:  # unique file names for exports
        base = slugify(d["title"])
        seen[base] = seen.get(base, 0) + 1
        d["slug"] = base if seen[base] == 1 else f"{base}-{seen[base]}"
    return diagrams


# ---------- renderer (Mermaid CLI) ----------

def find_mmdc() -> str | None:
    # The skill's own pinned install comes before any mmdc on PATH, which may be another version.
    candidates = [os.environ.get("MMDC")]
    candidates += [str(d / "node_modules" / ".bin" / "mmdc") for d in RENDERER_DIRS]
    candidates.append(shutil.which("mmdc"))
    for c in candidates:
        if c and Path(c).exists():
            return c
    return None


def _clean_error(text: str) -> str:
    lines = [l for l in text.strip().splitlines() if l.strip()]
    keep = [l for l in lines if not re.search(r"^\s*at |\(https?://|\.m?js:\d+", l)]
    return "\n".join(keep[:8]) or "unknown error"


class Renderer:
    def __init__(self, mmdc: str, theme: str, scale: int):
        self.mmdc, self.theme, self.scale = mmdc, theme, scale
        self.puppeteer_cfg: str | None = None
        self.own_style = False

    def _run(self, src: Path, out: Path, extra: list[str]) -> subprocess.CompletedProcess:
        cfg = Path(src).with_name("mermaid-config.json")
        cfg.write_text(json.dumps(theme_config("default" if self.own_style else self.theme)))
        cmd = [self.mmdc, "-q", "-i", str(src), "-o", str(out), "-c", str(cfg), "-b", "white"] + extra
        if self.puppeteer_cfg:
            cmd += ["-p", self.puppeteer_cfg]
        env = os.environ.copy()
        base = Path(self.mmdc).resolve().parent.parent.parent  # <renderer>/node_modules/.bin/mmdc
        local_node = base / "node" / "bin"
        if local_node.is_dir():  # Node.js installed by setup_renderer.sh --with-node
            env["PATH"] = str(local_node) + os.pathsep + env.get("PATH", "")
        browsers = base / "browsers"
        if browsers.is_dir() and "PUPPETEER_CACHE_DIR" not in env:  # browser downloaded by setup_renderer.sh
            env["PUPPETEER_CACHE_DIR"] = str(browsers)
        return subprocess.run(cmd, capture_output=True, text=True, timeout=180, env=env)

    def render(self, code: str, out: Path, own_style: bool = False) -> str | None:
        """Render code to out (.svg/.png/.pdf). Returns None on success, else an error message."""
        self.own_style = own_style
        extra = ["-s", str(self.scale)] if out.suffix == ".png" else []
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "d.mmd"
            src.write_text(code, encoding="utf-8")
            r = self._run(src, out, extra)
            msg = (r.stderr or "") + (r.stdout or "")
            if r.returncode != 0 and not self.puppeteer_cfg and re.search(r"Could not find (Chrome|browser)|Failed to launch", msg, re.I):
                browser = next((b for b in SYSTEM_BROWSERS if Path(b).exists()), None)
                if browser:  # bundled browser missing: retry with the system one
                    cfg = Path(tempfile.gettempdir()) / "idea-to-diagram-puppeteer.json"
                    cfg.write_text(json.dumps({"executablePath": browser, "args": ["--no-sandbox"]}))
                    self.puppeteer_cfg = str(cfg)
                    r = self._run(src, out, extra)
                    msg = (r.stderr or "") + (r.stdout or "")
            if r.returncode == 0 and out.exists():
                return None
            if re.search(r"Could not find (Chrome|browser)|Failed to launch", msg, re.I):
                raise RendererUnavailable("Mermaid CLI is installed but no browser could be launched.\n" + _clean_error(msg))
            return _clean_error(msg)


class RendererUnavailable(Exception):
    pass


# ---------- HTML page ----------

def mermaid_live_url(code: str, theme: str = "mono") -> str:
    state = {"code": code, "mermaid": json.dumps(theme_config(theme), indent=2), "autoSync": True, "updateDiagram": True}
    packed = zlib.compress(json.dumps(state).encode("utf-8"), 9)
    return "https://mermaid.live/edit#pako:" + base64.urlsafe_b64encode(packed).decode("ascii").rstrip("=")


def mermaid_library_inline() -> str | None:
    cached = CACHE_DIR / f"mermaid-{MERMAID_VERSION}.min.js"
    if not cached.exists():
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(MERMAID_UMD, timeout=60) as resp:
                cached.write_bytes(resp.read())
        except Exception as e:  # noqa: BLE001
            print(f"note: --offline skipped, could not download Mermaid library ({e}); page will load it online",
                  file=sys.stderr)
            return None
    return cached.read_text(encoding="utf-8").replace("</script", "<\\/script")


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root { --ink:#1f2328; --muted:#59636e; --line:#d1d9e0; --bg:#f6f8fa; --accent:#0969da; }
  * { box-sizing: border-box; }
  body { margin:0; font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; color:var(--ink); background:var(--bg); }
  header { padding:28px 24px 8px; max-width:1100px; margin:0 auto; display:flex; gap:16px; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; }
  h1 { margin:0; font-size:24px; }
  header p { margin:4px 0 0; color:var(--muted); }
  main { max-width:1100px; margin:0 auto; padding:16px 24px 48px; display:grid; gap:24px; }
  section { background:#fff; border:1px solid var(--line); border-radius:10px; overflow:hidden; }
  .bar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; justify-content:space-between; padding:12px 16px; border-bottom:1px solid var(--line); }
  h2 { margin:0; font-size:16px; }
  .actions { display:flex; flex-wrap:wrap; gap:6px; }
  button, a.btn { font:inherit; font-size:13px; padding:5px 10px; border:1px solid var(--line); border-radius:6px; background:#fff; color:var(--ink); cursor:pointer; text-decoration:none; }
  button:hover, a.btn:hover { border-color:var(--accent); color:var(--accent); }
  button:disabled { opacity:.45; cursor:not-allowed; }
  .canvas { padding:20px; overflow:auto; text-align:center; }
  .canvas svg { max-width:100%; height:auto; }
  .error { color:#b42318; background:#fef3f2; border:1px solid #fecdca; border-radius:6px; padding:12px; text-align:left; white-space:pre-wrap; font:13px ui-monospace,Menlo,monospace; }
  details { border-top:1px solid var(--line); }
  summary { padding:10px 16px; cursor:pointer; color:var(--muted); font-size:13px; }
  pre { margin:0; padding:12px 16px 16px; overflow:auto; font:13px/1.45 ui-monospace,Menlo,monospace; background:#fafbfc; }
  footer { max-width:1100px; margin:0 auto; color:var(--muted); font-size:12px; padding:0 24px 28px; }
  @media print {
    @page { margin: 12mm; }
    body { background:#fff; }
    header p, .actions, details, footer, .no-print { display:none !important; }
    main { padding:0; gap:0; }
    section { border:none; border-radius:0; page-break-after:always; break-after:page; }
    section.skip-print { display:none; }
    .bar { border:none; padding:0 0 8px; }
    .canvas { padding:0; overflow:visible; }
    .canvas svg { max-width:100% !important; max-height:85vh; }
  }
</style>
</head>
<body>
<header>
  <div><h1>__TITLE__</h1>
  <p>__COUNT__ &middot; Print, download as PNG or SVG, or open in the free online editor to change it.</p></div>
  <button class="no-print" id="print-all">Print all</button>
</header>
<main id="diagrams"></main>
<footer>
  <strong>Edit visually:</strong> copy the code, then in <a href="https://app.diagrams.net" target="_blank" rel="noopener">draw.io</a>
  use Arrange &rsaquo; Insert &rsaquo; Advanced &rsaquo; Mermaid, or in <a href="https://excalidraw.com" target="_blank" rel="noopener">Excalidraw</a>
  use More tools &rsaquo; Mermaid to Excalidraw. Made with Mermaid__OFFLINE_NOTE__
</footer>
<script type="application/json" id="data">__DATA__</script>
__LIB__
<script type="module">
const mermaid = __MERMAID_REF__;
const init = cfg => mermaid.initialize({ ...cfg, startOnLoad:false, securityLevel:"strict", htmlLabels:false,
                     flowchart:{ ...(cfg.flowchart || {}), htmlLabels:false, useMaxWidth:true } });
const diagrams = JSON.parse(document.getElementById("data").textContent);
const main = document.getElementById("diagrams");
const save = (blob, name) => { const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
document.getElementById("print-all").onclick = () => { document.querySelectorAll("section").forEach(s => s.classList.remove("skip-print")); window.print(); };

for (const [i, d] of diagrams.entries()) {
  const sec = document.createElement("section");
  sec.innerHTML = `<div class="bar"><h2></h2><div class="actions">
      <button data-a="print">Print</button><button data-a="png">Download PNG</button><button data-a="svg">Download SVG</button>
      <button data-a="copy">Copy code</button><a class="btn" target="_blank" rel="noopener">Edit online</a></div></div>
    <div class="canvas">Drawing…</div><details><summary>Mermaid code</summary><pre></pre></details>`;
  sec.querySelector("h2").textContent = d.title;
  sec.querySelector("pre").textContent = d.code;
  sec.querySelector("a.btn").href = d.live;
  main.appendChild(sec);
  const canvas = sec.querySelector(".canvas");
  try {
    init(d.cfg);
    const { svg } = await mermaid.render("mmd" + i, d.code);
    canvas.innerHTML = svg;
  } catch (err) {
    canvas.innerHTML = "";
    const box = document.createElement("div"); box.className = "error";
    box.textContent = "This diagram has a syntax error and could not be drawn.\\n\\n" + (err && err.message ? err.message : err)
      + "\\n\\nTip: open it with 'Edit online' to see exactly where the problem is.";
    canvas.appendChild(box);
    sec.querySelectorAll('button[data-a="png"],button[data-a="svg"],button[data-a="print"]').forEach(b => b.disabled = true);
  }
  sec.querySelector(".actions").addEventListener("click", async e => {
    const a = e.target.dataset.a; if (!a) return;
    if (a === "copy") { await navigator.clipboard.writeText(d.code); e.target.textContent = "Copied!"; setTimeout(() => e.target.textContent = "Copy code", 1200); return; }
    if (a === "print") { document.querySelectorAll("section").forEach(s => s.classList.toggle("skip-print", s !== sec)); window.print(); return; }
    const svgEl = canvas.querySelector("svg"); if (!svgEl) return;
    const xml = new XMLSerializer().serializeToString(svgEl);
    if (a === "svg") { save(new Blob([xml], { type:"image/svg+xml" }), d.slug + ".svg"); return; }
    const box = svgEl.getBoundingClientRect(), scale = 3;
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas");
      c.width = Math.ceil(box.width * scale); c.height = Math.ceil(box.height * scale);
      const ctx = c.getContext("2d"); ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, c.width, c.height);
      ctx.drawImage(img, 0, 0, c.width, c.height);
      try { c.toBlob(b => save(b, d.slug + ".png"), "image/png"); }
      catch { alert("PNG export isn't available for this diagram in this browser. Use Download SVG or Print instead."); }
    };
    img.onerror = () => alert("PNG export failed. Use Download SVG or Print instead.");
    img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(xml);
  });
}
</script>
</body>
</html>
"""


def build_page(diagrams: list[dict], title: str, theme: str, offline: bool) -> str:
    payload = []
    for d in diagrams:
        t = "default" if d["own_style"] else theme
        payload.append({"title": d["title"], "slug": d["slug"], "code": d["code"],
                        "cfg": theme_config(t), "live": mermaid_live_url(d["code"], t)})
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    lib_js = mermaid_library_inline() if offline else None
    if lib_js:
        lib, ref, note = f"<script>{lib_js}</script>", "window.mermaid", ". Works offline."
    else:
        lib, ref, note = "", f'(await import("{MERMAID_ESM}")).default', ". Needs an internet connection to draw."
    count = f"{len(diagrams)} diagram" + ("" if len(diagrams) == 1 else "s")
    return (PAGE.replace("__TITLE__", html.escape(title)).replace("__COUNT__", count)
                .replace("__OFFLINE_NOTE__", note)
                .replace("__MERMAID_REF__", ref).replace("__DATA__", data).replace("__LIB__", lib))


# ---------- main ----------

def can_open_browser() -> tuple[bool, str]:
    """Only open a window on the person's own desktop, not on a remote or headless machine."""
    if os.environ.get("SSH_CONNECTION") or os.environ.get("SSH_TTY"):
        return False, "this is an SSH session, so the browser would open on the remote machine"
    if os.environ.get("CI"):
        return False, "running in CI"
    if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False, "no desktop display found"
    return True, ""


def open_in_browser(page: Path) -> None:
    ok, why = can_open_browser()
    if ok:
        try:
            ok = webbrowser.open(page.resolve().as_uri())
            why = "" if ok else "no browser found"
        except Exception as e:  # noqa: BLE001
            ok, why = False, str(e)
    print(f"Opened in browser: {page.resolve()}" if ok else f"note: not opened ({why}); open the View link above")


def main() -> int:
    ap = argparse.ArgumentParser(description="Check, export and share Mermaid diagrams.")
    ap.add_argument("inputs", nargs="+", type=Path, help=".mmd files, or .md files containing ```mermaid blocks")
    ap.add_argument("--title", help="Page title (default: first diagram's title)")
    ap.add_argument("--out", type=Path, help="HTML path (default: diagram.html next to the first input)")
    ap.add_argument("--check", action="store_true", help="Validate every diagram with the renderer; no files written")
    ap.add_argument("--export", default="", help="Comma list of image formats to write: png,svg,pdf")
    ap.add_argument("--theme", default="mono", choices=THEMES,
                    help="Theme when a diagram sets none. Default 'mono' is the house monochrome style; "
                         "use another only when the person asks for colours")
    ap.add_argument("--scale", type=int, default=3, help="PNG scale factor (default 3, sharp enough to print)")
    ap.add_argument("--offline", action="store_true", help="Embed the Mermaid library so the page works without internet")
    ap.add_argument("--open", action="store_true",
                    help="Open the finished page in the default browser (skipped over SSH, in CI or with no display)")
    args = ap.parse_args()

    missing = [str(p) for p in args.inputs if not p.is_file()]
    if missing:
        print("error: file not found: " + ", ".join(missing), file=sys.stderr)
        return 2
    diagrams = load_diagrams(args.inputs)
    if not diagrams:
        print("error: no Mermaid diagrams found in the inputs", file=sys.stderr)
        return 2
    formats = [f.strip().lower() for f in args.export.split(",") if f.strip()]
    bad = [f for f in formats if f not in {"png", "svg", "pdf"}]
    if bad:
        print(f"error: unknown export format(s): {', '.join(bad)} (use png, svg, pdf)", file=sys.stderr)
        return 2

    renderer = None
    if args.check or formats:
        mmdc = find_mmdc()
        if not mmdc:
            print("RENDERER_UNAVAILABLE: Mermaid CLI (mmdc) not found. Install it with:\n"
                  f"  bash {SKILL_DIR / 'scripts' / 'setup_renderer.sh'}\n"
                  "(about 450 MB the first time, plus a browser if Chrome/Edge is missing). No Node.js? Add --with-node to install a private copy in the skill folder.", file=sys.stderr)
            if args.check:
                return 3
        else:
            renderer = Renderer(mmdc, args.theme, args.scale)

    try:
        if args.check:
            errors = 0
            with tempfile.TemporaryDirectory() as tmp:
                for d in diagrams:
                    err = renderer.render(d["code"], Path(tmp) / f"{d['slug']}.svg", d["own_style"])
                    if err:
                        errors += 1
                        print(f"ERROR in '{d['title']}' [{d['source']}]:\n{err}\n", file=sys.stderr)
                    else:
                        print(f"ok: {d['title']}")
                    for w in readability_warnings(d["code"]):
                        print(f"  warning: {w}")
            if errors:
                print(f"{errors} diagram(s) failed. Fix them and run --check again.", file=sys.stderr)
                return 1
            return 0

        out = args.out or args.inputs[0].with_name("diagram.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_page(diagrams, args.title or diagrams[0]["title"], args.theme, args.offline), encoding="utf-8")
        print(f"Wrote {out.resolve()}")

        status = 0
        if formats and renderer:
            for d in diagrams:
                for fmt in formats:
                    target = out.parent / f"{d['slug']}.{fmt}"
                    err = renderer.render(d["code"], target, d["own_style"])
                    if err:
                        status = 1
                        print(f"ERROR exporting '{d['title']}' to {fmt}:\n{err}\n", file=sys.stderr)
                    else:
                        print(f"Wrote {target.resolve()}")
        elif formats:
            status = 3
        print(f"View: {out.resolve().as_uri()}")
        if args.open:
            open_in_browser(out)
        return status
    except RendererUnavailable as e:
        print(f"RENDERER_UNAVAILABLE: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
