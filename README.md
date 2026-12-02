# idea-to-diagram

A Claude Code skill that turns a description into a diagram. You type something like "make me a flowchart of what to do when my laptop won't turn on" and get a PNG, a PDF and a page in your browser with print and download buttons.

It handles flowcharts, mind maps, sequence diagrams, state and ER diagrams, Gantt charts and timelines, and it can do a full system design write-up when you ask for one.

![Troubleshooting flowchart](examples/troubleshooting-flowchart.png)

## What you get

Ask for a diagram and Claude will:

1. Pick the diagram type that fits (you don't have to say "flowchart").
2. Look up the current rules if it's a real-world process like a university or visa application, and stamp the diagram with the source and the date it checked.
3. Work out any numbers with code before drawing them, for maths and ML diagrams.
4. Render it and fix syntax errors before you see it.
5. Save a PNG and PDF, and open a page in your browser where you can print, download, copy the Mermaid code or edit it online.

Every diagram uses the same black-and-white style, and diagrams about the same kind of thing use the same layout. If you want colours, say so ("use my brand blue #0B5FFF", "make it colourful", "dark mode") and it will change them.

## Examples

The first two came straight from one-line test prompts, typos included, with no editing afterwards. The Mermaid source for each image is in [`examples/`](examples/).

**"createa adiagram for backpropagation on simple algebric function"**

![Backpropagation computational graph](examples/backprop.png)

**"create how to apply for erasmus scholarship in deai in 2026"**

![Application overview with deadlines](examples/application-overview.png)

The dates came from the programme's own admissions page. The grey box says where and when.

For system design questions ("design a booking app for a yoga studio") you get a written design plus an architecture diagram. This one is the template the skill follows for that layout:

![Architecture diagram](examples/architecture.png)

## Install

You need [Claude Code](https://claude.com/claude-code). Inside Claude Code, run:

```
/plugin install idea-to-diagram --marketplace sandeshjung/idea-to-diagram
```

On a Claude Code version older than 2.1.275, add the marketplace first and then install:

```
/plugin marketplace add sandeshjung/idea-to-diagram
/plugin install idea-to-diagram@sandeshjung-tools
```

You can also skip the plugin system and clone it as a plain skill:

```bash
git clone https://github.com/sandeshjung/idea-to-diagram ~/.claude/skills/idea-to-diagram
```

Clone it into a project's `.claude/skills/` folder instead if you only want it in that project.

### Two editions

This repo holds two versions of the same skill:

- The **full edition** (repo root, installed by the commands above) includes `render.py` and a renderer that checks every diagram and writes PNG and PDF files for you.
- The **lite edition** ([`lite/`](lite/)) has no scripts, which is what Anthropic's plugin directory requires from publishers who aren't verified. It builds the same page from a template and checks diagrams with Chrome, Chromium or Edge if one is installed. Use one edition or the other, not both.

Edit the full edition only. `python3 tools/build_lite.py` regenerates `lite/` from it (only `lite/README.md` is written by hand).

### The renderer

Checking diagrams and exporting PNG/PDF need Mermaid CLI, which runs on Node.js. You don't have to set this up yourself. The first time the skill needs it, Claude will:

- install it if you already have Node.js (about 450 MB, plus about 200 MB for a headless browser if you don't have Chrome or Edge), or
- if you don't have Node.js, still give you the diagram as a web page, then offer to install a private copy of Node.js next to the renderer (about 160 MB more) or tell you the command for your system.

To set it up ahead of time:

```bash
bash scripts/setup_renderer.sh             # if you have Node.js
bash scripts/setup_renderer.sh --with-node # if you don't
bash scripts/setup_renderer.sh --check     # see what's installed
```

Run these from the skill folder. Everything goes into `~/.cache/idea-to-diagram/` (`%LOCALAPPDATA%\idea-to-diagram` on Windows), so updating the plugin doesn't throw it away. Delete that folder to remove it. Set `IDEA_TO_DIAGRAM_HOME` if you want it somewhere else.

## Using the script directly

`scripts/render.py` works on its own, with only the Python standard library:

```bash
python scripts/render.py my-diagrams/*.mmd --export png,pdf --open
```

| Option | What it does |
|---|---|
| `--check` | Parse every diagram and report errors and readability warnings. Writes nothing. |
| `--export png,svg,pdf` | Write image files next to the page. PNGs are 3× scale. |
| `--open` | Open the page in your browser. Skipped over SSH, in CI or with no display. |
| `--offline` | Put the Mermaid library inside the page so it works without internet. |
| `--theme` | `mono` (default), `default`, `neutral`, `dark`, `forest` or `base`. |

Exit codes: 0 ok, 1 a diagram has errors, 2 bad input, 3 renderer not installed.

## Limitations

This is version 0.2.

- I've only tested it on macOS with Claude Code. Linux should work. Windows and Claude.ai haven't been tried; without a shell the skill falls back to plain Mermaid code blocks, with no checking and no image files.
- Researched facts can be wrong or go out of date. The diagram says which page it read and when, but check the official source before acting on it, especially for visas, admissions and anything with a fee.
- Mermaid decides the layout, so you can't drag boxes around, and big diagrams sometimes get crossing arrows. The page explains how to open a diagram in draw.io or Excalidraw if you want to rearrange it by hand.
- The page loads Mermaid from a public CDN unless you use `--offline`, and the "Edit online" button puts the diagram in a mermaid.live link. Skip both for anything confidential.
- The renderer takes 450 to 800 MB of disk, depending on whether you already have Node.js and Chrome.
- In testing, the skill used about 25% more tokens than plain Claude and took about 9 seconds longer per request, mostly on checking and exporting.
- The test set is small: ten scenarios, run on Claude Opus and Sonnet. Haiku is untested.

Versions are pinned (Mermaid CLI 12.2.0, Mermaid 12.4.0) so an upstream release won't change how diagrams look without warning.

## Network access

The skill and its scripts only reach these places:

| When | Where | Why |
|---|---|---|
| Setting up the renderer | registry.npmjs.org | Mermaid CLI 12.2.0 and its packages |
| Setting up, if Chrome/Edge isn't installed | storage.googleapis.com (Chrome for Testing) | headless browser for drawing images |
| Setting up with `--with-node` | nodejs.org | Node.js LTS, checked against the official SHA-256 sums |
| Opening the HTML page without `--offline` | cdn.jsdelivr.net | Mermaid 12.4.0 library |
| `--offline` (first use) | cdn.jsdelivr.net | the same library, cached in `~/.cache/idea-to-diagram/cache` |
| Clicking "Edit online" | mermaid.live | the diagram code travels inside the link |
| Researching a real-world process | whatever sites Claude searches | official pages for dates and rules, using Claude's own web tools |

Nothing is sent anywhere else, and there is no tracking.

## What's in the repo

```
.claude-plugin/          plugin and marketplace manifests, icon
lite/                    script-free edition for Anthropic's plugin directory
tools/build_lite.py      regenerates lite/ from the full edition
SKILL.md                 instructions Claude follows
references/
  layouts.md             house style and per-field layout templates
  mermaid-syntax.md      syntax and common mistakes for each diagram type
  styling.md             colours and themes, read only when asked
  system-design.md       sizing, template and patterns for system design answers
scripts/
  render.py              check, export and build the HTML page
  setup_renderer.sh      install Mermaid CLI (and Node.js if needed)
examples/                the diagrams above, with their Mermaid source
evals/                   test prompts and pass/fail checks
```

## Tests

`evals/` holds ten test cases, each with a prompt and a few checks (does every diagram parse, are the gradients right, does it give the real deadline). They follow the layout that `claude plugin eval` reads, so you can run them with that.

## License

MIT. See [LICENSE](LICENSE).
