# Mermaid Syntax Guide

Quick syntax for each diagram type, plus the mistakes that most often stop a diagram rendering. When in doubt, choose the simpler syntax: a plain diagram that renders beats a fancy one that shows an error.

## Contents
1. Rules that apply everywhere
2. Flowchart
3. Sequence diagram
4. Mind map
5. Timeline
6. Gantt
7. State diagram
8. ER diagram
9. User journey
10. Pie, class diagram
11. Pre-flight checklist

---

## 1. Rules that apply everywhere

- **Quote labels with special characters.** Anything with `( ) [ ] { } " ' : ; # & < > |` or non-English characters goes inside double quotes: `A["Pay (card or cash)"]`.
- **Quotes inside a label:** use `#quot;`. For example, `A["Say #quot;hello#quot;"]`.
- **Line breaks inside a label:** `<br/>` inside a quoted label: `A["Check stock<br/>in warehouse"]`.
- **Simple ids:** letters, digits, underscores. Don't start an id with a number. Put the human text in the label.
- **Comments:** start a line with `%%`.
- **Emoji** usually render but sometimes break exports. Leave them out unless the person wants them.
- **One diagram per code block or .mmd file.**
- **Config blocks** (`---\nconfig: ...\n---`) for themes and colours must be the very first lines. See `styling.md`.

## 2. Flowchart

```mermaid
flowchart TD
    start([Customer arrives]) --> order[Places order]
    order --> paid{Paid?}
    paid -- Yes --> make[Barista makes drink]
    paid -- No --> pay[Ask for payment]
    pay --> paid
    make --> done([Drink served])
```

**Shapes:** `[rectangle]` step · `(rounded)` · `([stadium])` start/end · `{diamond}` decision · `[(cylinder)]` database · `((circle))` · `{{hexagon}}` preparation · `[/parallelogram/]` input/output.

**Arrows:** `-->` normal · `-- text -->` or `-->|text|` labelled · `---` line without arrowhead (for attaching notes). The house style doesn't use dotted `-.->` or thick `==>` arrows.

**Grouping:**
```
subgraph backend ["Backend"]
    api[API] --> db[(Database)]
end
```

**Highlighting:** use the house box styles by name: `pay:::warn` (add the house `classDef` lines from `layouts.md` for the styles you use). Custom `classDef` colours only when the person asks for colours (`styling.md`).

**Direction:** `TD` top-down, `LR` left-right, `BT`, `RL`.

**Common mistakes:**
- `end` in lowercase as an id or bare label ends a subgraph and breaks the diagram. Use `End`, `finish` or `done`.
- `A---oB` or `A---xB` is read as a special circle/cross edge. Put spaces around arrows and avoid ids starting with `o`/`x` right after a link.
- Parentheses in an unquoted label are read as a shape. Quote it.
- Using the same id twice with different labels: the later label wins silently. Give every node its own id.

## 3. Sequence diagram

```mermaid
sequenceDiagram
    autonumber
    actor U as Customer
    participant App
    participant API
    participant Pay as Payment provider
    U->>App: Tap "Pay"
    App->>API: POST /orders
    API->>Pay: Charge card
    alt Payment approved
        Pay->>API: Reply: success
        API->>App: Reply: order confirmed
    else Payment declined
        Pay->>API: Reply: declined
        API->>App: Reply: show error
    end
    Note over API,Pay: Retries use the same order id
```

**Arrows:** the house style uses solid `->>` for both requests and replies (label replies "Reply: …"). Other forms exist (`-->>` dashed, `-x` lost, `-)` async), but only use them if the person asks for colours or a different style.
**Blocks:** `alt / else / end`, `opt / end`, `loop Every 5 min / end`, `par / and / end`.
**Activation:** `activate API` / `deactivate API`, or `->>+` / `->>-`.

**Common mistakes:**
- A `;` in message text acts as a line break. Write `#59;` or rephrase.
- Every `alt`/`loop`/`opt` needs a matching `end`.
- Participant aliases with spaces: `participant Pay as Payment provider` (the id has no spaces; the alias can).

## 4. Mind map

```mermaid
mindmap
  root((Healthy habits))
    Sleep
      Same bedtime
      No screens late
    Food
      More vegetables
      Less sugar
    Exercise
      Walk daily
      Strength twice a week
```

Structure comes from **indentation only**, so keep it consistent (2 spaces per level). Shapes: `((circle))`, `(rounded)`, `[square]`, `{{hexagon}}`.

**Common mistakes:**
- Parentheses or brackets in node text are read as shapes. Rephrase, or wrap the text in a shape with quotes, e.g. `["Sleep (8h)"]`.
- Mixing tabs and spaces breaks the tree.
- Keep to about 3 levels and 4–6 children per node to stay readable.

## 5. Timeline

```mermaid
timeline
    title Product roadmap
    section 2026
        Q1 : Research : Prototype
        Q2 : Beta launch
    section 2027
        Q1 : Public launch
```

`:` separates a period from its events, so **don't use colons inside event text**.

## 6. Gantt

```mermaid
gantt
    title Website project
    dateFormat YYYY-MM-DD
    section Design
        Wireframes      :des1, 2026-01-05, 7d
        Visual design   :des2, after des1, 10d
    section Build
        Frontend        :dev1, after des2, 14d
        Launch          :milestone, after dev1, 0d
```

Task line: `Name :id, start, duration` or `Name :after otherId, duration`. Colons are separators, so keep them out of task names. Use `crit`, `done` and `active` as tags before the id when useful.

## 7. State diagram

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Paid : payment received
    Pending --> Cancelled : timeout
    Paid --> Shipped
    Shipped --> Delivered
    Delivered --> [*]
    Cancelled --> [*]
```

Long state names: `state "Waiting for courier" as Waiting`. Use `[*]` for start and end. Transition labels come after ` : `.

## 8. ER diagram

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : "appears in"
    CUSTOMER {
        int id PK
        string email
    }
    ORDER {
        int id PK
        int customer_id FK
        string status
        datetime created_at
    }
```

**Cardinality:** `||` exactly one · `o|` zero or one · `}o` zero or more · `}|` one or more.
**Common mistakes:** every relationship needs a label after ` : ` (quote it if it has spaces). Entity names have no spaces (use `ORDER_ITEM`). Attributes are `type name` with optional `PK`/`FK`.

## 9. User journey

```mermaid
journey
    title Ordering food online
    section Browse
        Open app: 4: Customer
        Find restaurant: 3: Customer
    section Checkout
        Enter address: 2: Customer
        Pay: 3: Customer, Bank
```

Format: `Task: score 1–5: actors`. A higher score means a happier step.

## 10. Pie and class diagram

```mermaid
pie title Where my time goes
    "Work" : 45
    "Sleep" : 35
    "Other" : 20
```

```mermaid
classDiagram
    class Order {
        +int id
        +String status
        +pay()
    }
    Customer "1" --> "*" Order : places
```

## 11. Pre-flight checklist

Before delivering, scan the code once:
- [ ] The first line is a valid keyword (`flowchart TD`, `sequenceDiagram`, `mindmap`…)
- [ ] Every label with punctuation is quoted
- [ ] No lowercase `end` used as a node in flowcharts
- [ ] Every `subgraph`/`alt`/`loop`/`opt` has its `end`
- [ ] No colons inside timeline/Gantt text, no semicolons in sequence messages
- [ ] Mind map indentation is consistent
- [ ] Node count is readable (≤ ~25), otherwise split
