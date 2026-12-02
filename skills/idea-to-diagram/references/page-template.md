# Page template

The page that shows the diagrams, with Print, Download PNG, Download SVG, Copy code and Edit online
buttons. It applies the house theme and the house box styles by itself, and it loads Mermaid
12.4.0 from cdn.jsdelivr.net, so it needs an internet connection to draw.

How to use it (SKILL.md step 6 has the commands):

1. Copy the HTML below, from `<!DOCTYPE html>` to `</html>`, into `diagram.html` in the output folder.
2. Replace the line `<!-- DIAGRAMS GO HERE -->` with one block per diagram:

   ```html
   <script type="text/plain" class="diagram" data-title="Order process">
   ---
   title: "How to order: cake shop"
   ---
   flowchart TD
       a["Customer orders"] --> b{"Paid?"}
   </script>
   ```

   Paste the Mermaid code exactly as written: no HTML escaping, `<br/>` stays as it is. The only
   text a diagram must not contain is `</script`. Add `data-page="Page heading"` to the first block
   to give the page its own heading; otherwise the first diagram's title is used.
3. Don't change anything else.

When the page has finished drawing, `<body>` gets `data-status="ok"` or `data-status="errors:N"`, and
each broken diagram shows a red error box with Mermaid's message.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Diagrams</title>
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
  <div><h1>Diagrams</h1>
  <p><span id="count"></span> &middot; Print, download as PNG or SVG, or open in the free online editor to change it.</p></div>
  <button class="no-print" id="print-all">Print all</button>
</header>
<main id="diagrams"></main>
<footer>
  <strong>Edit visually:</strong> copy the code, then in <a href="https://app.diagrams.net" target="_blank" rel="noopener">draw.io</a>
  use Arrange &rsaquo; Insert &rsaquo; Advanced &rsaquo; Mermaid, or in <a href="https://excalidraw.com" target="_blank" rel="noopener">Excalidraw</a>
  use More tools &rsaquo; Mermaid to Excalidraw. Made with Mermaid. Needs an internet connection to draw.
</footer>
<!-- DIAGRAMS GO HERE -->
<script type="module">
const mermaid = (await import("https://cdn.jsdelivr.net/npm/mermaid@12.4.0/dist/mermaid.esm.min.mjs")).default;
const MONO = {"theme": "base", "themeVariables": {"background": "#FFFFFF", "textColor": "#111111", "lineColor": "#111111", "titleColor": "#111111", "primaryColor": "#FFFFFF", "primaryTextColor": "#111111", "primaryBorderColor": "#111111", "secondaryColor": "#F2F2F2", "secondaryTextColor": "#111111", "secondaryBorderColor": "#111111", "tertiaryColor": "#F7F7F7", "tertiaryTextColor": "#111111", "tertiaryBorderColor": "#666666", "mainBkg": "#FFFFFF", "nodeBorder": "#111111", "nodeTextColor": "#111111", "clusterBkg": "#F7F7F7", "clusterBorder": "#888888", "edgeLabelBackground": "#FFFFFF", "noteBkgColor": "#F2F2F2", "noteBorderColor": "#666666", "noteTextColor": "#111111", "actorBkg": "#FFFFFF", "actorBorder": "#111111", "actorTextColor": "#111111", "actorLineColor": "#888888", "signalColor": "#111111", "signalTextColor": "#111111", "labelBoxBkgColor": "#F2F2F2", "labelBoxBorderColor": "#111111", "labelTextColor": "#111111", "loopTextColor": "#111111", "activationBkgColor": "#E6E6E6", "activationBorderColor": "#111111", "sequenceNumberColor": "#FFFFFF", "sectionBkgColor": "#F7F7F7", "altSectionBkgColor": "#FFFFFF", "sectionBkgColor2": "#EFEFEF", "taskBkgColor": "#D9D9D9", "taskBorderColor": "#111111", "taskTextColor": "#111111", "taskTextOutsideColor": "#111111", "taskTextLightColor": "#111111", "taskTextDarkColor": "#111111", "activeTaskBkgColor": "#BFBFBF", "activeTaskBorderColor": "#111111", "doneTaskBkgColor": "#F2F2F2", "doneTaskBorderColor": "#999999", "critBkgColor": "#333333", "critBorderColor": "#111111", "todayLineColor": "#111111", "gridColor": "#DDDDDD", "pie1": "#111111", "pie2": "#555555", "pie3": "#888888", "pie4": "#AAAAAA", "pie5": "#CCCCCC", "pie6": "#E6E6E6", "pieStrokeColor": "#FFFFFF", "pieOuterStrokeColor": "#111111", "pieTitleTextColor": "#111111", "pieSectionTextColor": "#FFFFFF", "pieLegendTextColor": "#111111", "attributeBackgroundColorOdd": "#FFFFFF", "attributeBackgroundColorEven": "#F7F7F7", "cScale0": "#FFFFFF", "cScale1": "#F2F2F2", "cScale2": "#E6E6E6", "cScale3": "#D9D9D9", "cScale4": "#FFFFFF", "cScale5": "#F2F2F2", "cScale6": "#E6E6E6", "cScale7": "#D9D9D9", "cScale8": "#FFFFFF", "cScale9": "#F2F2F2", "cScale10": "#E6E6E6", "cScale11": "#D9D9D9", "cScaleLabel0": "#111111", "cScaleLabel1": "#111111", "cScaleLabel2": "#111111", "cScaleLabel3": "#111111", "cScaleLabel4": "#111111", "cScaleLabel5": "#111111", "cScaleLabel6": "#111111", "cScaleLabel7": "#111111", "cScaleLabel8": "#111111", "cScaleLabel9": "#111111", "cScaleLabel10": "#111111", "cScaleLabel11": "#111111", "cScalePeer0": "#111111", "cScalePeer1": "#111111", "cScalePeer2": "#111111", "cScalePeer3": "#111111", "cScalePeer4": "#111111", "cScalePeer5": "#111111", "cScalePeer6": "#111111", "cScalePeer7": "#111111", "cScalePeer8": "#111111", "cScalePeer9": "#111111", "cScalePeer10": "#111111", "cScalePeer11": "#111111", "fillType0": "#FFFFFF", "fillType1": "#F2F2F2", "fillType2": "#E6E6E6", "fillType3": "#D9D9D9", "fillType4": "#FFFFFF", "fillType5": "#F2F2F2", "fillType6": "#E6E6E6", "fillType7": "#D9D9D9"}, "flowchart": {"curve": "basis", "padding": 12}, "sequence": {"mirrorActors": false}};
const HOUSE = {"term": "fill:#111111,stroke:#111111,color:#FFFFFF", "key": "fill:#E6E6E6,stroke:#111111,stroke-width:2px,color:#111111", "param": "fill:#F2F2F2,stroke:#111111,color:#111111", "warn": "fill:#FFFFFF,stroke:#111111,stroke-width:2px,stroke-dasharray:6 3,color:#111111", "muted": "fill:#F7F7F7,stroke:#999999,color:#444444"};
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
</body>
</html>
```
