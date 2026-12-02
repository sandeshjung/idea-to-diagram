# House Layouts

Diagrams on the same kind of subject should look like they belong to one family: same direction, same shapes for the same roles, same box styles, same labelling. A reader who has seen one backpropagation diagram should instantly know how to read the next. So **pick the template for the field below and follow it**: change the content, not the structure.

The look (monochrome colours, solid arrows, fonts) comes from the house theme, which the page template and `assets/mermaid-mono.json` apply. Don't add colours unless the person asks for them. Use the five standard box styles by name, and end each flowchart or state diagram with the `classDef` lines (below) for the styles it uses, so image exports match the page:

| Style | Use for | Looks like |
|---|---|---|
| `:::term` | Start and end points of a process | Black pill, white text |
| `:::key` | The key result: output, loss, final decision, the thing the diagram is about | Grey fill, thick border |
| `:::param` | Inputs and learnable parameters in maths/ML; data sources | Light grey fill |
| `:::warn` | "Watch out" rules, deadlines, gotchas | White, thick dashed border |
| `:::muted` | External services, optional or out-of-scope parts | Pale, grey border and text |

Everything else is a plain white box with a black border.

**Chat only, with no page?** Then nothing applies the house theme for you. Start each diagram with this front matter (after `title:`) and add the `classDef` lines you use at the end, so it still renders in the house style in Claude.ai, GitHub or mermaid.live:
```
---
title: "Kind: subject"
config:
  theme: base
  themeVariables:
    primaryColor: "#FFFFFF"
    primaryTextColor: "#111111"
    primaryBorderColor: "#111111"
    lineColor: "#111111"
    secondaryColor: "#F2F2F2"
    tertiaryColor: "#F7F7F7"
    clusterBkg: "#F7F7F7"
    clusterBorder: "#888888"
    edgeLabelBackground: "#FFFFFF"
    actorBkg: "#FFFFFF"
    actorBorder: "#111111"
    signalColor: "#111111"
    noteBkgColor: "#F2F2F2"
---
```
```
    classDef term fill:#111111,stroke:#111111,color:#FFFFFF
    classDef key fill:#E6E6E6,stroke:#111111,stroke-width:2px,color:#111111
    classDef param fill:#F2F2F2,stroke:#111111,color:#111111
    classDef warn fill:#FFFFFF,stroke:#111111,stroke-width:2px,stroke-dasharray:6 3,color:#111111
    classDef muted fill:#F7F7F7,stroke:#999999,color:#444444
```

## Contents
1. Labelling rules (all diagrams)
2. Maths and ML: computational graph (backprop, chain rule, neural nets, regression)
3. Maths: step-by-step derivation
4. ML: training loop / algorithm steps
5. Processes: how to apply, how something works, workflows
6. Schedules and plans
7. System design: architecture
8. System design: request flow
9. Data model and states
10. Concepts and topics

---

## 1. Labelling rules (all diagrams)

- **Visible title** on every diagram via front matter, written as "Kind: subject", e.g. `Backpropagation on f(x, y, z) = (x + y) · z`, `How to apply: DEAI Erasmus Mundus scholarship`, `Architecture: booking app`:
  ```
  ---
  title: "How to apply: DEAI Erasmus Mundus scholarship"
  ---
  flowchart TD
  ```
- **Every arrow out of a decision is labelled** ("Yes"/"No" or the condition).
- **Every arrow in system diagrams is labelled** with what flows ("HTTPS / JSON", "SQL", "webhook").
- **Arrows are solid with filled heads** (`-->`, `->>`). Don't use dotted (`-.->`) or thick (`==>`) arrows, or dashed reply arrows (`-->>`) in sequence diagrams: the house style keeps every arrow the same so nothing looks accidental. Show meaning with labels instead ("reply: 200 OK").
- **Attaching a note** (e.g. a `warn` box) to a step: use a plain line `---`, no arrowhead, so it doesn't look like a step in the flow.
- **Numbers carry units** ("€1,400 / month", "≈ 40 writes/s", "2 hours").
- **Maths uses Unicode symbols**, not LaTeX: `∂ · × Σ ŷ ² ³ η α θ ∇ ≈ ≤ ≥ −`. Use a real minus `−` in values.
- **Steps are numbered** in processes ("2.1 Submit form") so people can refer to them.
- **Legend:** if you used `warn`, `key`, `param` or `muted`, add one line under the diagram in your reply, e.g. "Dashed box = watch out · grey box = result."
- **Label length:** 2–6 words per box. Maths nodes may use up to 3 short lines.

## 2. Maths and ML: computational graph

Use for backpropagation, the chain rule, neural networks, linear/logistic regression, any "function built from operations" diagram. Compute every value and gradient with code before writing labels (SKILL.md step 3b). **One diagram shows forward and backward together:**

- `flowchart LR`: data flows left to right.
- Inputs in a subgraph `Inputs` (and learnable parameters in `Parameters`) on the left, stacked (`direction TB`), as stadium shapes `([...])` with `:::param`.
- Each intermediate quantity is a rectangle whose label has three lines: **definition**, **value**, **gradient**:
  `q["q = x + y<br/>value = 3<br/>∂f/∂q = −4"]`
- The output/loss is the rightmost node with `:::key`, and its gradient line is `∂L/∂L = 1`.
- **Arrows point forward** (input → output). **Each arrow's label is the local derivative** of the target with respect to the source, with its value: `x -- "∂q/∂x = 1" --> q`. The reader multiplies along the path to get the chain rule. Arrows never point backward, so the layout stays identical between diagrams.
- Choose small integers or one-decimal values so a reader can check by hand, and **verify every number before drawing**.

Template:
```
---
title: "Backpropagation on f(x, y, z) = (x + y) · z"
---
flowchart LR
    subgraph IN["Inputs"]
        direction TB
        x(["x<br/>value = −2<br/>∂f/∂x = −4"]):::param
        y(["y<br/>value = 5<br/>∂f/∂y = −4"]):::param
        z(["z<br/>value = −4<br/>∂f/∂z = 3"]):::param
    end
    q["q = x + y<br/>value = 3<br/>∂f/∂q = −4"]
    f["f = q · z<br/>value = −12<br/>∂f/∂f = 1"]:::key
    x -- "∂q/∂x = 1" --> q
    y -- "∂q/∂y = 1" --> q
    q -- "∂f/∂q = z = −4" --> f
    z -- "∂f/∂z = q = 3" --> f
```

For a model with weights (e.g. multivariable linear regression), use the same template with **two input groups** (`Inputs` for data `x₁…xₙ` and target `y`, `Parameters` for `w₁…wₙ, b`), product nodes `p₁ = w₁ · x₁`, a sum node `ŷ = Σ pⱼ + b`, an error node `e = ŷ − y`, and the loss `L = ½ e²` as `:::key`. Keep n = 2 or 3 features so it fits. If general formulas matter more than numbers, use the gradient line for the formula (`∂L/∂w₁ = e · x₁`) and drop the value line.

## 3. Maths: step-by-step derivation

Use for derivations, proofs, simplifying an expression, solving an equation.
- `flowchart TD`, one box per line of working, top to bottom.
- Each arrow is labelled with the rule applied ("chain rule", "substitute q = x + y", "divide both sides by 2").
- The final result is `:::key`. The starting expression is plain.

```
---
title: "Derivation: gradient of MSE for linear regression"
---
flowchart TD
    s1["L = (1/n) Σ (ŷᵢ − yᵢ)²"]
    s2["L = (1/n) Σ (w · xᵢ + b − yᵢ)²"]
    s3["∂L/∂w = (2/n) Σ (ŷᵢ − yᵢ) · xᵢ"]:::key
    s1 -- "substitute ŷᵢ = w · xᵢ + b" --> s2
    s2 -- "differentiate, chain rule" --> s3
```

## 4. ML: training loop / algorithm steps

Use for "how training works", gradient descent, an algorithm's iterations.
- `flowchart TD`, numbered steps, one loop-back arrow labelled with the loop condition ("next batch", "until loss < ε").
- Start and stop as `:::term`. The update step as `:::key`.

```
---
title: "Training loop: gradient descent"
---
flowchart TD
    start(["Start"]):::term --> s1["1 Initialise w, b"]
    s1 --> s2["2 Forward pass: ŷ = w · x + b"]
    s2 --> s3["3 Loss: L = ½ (ŷ − y)²"]
    s3 --> s4["4 Backward pass: ∂L/∂w, ∂L/∂b"]
    s4 --> s5["5 Update: w ← w − η · ∂L/∂w"]:::key
    s5 --> c{"Converged?"}
    c -- "No: next batch" --> s2
    c -- "Yes" --> stop(["Trained model"]):::term
```

## 5. Processes: how to apply, how something works, workflows

Use for applications (university, scholarship, visa), business processes, customer journeys with steps.
- `flowchart TD`.
- One `:::term` start at the top and `:::term` endings.
- Steps grouped into **numbered phase subgraphs**: `subgraph P1["1 · Prepare"]`, `P2["2 · Apply"]`, `P3["3 · Decision"]`, `P4["4 · After"]`. Steps inside are numbered `1.1`, `1.2`…
- Decisions as diamonds with labelled exits. A "no" exit that ends the process goes to a `:::term` ending ("Not eligible this year") or loops back.
- Gotchas as `:::warn` boxes starting with "Watch out:", attached with `---` to the step they belong to.
- **Researched processes end with a source box:** `:::muted`, unconnected, "Source: <site> · checked <date> · confirm before acting". Schedules put the same in the title.

```
---
title: "How to apply: example scholarship"
---
flowchart TD
    start(["Start"]):::term
    subgraph P1["1 · Prepare"]
        a1["1.1 Check eligibility"] --> a2{"Eligible?"}
        a2 -- "Yes" --> a3["1.2 Gather documents"]
    end
    subgraph P2["2 · Apply"]
        b1["2.1 Submit online form"] --> b2["2.2 Referees upload letters"]
    end
    subgraph P3["3 · Decision"]
        c1{"Selected?"}
    end
    start --> a1
    a2 -- "No" --> stop(["Not eligible this year"]):::term
    a3 --> b1
    b2 --> c1
    c1 -- "Yes" --> done(["Accept offer and enrol"]):::term
    c1 -- "No" --> retry["Apply next cycle"]
    w1["Watch out: deadline 11 Jan 2027, 11:00 UTC"]:::warn --- b1
    src["Source: example.org/apply<br/>Checked 2 Dec 2026 · confirm before acting"]:::muted
```

Small personal processes (a bakery order, a morning routine) use the same template without phase subgraphs if there are fewer than about 8 steps.

**Size limit: about 15 boxes per diagram.** Exported images of bigger flowcharts shrink until the text can't be read. For a long process (a full application with research, documents, submission and visa), make:
1. **An overview**: one box per phase, `flowchart LR`, phases as `"1 · Prepare"` … with the key deadline as a `:::warn` box. This is the diagram people print.
2. **One detail diagram per phase** (`flowchart TD`, same template), each titled "How to apply: … (2 · Apply)".
Split any flowchart with more than about 22 boxes.

## 6. Schedules and plans

- Dated tasks with durations → `gantt` with one `section` per area, `dateFormat YYYY-MM-DD`, `axisFormat %b %Y`. Hard deadlines and bookings are `crit` milestones. Finished items are `done`.
- Periods with events but no durations → `timeline` with `section`s per phase.
- Always include the key date itself (e.g. the wedding day or the application deadline) as a `crit, milestone`.
- **Set the axis ticks to the span** so labels don't overlap: up to about 6 weeks → `tickInterval 1week` + `axisFormat %d %b`; up to about 18 months → `tickInterval 1month` + `axisFormat %b %Y`; longer → `tickInterval 3month` + `axisFormat %b %Y`. Always set them.
- Keep task names short (≤ 4 words). Put details in the reply, not on the bar.

## 7. System design: architecture

- `flowchart LR` with subgraphs **in this order, left to right**: `Clients` → `Edge` (CDN, load balancer; omit if none) → `Backend` → `Data` → `External services`.
- Users and client apps are stadiums `([...])`. Databases and caches are cylinders `[(...)]`. Services are rectangles. External services are `:::muted`.
- Every arrow is labelled with protocol or payload.
- To keep arrows from crossing: give subgraphs with several boxes `direction TB`, declare boxes in the order their arrows leave (e.g. the API before scheduled jobs if the API talks to more things), and if `Data` and `External services` end up stacked in the wrong order, add one invisible link `db ~~~ pay` to hold them in line. `~~~` draws nothing, so it doesn't break the solid-arrows rule.

```
---
title: "Architecture: booking app"
---
flowchart LR
    subgraph C["Clients"]
        web(["Member web app"])
    end
    subgraph B["Backend"]
        direction TB
        api["API server"]
        jobs["Scheduled jobs"]
    end
    subgraph DATA["Data"]
        db[("Postgres")]
    end
    subgraph X["External services"]
        direction TB
        pay["Stripe"]:::muted
        mail["Email service"]:::muted
    end
    web -- "HTTPS / JSON" --> api
    api -- "SQL" --> db
    jobs -- "SQL" --> db
    db ~~~ pay
    api -- "create checkout" --> pay
    pay -- "webhook" --> api
    jobs -- "reminders" --> mail
```

## 8. System design: request flow

- `sequenceDiagram` with `autonumber` always.
- Participants declared in the same order as the architecture: user (`actor`), client, backend services, data stores, external services.
- Solid arrows `->>` for requests and replies. Replies are labelled as replies ("200 OK: token").
- Alternatives with `alt` / `else` / `end`, each with a bracketed condition. Error paths come after the success path.

## 9. Data model and states

- Entities: `erDiagram`, entity names in `UPPER_SNAKE`, key fields only, `PK`/`FK` marked, every relationship labelled with a verb ("places", "contains").
- Lifecycle: `stateDiagram-v2`, states in Title Case, transitions labelled with the event ("payment received").

## 10. Concepts and topics

- `mindmap`, root as `((Topic))`, 3–6 branches, at most 3 levels.
- Branch names are nouns. Leaves are short phrases.
