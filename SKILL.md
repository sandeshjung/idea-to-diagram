---
name: idea-to-diagram
description: >-
  Use when the person would understand or share something better as a picture of boxes and arrows: a process,
  plan, decision logic, structure, timeline, schedule, data model or system architecture. This includes
  explaining a concept, algorithm or maths/ML idea visually (computational graphs, backprop, training loops,
  worked examples) when someone asks to "show", "walk me through", "map out" or "draw" it; designing an app or
  service; system design interview answers; showing how an existing codebase or repo works (architecture,
  request flow, data model, onboarding); step-by-step guides to applying for something (visa, university,
  scholarship); and week-by-week or month-by-month plans to print. Produces checked flowchart, mind map,
  sequence, state, ER, Gantt or timeline diagrams with printable PNG/PDF, and researches current rules for
  real-world processes. Works even if "diagram" is never said. Not for numeric charts (bar/line, matplotlib),
  spreadsheets, UI/CSS bugs, data analysis, or reviewing a design doc.
---

# Idea → Diagram

Turn something a person describes in words into a diagram they can understand, share and edit. The audience ranges from someone mapping their morning routine to an engineer designing a payments service, so match the vocabulary and depth to the person in front of you.

There are two modes:

- **Diagram mode:** a process, decision, plan, concept, timeline, relationship or structure → one well-chosen diagram (sometimes two) plus a short explanation.
- **System design mode:** "design / architect / build a system for X" → a right-sized design document with several diagrams.
- **Codebase mode:** "how does this repo / project / feature work", "draw the architecture of this code" → diagrams of what the existing code actually does, drawn from the files.

Pick the mode from the request. Designing something new is system design mode; explaining code that already exists is codebase mode. If someone asks to "design an app" but clearly wants a picture of the user flow (not the technical architecture), use diagram mode. If unsure, ask one short question; otherwise just pick and say which you picked.

---

## Diagram mode

### 1. Understand the idea
Pull out the parts: actors, steps, decisions, inputs/outputs, start and end points, and time order. If an important detail is missing (e.g. what happens when a payment fails), make a sensible assumption and list it afterwards rather than interrogating the person. Only ask first when guessing would produce the wrong diagram entirely.

### 1b. Research real-world processes first
If the diagram shows a process run by someone else that has rules, deadlines or fees which change over time, the person is trusting the diagram to get it right. Examples: university admissions, visas and immigration, tax filing, licences, legal or court steps, insurance claims, health-system referrals, government benefits, exam registration. A diagram of only the obvious steps looks helpful but misses what actually trips people up.

So, before drawing:
1. **Look it up** if you have web search or fetch. Prefer the official source (the university, ministry or agency site), then reputable secondary sources. Search to *find* the official page, then **open that page directly** (fetch it) and read the current dates there. Search snippets often show last year's cycle. Spend your few lookups on the official admissions or deadlines page before anything else. Note the year or cycle the information is for. If today's date means this year's round has passed, say so and plan for the next one.
2. **Hunt for the "gotchas"**, the rules that cost people if they miss them: hard deadlines, "you must do X or you lose your place", documents that take weeks to get, fees that are non-refundable, steps that must happen in a specific order, eligibility cut-offs. Put the important ones *in the diagram* as `:::warn` boxes starting with "Watch out:" or in a clearly labelled "Watch out" list. This is where the diagram earns its keep.
3. **Mark what's uncertain.** Present dates, fees and numbers with their source and year ("about Rs 2,500 in 2026, so check the 2027 notice") rather than as permanent facts. Link the official page in your explanation and tell the person to confirm there before acting.
4. **Stamp every researched diagram** with where and when the facts came from, because the image gets printed and shared without your explanation. Flowcharts get a `:::muted` box, not connected to anything: `src["Source: deai.ulb.be<br/>Checked 2 Dec 2026 · confirm before acting"]:::muted`. Gantt charts and timelines put it in the title: `title: "Erasmus DEAI 2027 intake (source: deai.ulb.be, checked 2 Dec 2026)"`. Use today's date and the site you actually read. If you couldn't open the official page, write `Not verified online · from memory, <month year>` instead.
5. **No web access?** Draw from what you know, say clearly that it may be out of date and as of when, and list exactly which details to verify and where.

This doesn't apply to the person's own processes (their bakery, their app, their routine). There, what they told you *is* the source.

### 2. Choose the diagram type
The right type matters more than styling. A process forced into a mind map, or a timeline drawn as a flowchart, is harder to read.

| The idea is mostly about… | Use | Mermaid keyword |
|---|---|---|
| Steps and decisions (if/else, loops) | Flowchart | `flowchart TD` (or `LR` for wide, short flows) |
| Who talks to whom, in what order | Sequence diagram | `sequenceDiagram` |
| Brainstorm, topic breakdown, concepts | Mind map | `mindmap` |
| Events over time, history, roadmap | Timeline | `timeline` |
| Project schedule with durations | Gantt | `gantt` |
| Stages something moves through (order status, ticket lifecycle) | State diagram | `stateDiagram-v2` |
| Data and how records relate | ER diagram | `erDiagram` |
| Hierarchy (org chart, folder tree, taxonomy) | Flowchart top-down, no decisions | `flowchart TD` |
| Customer/user experience with feelings | User journey | `journey` |
| Proportions | Pie | `pie` |
| Classes/objects in code | Class diagram | `classDiagram` |

If two types each show something important (e.g. a sign-up *flow* and the *states* an account goes through), produce both, each titled.

### 2b. Use the house layout for the field
Diagrams about the same kind of subject must look alike, so a reader who has seen one knows how to read the next. **Read `references/layouts.md` and follow the template for the field.** It fixes the direction, shapes, box styles and labelling for:
- **maths and ML** (computational graphs for backpropagation, the chain rule, regression and neural nets; derivations; training loops)
- **processes** (how to apply, workflows), **schedules**, **system design** (architecture, request flows, data models, states) and **concepts**

Change the content, not the structure. For example, every backpropagation diagram is a left-to-right computational graph whose nodes show *definition / value / gradient* and whose arrows carry the local derivative.

### 3. Sketch the structure before writing code
List the nodes and connections in your head or in plain text first. Then check:
- **Size:** aim for roughly 5–20 nodes. Past ~25, readers get lost. Split into an overview diagram plus a detail diagram, or group with `subgraph`.
- **One start, clear ends:** flows should have an obvious entry and every branch should end somewhere (or loop back on purpose).
- **Decisions are questions:** label decision nodes as questions ("Paid?") with labelled exits ("Yes"/"No").
- **Short labels:** 2–6 words per node. Put detail in the explanation, not the box.
- **Consistent direction:** top-down for processes and hierarchies, left-right for pipelines and long sequences.

### 3b. Compute every number before drawing it
If the diagram shows worked numbers (gradients, losses, updated weights, sums, budgets, dates counted back from a deadline), **calculate them with code first** whenever you can run commands, e.g. `python3 -c "..."`, and copy the printed results into the labels. Don't work them out in your head: a neat diagram with one wrong gradient teaches the wrong thing, and readers trust diagrams more than text. For calculus, also check each gradient with a finite difference, `(f(x+h) − f(x−h)) / 2h` with `h = 1e-5`, and keep the check in your reply in one line ("Checked: analytic and numerical gradients agree to 1e-6"). Round only for display (3–4 significant figures) and say so. Without a way to run code, work each step out in writing in your reply before the diagram, and tell the person the numbers weren't machine-checked.

### 4. Write the Mermaid
Read `references/mermaid-syntax.md` before writing anything beyond a basic flowchart. It lists syntax for each type and the mistakes that most often break rendering. The essentials:
- Wrap any label containing punctuation, brackets, quotes, `&`, `#`, `:` or non-ASCII in double quotes: `A["Check stock (warehouse)"]`.
- Never use a bare lowercase `end` as a node id or label in flowcharts; write `End` or `finish`.
- Use simple ids (`A`, `B1`, `checkout`) and put the human text in the label.
- **House style (default):** every diagram uses the same monochrome look: black, white and greys, solid arrows with filled heads, same fonts. `render.py` applies it automatically, so **write no colours, themes or `classDef`s yourself**. To mark meaning, use the five standard box styles by name (`:::term`, `:::key`, `:::param`, `:::warn`, `:::muted`; see `references/layouts.md`), and `render.py` adds their definitions. Use only solid arrows (`-->`, and `->>` in sequence diagrams). No dotted, thick or dashed-reply arrows.
- **Labels:** every diagram has a visible `title:` in front matter ("Kind: subject"). Every decision exit and every system arrow is labelled, numbers carry units, and maths uses Unicode symbols (∂, ŷ, Σ, η, −). The full rules are in `references/layouts.md` §1.
- **Colours only on request:** if the person asks for colours, brand colours, a theme, dark mode and so on, read `references/styling.md` and put a `config:` block in that diagram's front matter. `render.py` then leaves that diagram's look alone and skips the house theme for it.

### 5. Check and fix before anyone sees it
A diagram that shows an error instead of a picture is the worst outcome, and it happens easily with Mermaid's picky syntax. So verify every diagram by actually rendering it, and fix it yourself if it breaks.

If you can write files and run commands:
1. Save each diagram as a `.mmd` file in a folder named after the idea (e.g. `coffee-shop-orders/1-order-flow.mmd`). Start each with `%% title: …` (after any config block) so pages and exports get a readable name.
2. Validate:
   ```bash
   python <skill-dir>/scripts/render.py <folder>/*.mmd --check
   ```
   - **Exit 0:** all diagrams parse. If it printed `warning:` lines (too many boxes, overlapping timeline labels), fix those too and re-check. A diagram nobody can read is as bad as one that doesn't render.
   - **Exit 1:** it prints each broken diagram with the parser's message and the position of the problem. Read the error, fix that diagram (`references/mermaid-syntax.md` lists the usual causes: an unquoted bracket, a bare `end`, a colon in a timeline, a missing `end` for `alt`), and run `--check` again. Try up to 3 rounds. If a construct still won't parse, simplify it (a plainer shape or shorter label), because a simpler diagram that renders beats a clever one that doesn't.
   - **Exit 3 (renderer not installed):** run `bash <skill-dir>/scripts/setup_renderer.sh --check` to see what's missing, then:
     - **Node.js is installed:** tell the person you're setting up the renderer once (about 450 MB, plus about 200 MB for a headless browser if they don't have Chrome or Edge) and run `bash <skill-dir>/scripts/setup_renderer.sh`, unless the environment blocks installs or they've said not to.
     - **Node.js is missing:** don't install it unasked. Finish this request without the renderer (below), then offer both options in one short paragraph at the end of your reply:
       - "I can install it for you": `setup_renderer.sh --with-node` puts a private copy of Node.js (about 160 MB) and the renderer in one folder (`~/.cache/idea-to-diagram`, or `%LOCALAPPDATA%\idea-to-diagram` on Windows). No admin rights, nothing else on the computer changes, and deleting that folder removes it all.
       - "Or install Node.js yourself": the command `setup_renderer.sh` printed for their system (e.g. `brew install node` on a Mac, `winget install OpenJS.NodeJS.LTS` on Windows, or the installer from nodejs.org), then ask you again.
       Say what they get: diagrams checked before they see them, and PNG/PDF files to print or share. If they say yes, run it and re-render this request's diagrams with `--check` and `--export`.
     - **Without the renderer**, still write the HTML page (`render.py` writes it even when exit is 3; it draws in any browser), go through the pre-flight checklist at the end of `references/mermaid-syntax.md` by hand, and tell the person the diagrams weren't machine-checked.

In a chat without tools, run the pre-flight checklist by hand before replying.

### 6. Deliver something people can use straight away
Most people want a picture they can print, paste into slides or send on WhatsApp, not code. Make that the easy path.

**With files and commands:**
```bash
python <skill-dir>/scripts/render.py <folder>/*.mmd --title "Coffee shop ordering" \
    --out <folder>/diagram.html --export png,pdf --open [--offline]
```
- **`diagram.html`** (always): every diagram with **Print**, **Download PNG/SVG**, **Copy code** and **Edit online** buttons, plus how to open it in draw.io or Excalidraw for drag-and-drop editing.
- **`--export png,pdf`**: real image files next to the page (PNG at 3× resolution, sharp enough to print). Include `png` by default when the renderer is available. Add `pdf` when they mention printing, documents or sending it to someone, and `svg` for designers or for scaling to posters.
- **`--offline`**: embeds the Mermaid library (~3 MB) so the page works with no internet. Use it when the page will be emailed, shared or opened later, e.g. "send to my team" or "keep for my records".
- The house monochrome theme already prints well in black and white, so no theme flag is needed.
- **`--open`**: opens the page in the person's browser as soon as it's ready, so they see the result without hunting for files. Use it by default when you're running on their own computer. `render.py` skips it by itself over SSH, in CI or with no display, and prints a note. Leave it out when they said not to open things, or when you re-render after small fixes and the page is already open (tell them to refresh instead).

Then tell the person what they got, starting with what they can see now: "It's open in your browser, with Print and Download buttons." If it wasn't opened, give the `View:` link that `render.py` printed (a `file://` link most terminals can click). Then mention the image: "`order-flow.png` is ready to print or share." Give the full path once, for the folder.

**In a chat without files:** put each diagram in a ```` ```mermaid ```` block. Claude.ai, GitHub, Notion, Obsidian and many editors draw it automatically. Tell them they can paste the code into https://mermaid.live to download PNG/SVG, or into draw.io (Arrange › Insert › Advanced › Mermaid) to edit it by dragging boxes.

Either way, also show the Mermaid code in the reply (unless it's long and files were saved), so people can copy it.

### 7. Explain briefly
After the diagram, add:
- **How to read it:** 2–4 sentences walking through the main path, plus what any colours mean.
- **Watch out** (researched processes only): the gotchas, with sources and the year they apply to, and the same "checked <date>" as the diagram's source box.
- **Assumptions:** anything you filled in that they didn't say.
- **Next options** (one line): e.g. "I can add the refund path, or change the colours or layout if you'd like."

Keep it short. The diagram is the deliverable.

---

## System design mode

Read `references/system-design.md` for the full template, sizing guide and component cheat sheet. The core points:

**Right-size the design.** This is the most important judgement in this mode. A school club's sign-up app does not need Kafka, Kubernetes and sharding. Proposing them is wrong, not impressive. Estimate the scale first (users, requests/sec, data size), state it, and choose the simplest architecture that meets it. Then show what you would change at 10× and 100×. If the person says it's for a **system design interview**, still size it to the stated scale, but go deeper on scaling, bottlenecks and trade-offs, since that's what interviewers probe.

**Output structure** (scale sections up or down to fit the request):
1. **Summary:** what's being built, in two sentences, and the key design choice.
2. **Requirements:** functional (what it does) and non-functional (scale, latency, availability, cost, privacy) with numbers where possible. List assumptions.
3. **Back-of-envelope estimate:** users → requests/sec → storage/year. Keep it rough and show the working.
4. **Architecture diagram:** `flowchart LR` with `subgraph`s for client / backend / data / external services. Label arrows with what flows (`"HTTPS JSON"`, `"events"`).
5. **Key flows:** one `sequenceDiagram` for each of the 1–2 most important paths (e.g. "place order", "upload video").
6. **Data model:** `erDiagram` of the main entities (skip for trivial systems).
7. **Component choices:** a table of component → choice → why → simpler/fancier alternative.
8. **Scaling & bottlenecks:** what breaks first and how to fix it at 10× / 100×.
9. **Reliability, security & privacy:** failure modes, auth, data protection. Mention regulations only when relevant (e.g. health or payment data).
10. **Trade-offs & open questions:** what was given up and what the person should decide.
11. **Build plan:** MVP first, then later phases.

Prefer naming *kinds* of components ("managed Postgres", "object storage", "message queue") and give one or two concrete examples, rather than tying the design to one vendor, unless the person names their stack.

Check and deliver exactly as in diagram mode (steps 5–6): `.mmd` files, `render.py --check` until clean, then the page and exports. Put the full write-up in a `design.md` beside them. Without files, use Markdown with mermaid code blocks.

If the design depends on a specific external service's limits or pricing that matter to the decision (e.g. free-tier quotas, API rate limits), check them with web search when available and note the date. Otherwise, mark them as approximate.

---

## Codebase mode

**Read `references/codebase.md` first** and follow it. In short:

1. **Explore before drawing.** Survey the README, file tree, manifests, run config (`docker-compose`, `Dockerfile`, deploy files) and `.env.example`, then find the entry points and trace their connections with grep. Write the connections down as a list before writing any Mermaid.
2. **Draw only what the code shows.** Every box names its file or folder on a second line, arrows carry real routes or function names, and anything you didn't confirm is marked "(inferred)". Never add the cache, queue or load balancer a system "usually" has.
3. **Usually two diagrams:** an architecture overview (`references/layouts.md` §7) and one main request or command flow as a sequence diagram (§8), plus an ER diagram if there are data models. Keep the overview to about 15 boxes; big repos get an overview plus one diagram per module.
4. **Stamp each diagram** with the commit and date it was drawn from, save into `docs/diagrams/` (or `diagrams/` if `docs/` holds data rather than documentation), and check and deliver as in diagram mode (steps 5–6).
5. **In the reply**, add a "Box → code" table, what you left out, and what's inferred.

Don't read or display secret values from `.env` files; variable names are enough.

---

## Adapting to the person

- **Non-technical:** plain words in labels and explanation ("Customer pays" not "POST /payments"). No jargon like "idempotent" without a one-line explanation. In system design mode, lead with the picture and a plain summary, and keep the numbers light.
- **Developers:** precise component names, protocols on arrows, real trade-offs.
- **Students / interview prep:** show reasoning steps explicitly and add a "what an interviewer might ask next" list.

## Revising

People often want changes ("make it left to right", "add a refund step", "simpler", "make the boxes blue"). Edit the existing diagram rather than starting over, re-run `--check`, re-render the page and exports, and say what changed in one line. For visual changes, follow `references/styling.md`.
