#!/usr/bin/env python3
"""Build the script-free edition from the full skill, and optionally publish it to the `lite` branch.

Anthropic's plugin directory accepts no scripts from unverified publishers, so lite/ holds only
Markdown, JSON and images. This script regenerates the parts of lite/ that come from the full
version (SKILL.md with its checking and delivery steps swapped, reference files, the page
template, the theme JSON, licence and icon), so the two editions stay in step. Only
lite/README.md is written by hand.

The edition is built into build/lite/ (not tracked on main, so the full skill never contains a
second SKILL.md) and published as the root of the `lite` branch, which is what gets submitted to
the directory. lite/README.md lives in tools/lite-README.md.

  python3 tools/build_lite.py              build into build/lite/
  python3 tools/build_lite.py --publish    build, then commit and push it to the lite branch
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LITE = ROOT / "build" / "lite"
SKILL = LITE / "skills" / "idea-to-diagram"

spec = importlib.util.spec_from_file_location("render", ROOT / "scripts" / "render.py")
render = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render)

# (file, old, new): each old text must exist, so a change in the full version can't slip past silently.
REPLACE = [
    ("styling.md", "that `render.py` applies automatically, plus the standard box styles in `layouts.md`.",
     "that the page template applies automatically, plus the standard box styles in `layouts.md`."),
    ("styling.md", "`render.py` sees the block and skips the house theme for that diagram,",
     "The page template sees the block and skips the house theme for that diagram,"),
    ("styling.md", "To give a whole set of diagrams one built-in theme instead of the house theme, use `render.py --theme forest` (or `default`, `neutral`, `dark`). It applies to diagrams without their own config block.",
     "To give a whole set of diagrams one built-in theme instead of the house theme, give each of them the same `config:` block with `theme: forest` (or `default`, `neutral`, `dark`)."),
    ("styling.md", "- Run `render.py --check`.", "- Run the check in SKILL.md step 5."),
    ("mermaid-syntax.md", "(render.py adds the definitions; see `layouts.md`)",
     "(add the house `classDef` lines from `layouts.md` for the styles you use)"),
    ("layouts.md", "The look (monochrome colours, solid arrows, fonts) comes from the house theme in `render.py` automatically. Don't add colours or `classDef`s unless the person asks for colours. Instead, use the five standard box styles by name, and `render.py` adds their definitions:",
     "The look (monochrome colours, solid arrows, fonts) comes from the house theme, which the page template and `assets/mermaid-mono.json` apply. Don't add colours unless the person asks for them. Use the five standard box styles by name, and end each flowchart or state diagram with the `classDef` lines (below) for the styles it uses, so image exports match the page:"),
    ("layouts.md", "**No `render.py` available (chat only)?** Then nothing applies the house theme for you.",
     "**Chat only, with no page?** Then nothing applies the house theme for you."),
    ("layouts.md", "`render.py --check` warns when a flowchart has more than about 22 boxes.",
     "Split any flowchart with more than about 22 boxes."),
    ("layouts.md", "`render.py --check` warns if they're missing.", "Always set them."),
]

LITE_STEPS_5_6 = """### 5. Check and fix before anyone sees it
A diagram that shows an error instead of a picture is the worst outcome, and it happens easily with Mermaid's picky syntax. So verify every diagram by actually rendering it, and fix it yourself if it breaks. This edition ships no scripts: you build the page from a template and check it with a browser the person already has.

If you can write files and run commands:
1. Save each diagram as a `.mmd` file in a folder named after the idea (e.g. `coffee-shop-orders/1-order-flow.mmd`).
2. Build the page. Copy the template out of `references/page-template.md` (it explains the format):
   ```bash
   sed -n '/^<!DOCTYPE html>/,/^<\\/html>/p' <skill-dir>/references/page-template.md > <folder>/diagram.html
   ```
   Then replace the line `<!-- DIAGRAMS GO HERE -->` with one `<script type="text/plain" class="diagram" data-title="…">` block per diagram, holding that `.mmd` file's contents unchanged.
3. Check it with a headless browser, if Chrome, Chromium or Edge is installed. On macOS:
   ```bash
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu \\
       --virtual-time-budget=15000 --dump-dom "file://<absolute-folder>/diagram.html" > "${TMPDIR:-/tmp}/diagram-check.html"
   grep -o 'data-status="[^"]*"' "${TMPDIR:-/tmp}/diagram-check.html"
   ```
   On Linux use `google-chrome` or `chromium`, on Windows `msedge` or `chrome`, with the same flags.
   - **`data-status="ok"`:** every diagram draws.
   - **`data-status="errors:N"`:** show the messages with `sed -n '/<div class="error">/,/<\\/div>/p' "${TMPDIR:-/tmp}/diagram-check.html"`. Each gives the parser's message and the position of the problem. Fix the `.mmd` file and its block in the page (`references/mermaid-syntax.md` lists the usual causes: an unquoted bracket, a bare `end`, a colon in a timeline, a missing `end` for `alt`), and check again. Try up to 3 rounds. If a construct still won't parse, simplify it, because a simpler diagram that renders beats a clever one that doesn't.
   - **No `data-status` at all:** the page didn't finish drawing, usually because there's no internet connection (it loads Mermaid from cdn.jsdelivr.net). Use the next option or the checklist.
   - **If Mermaid CLI (`mmdc`) is already installed**, it checks too: `mmdc -i <file>.mmd -o "${TMPDIR:-/tmp}/check.svg" -c <skill-dir>/assets/mermaid-mono.json` (leave out `-c` for a diagram with its own `config:` block). A non-zero exit prints the parse error.
4. **Readability:** nothing warns you automatically in this edition, so check it yourself: split any flowchart with more than about 22 boxes, and give every Gantt chart a `tickInterval` that fits its span (`references/layouts.md` §5 and §6).
5. **No browser and no `mmdc`:** go through the pre-flight checklist at the end of `references/mermaid-syntax.md` by hand. Tell the person the diagrams weren't machine-checked, and that a red box on the page means a diagram needs fixing: they can paste its message back to you.

Don't install anything to run these checks. If the person wants image files made automatically, mention that Mermaid CLI does it and point them to its own install instructions at https://github.com/mermaid-js/mermaid-cli.

In a chat without tools, run the pre-flight checklist by hand before replying.

### 6. Deliver something people can use straight away
Most people want a picture they can print, paste into slides or send on WhatsApp, not code. Make that the easy path.

**With files and commands:**
- **`diagram.html`** (built in step 5): every diagram with **Print**, **Download PNG/SVG**, **Copy code** and **Edit online** buttons, plus how to open it in draw.io or Excalidraw for drag-and-drop editing. It needs an internet connection to draw.
- **Open it for them** when you're running on their own computer: `open <folder>/diagram.html` on macOS, `xdg-open` on Linux, `start "" "<path>"` on Windows. Don't over SSH, in CI or with no display; give the full path as a `file://` link instead. After small fixes, don't open a second tab: tell them to refresh.
- **Image files:** if `mmdc` is installed, write them next to the page: `mmdc -i <file>.mmd -o <file>.png -s 3 -b white -c <skill-dir>/assets/mermaid-mono.json`. Add a `.pdf` when they mention printing, documents or sending it to someone, and `.svg` for designers or posters. Without `mmdc`, the page's **Download PNG** button saves a sharp (3×) PNG in one click, so tell them that.
- The house monochrome theme already prints well in black and white.

Then tell the person what they got, starting with what they can see now: "It's open in your browser. Use Print, or Download PNG to share it." Give the full path once, for the folder.

**In a chat without files:** put each diagram in a ```` ```mermaid ```` block. Claude.ai, GitHub, Notion, Obsidian and many editors draw it automatically. Tell them they can paste the code into https://mermaid.live to download PNG/SVG, or into draw.io (Arrange › Insert › Advanced › Mermaid) to edit it by dragging boxes.

Either way, also show the Mermaid code in the reply (unless it's long and files were saved), so people can copy it.

"""

SKILL_REPLACE = [
    ("Gantt or timeline diagrams with printable PNG/PDF, and researches",
     "Gantt or timeline diagrams on a printable page, and researches"),
    ("check and deliver as in diagram mode (steps 5–6).", "check and deliver as in diagram mode (steps 5–6)."),
    ("`render.py` applies it automatically, so **write no colours, themes or `classDef`s yourself**. To mark meaning, use the five standard box styles by name (`:::term`, `:::key`, `:::param`, `:::warn`, `:::muted`; see `references/layouts.md`), and `render.py` adds their definitions.",
     "The page template applies it automatically, so **write no colours or themes yourself**. To mark meaning, use the five standard box styles by name (`:::term`, `:::key`, `:::param`, `:::warn`, `:::muted`; see `references/layouts.md`), and end each flowchart or state diagram with the house `classDef` lines for the styles it uses (listed in `references/layouts.md`), so image exports match the page."),
    ("`render.py` then leaves that diagram's look alone", "The page then leaves that diagram's look alone"),
    ("`.mmd` files, `render.py --check` until clean, then the page and exports.",
     "`.mmd` files and the page, checked until clean, then any image exports."),
    ("re-run `--check`, re-render the page and exports,", "check again, update the page and any image exports,"),
]

PAGE_INTRO = """# Page template

The page that shows the diagrams, with Print, Download PNG, Download SVG, Copy code and Edit online
buttons. It applies the house theme and the house box styles by itself, and it loads Mermaid
{version} from cdn.jsdelivr.net, so it needs an internet connection to draw.

How to use it (SKILL.md step 6 has the commands):

1. Copy the HTML below, from `<!DOCTYPE html>` to `</html>`, into `diagram.html` in the output folder.
2. Replace the line `<!-- DIAGRAMS GO HERE -->` with one block per diagram:

   ```html
   <script type="text/plain" class="diagram" data-title="Order process">
   ---
   title: "How to order: cake shop"
   ---
   flowchart TD
       a["Customer orders"] --> b{{"Paid?"}}
   </script>
   ```

   Paste the Mermaid code exactly as written: no HTML escaping, `<br/>` stays as it is. The only
   text a diagram must not contain is `</script`. Add `data-page="Page heading"` to the first block
   to give the page its own heading; otherwise the first diagram's title is used.
3. Don't change anything else.

When the page has finished drawing, `<body>` gets `data-status="ok"` or `data-status="errors:N"`, and
each broken diagram shows a red error box with Mermaid's message.

```html
{html}
```
"""

PAGE_JS = r"""
<script type="module">
const mermaid = (await import("__ESM__")).default;
const MONO = __MONO__;
const HOUSE = __HOUSE__;
const init = cfg => mermaid.initialize({ ...cfg, startOnLoad:false, securityLevel:"strict", htmlLabels:false,
                     flowchart:{ ...(cfg.flowchart || {}), htmlLabels:false, useMaxWidth:true } });
const save = (blob, name) => { const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
const slugify = s => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "diagram";
const b64 = s => btoa(String.fromCharCode(...new TextEncoder().encode(s)));

function prepare(raw) {
  const code = raw.replace(/^\s*\n/, "").replace(/\s+$/, "");
  const fm = code.match(/^---\n([\s\S]*?)\n---/);
  const own = Boolean(fm && /^config:/m.test(fm[1])) || code.includes("%%{init");
  const title = (fm && (fm[1].match(/^title:\s*"?(.*?)"?\s*$/m) || [])[1]) || "";
  if (own) return { code, own, title, cfg: { theme: "default" } };
  const body = code.replace(/^---\n[\s\S]*?\n---\n/, "");
  const first = body.split("\n").map(l => l.trim()).find(l => l && !l.startsWith("%%")) || "";
  let out = code;
  if (/^(flowchart|graph|stateDiagram)/.test(first)) {
    for (const [name, style] of Object.entries(HOUSE)) {
      const used = new RegExp(":::" + name + "\\b").test(code) || new RegExp("^\\s*class\\s+\\S+\\s+" + name + "\\s*;?\\s*$", "m").test(code);
      const defined = new RegExp("^\\s*classDef\\s+" + name + "\\b", "m").test(code);
      if (used && !defined) out += `\n    classDef ${name} ${style}`;
    }
  }
  return { code: out, own, title, cfg: MONO };
}

const blocks = [...document.querySelectorAll("script.diagram")];
const diagrams = blocks.map((b, i) => {
  const d = prepare(b.textContent);
  d.title = b.dataset.title || d.title || `Diagram ${i + 1}`;
  d.slug = slugify(d.title);
  d.live = "https://mermaid.live/edit#base64:" + b64(JSON.stringify({ code: d.code, mermaid: JSON.stringify(d.cfg), autoSync: true, updateDiagram: true }));
  return d;
});
const heading = (blocks[0] && blocks[0].dataset.page) || (diagrams[0] && diagrams[0].title) || "Diagrams";
document.title = heading;
document.querySelector("h1").textContent = heading;
document.getElementById("count").textContent = `${diagrams.length} diagram${diagrams.length === 1 ? "" : "s"}`;
const main = document.getElementById("diagrams");
document.getElementById("print-all").onclick = () => { document.querySelectorAll("section").forEach(s => s.classList.remove("skip-print")); window.print(); };

let errors = 0;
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
    errors++;
    canvas.innerHTML = "";
    const box = document.createElement("div"); box.className = "error";
    box.textContent = "This diagram has a syntax error and could not be drawn.\n\n" + (err && err.message ? err.message : err)
      + "\n\nTip: open it with 'Edit online' to see exactly where the problem is.";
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
document.body.dataset.status = errors ? `errors:${errors}` : "ok";
</script>
"""


def page_html() -> str:
    page = render.PAGE
    head, rest = page.split("<header>", 1)
    head = head.replace("<title>__TITLE__</title>", "<title>Diagrams</title>")
    header = ('<header>\n  <div><h1>Diagrams</h1>\n'
              '  <p><span id="count"></span> &middot; Print, download as PNG or SVG, or open in the free online editor to change it.</p></div>\n'
              '  <button class="no-print" id="print-all">Print all</button>\n</header>\n')
    footer = rest[rest.index("<main"):rest.index('<script type="application/json"')]
    footer = footer.replace("__OFFLINE_NOTE__", ". Needs an internet connection to draw.")
    js = (PAGE_JS.replace("__ESM__", render.MERMAID_ESM)
                 .replace("__MONO__", json.dumps(render.theme_config("mono")))
                 .replace("__HOUSE__", json.dumps(render.HOUSE_CLASSES)))
    html = head + header + footer + "<!-- DIAGRAMS GO HERE -->\n" + js.strip() + "\n</body>\n</html>"
    assert "__" not in html.replace("__proto__", ""), "unfilled placeholder in page template"
    return html


def lite_skill_md() -> str:
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    a, b = text.index("### 5. Check and fix"), text.index("### 7. Explain briefly")
    text = text[:a] + LITE_STEPS_5_6 + text[b:]
    for old, new in SKILL_REPLACE:
        assert old in text, f"SKILL.md: text to replace not found: {old[:60]}..."
        text = text.replace(old, new)
    leftover = [w for w in ("render.py", "setup_renderer", "--check", "--export") if w in text]
    assert not leftover, f"lite SKILL.md still mentions {leftover}"
    return text


def main() -> None:
    refs = SKILL / "references"
    refs.mkdir(parents=True, exist_ok=True)
    texts = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / "references").glob("*.md")}
    for name, old, new in REPLACE:
        assert old in texts[name], f"{name}: text to replace not found: {old[:60]}..."
        texts[name] = texts[name].replace(old, new)
    for name, text in texts.items():
        leftover = [w for w in ("render.py", "setup_renderer") if w in text]
        assert not leftover, f"{name} still mentions {leftover}"
        (refs / name).write_text(text, encoding="utf-8")
    (SKILL / "SKILL.md").write_text(lite_skill_md(), encoding="utf-8")
    (refs / "page-template.md").write_text(
        PAGE_INTRO.format(version=render.MERMAID_VERSION, html=page_html()), encoding="utf-8")

    assets = SKILL / "assets"
    assets.mkdir(exist_ok=True)
    (assets / "mermaid-mono.json").write_text(json.dumps(render.theme_config("mono"), indent=2) + "\n", encoding="utf-8")

    (LITE / ".claude-plugin").mkdir(exist_ok=True)
    shutil.copy(ROOT / ".claude-plugin" / "icon.png", LITE / ".claude-plugin" / "icon.png")
    shutil.copy(ROOT / "LICENSE", LITE / "LICENSE")
    full = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    lite = {k: v for k, v in full.items() if k != "skills"}
    lite["description"] = ("Turn a plain-language description into a diagram (flowchart, mind map, sequence, "
                           "state, ER, Gantt, timeline or system design) on a printable page with PNG and SVG download.")
    (LITE / ".claude-plugin" / "plugin.json").write_text(json.dumps(lite, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    shutil.copy(ROOT / "tools" / "lite-README.md", LITE / "README.md")
    print(f"Built {LITE.relative_to(ROOT)}/ from the full skill (Mermaid {render.MERMAID_VERSION}).")
    if "--publish" in sys.argv:
        publish()


def git(*args, cwd=ROOT, check=True):
    return subprocess.run(["git", *args], cwd=cwd, check=check, capture_output=True, text=True)


def publish() -> None:
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    with tempfile.TemporaryDirectory() as tmp:
        wt = Path(tmp) / "lite"
        git("fetch", "origin", "lite", check=False)
        if git("rev-parse", "--verify", "origin/lite", check=False).returncode == 0:
            git("worktree", "add", "-B", "lite", str(wt), "origin/lite")
        else:
            git("worktree", "add", "--orphan", "-b", "lite", str(wt))
        try:
            for item in wt.iterdir():
                if item.name != ".git":
                    shutil.rmtree(item) if item.is_dir() else item.unlink()
            shutil.copytree(LITE, wt, dirs_exist_ok=True)
            git("add", "-A", cwd=wt)
            if git("diff", "--cached", "--quiet", cwd=wt, check=False).returncode == 0:
                print("lite branch already up to date.")
                return
            git("commit", "-m", f"Lite edition built from main @ {head}", cwd=wt)
            git("push", "origin", "lite", cwd=wt)
            print(f"Published the lite branch from main @ {head}.")
        finally:
            git("worktree", "remove", "--force", str(wt), check=False)


if __name__ == "__main__":
    main()
