# idea-to-diagram (lite)

A Claude Code skill that turns a description into a diagram. You type something like "make me a flowchart of what to do when my laptop won't turn on" and Claude opens a page in your browser with the diagram, a Print button and a Download PNG button.

It handles flowcharts, mind maps, sequence diagrams, state and ER diagrams, Gantt charts and timelines, and it can do a full system design write-up when you ask for one.

This is the script-free edition, made for Anthropic's plugin directory. It contains only instructions, templates and images. The [full edition](https://github.com/sandeshjung/idea-to-diagram) adds a renderer that checks every diagram and writes PNG and PDF files automatically.

## Install

In Claude Code, type `/plugin`, find **idea-to-diagram** in the plugin directory and install it. For the full edition, follow the instructions in the [main repository](https://github.com/sandeshjung/idea-to-diagram).

## What you get

Ask for a diagram and Claude will:

1. Pick the diagram type that fits. You don't have to say "flowchart".
2. Look up the current rules if it's a real-world process like a university or visa application, and stamp the diagram with the source and the date it checked.
3. Work out any numbers with code before drawing them, for maths and ML diagrams.
4. Check that every diagram draws, using Chrome, Chromium or Edge if you have one, and fix syntax errors before you see them.
5. Open a page where you can print, download PNG or SVG, copy the Mermaid code or edit it online.

Every diagram uses the same black-and-white style, and diagrams about the same kind of thing use the same layout. If you want colours, say so ("use my brand blue #0B5FFF", "dark mode") and it will change them.

![Troubleshooting flowchart](https://raw.githubusercontent.com/sandeshjung/idea-to-diagram/main/examples/troubleshooting-flowchart.png)

## Lite and full editions compared

| | Lite | Full |
|---|---|---|
| House style, layouts, research, number checks | yes | yes |
| Printable page with PNG/SVG download | yes | yes |
| Diagrams checked before you see them | if Chrome, Chromium or Edge is installed | always (installs its own renderer) |
| PNG and PDF files written for you | if Mermaid CLI is already installed | always |
| Page works offline | no | yes, with `--offline` |

## Network access

| When | Where | Why |
|---|---|---|
| Opening the page | cdn.jsdelivr.net | the Mermaid 12.4.0 library that draws the diagrams |
| Clicking "Edit online" | mermaid.live | the diagram code travels inside the link |
| Researching a real-world process | whatever sites Claude searches | official pages for dates and rules, using Claude's own web tools |

Nothing is sent anywhere else, and there is no tracking. Don't use "Edit online" for anything confidential.

## Limitations

- Researched facts can be wrong or go out of date. The diagram says which page it read and when, but check the official source before acting on it, especially for visas, admissions and anything with a fee.
- Mermaid decides the layout, so you can't drag boxes around. The page explains how to open a diagram in draw.io or Excalidraw if you want to rearrange it by hand.
- Without a browser on the machine Claude runs on, diagrams are checked by a written checklist only. A red box on the page means a diagram needs fixing; paste the message back to Claude.
- I've tested it on macOS with Claude Code.

## License

MIT. See [LICENSE](LICENSE).
