# Styling Guide

**Default: the house style.** Every diagram uses the house monochrome theme (black, white, greys, solid arrows) that `render.py` applies automatically, plus the standard box styles in `layouts.md`. That consistency is the point, so don't restyle on your own initiative.

Read this file only when the person asks for something visual: colours, a theme, brand colours, "make it colourful", dark mode, bigger text, curved or straight lines. Then put a `config:` block in **that diagram's** front matter and add what they asked for. `render.py` sees the block and skips the house theme for that diagram, so your colours aren't mixed with house greys. If they want several diagrams restyled, apply the same block to all of them so they still match each other.

## Contents
1. Quick menu (what you can offer)
2. Themes
3. Colouring boxes
4. Lines and arrows
5. Text and fonts
6. Ready-made palettes
7. Per-diagram-type notes
8. Checks after styling

---

## 1. Quick menu

If the person asks "what can I change?", offer this list in plain words:
- **Overall theme:** default, neutral (grey, best for black-and-white printing), dark, forest (greens), or custom colours
- **Box colours:** all boxes, or by meaning (e.g. decisions yellow, problems red, done green)
- **Their own brand colours:** give hex codes like `#0B5FFF`
- **Lines:** curved or straight, thicker, coloured, dotted for optional steps
- **Shapes:** rounded boxes, circles, diamonds for questions, cylinders for databases
- **Direction:** top-to-bottom or left-to-right
- **Text size**

## 2. Themes

Set a theme for one diagram with a config block. It **must be the very first lines** of the diagram. Put any `%% title:` comment after it.

```
---
config:
  theme: neutral
---
%% title: Order process
flowchart TD
    ...
```

| Theme | Looks like | Good for |
|---|---|---|
| *(house)* | Monochrome; applied when no config block is present | Everything, unless asked otherwise |
| `default` | Mermaid's light purple/blue boxes | When someone asks for "Mermaid's normal colours" |
| `neutral` | Greys | **Printing**, especially black and white; formal documents |
| `dark` | Dark background | Dark-mode slides, screens |
| `forest` | Greens | A softer look |
| `base` | Whatever colours you set | Custom or brand colours (see below) |

To give a whole set of diagrams one built-in theme instead of the house theme, use `render.py --theme forest` (or `default`, `neutral`, `dark`). It applies to diagrams without their own config block.

### Custom colours for the whole diagram (`base` theme)
`themeVariables` only take effect with `theme: base`, and need **hex colours** (`"#E8F1FF"`, not `lightblue`).

```
---
config:
  theme: base
  themeVariables:
    primaryColor: "#E8F1FF"        # box fill
    primaryTextColor: "#0B2545"    # box text
    primaryBorderColor: "#3A6EA5"  # box border
    lineColor: "#3A6EA5"           # arrows
    edgeLabelBackground: "#FFFFFF" # background behind arrow labels
    secondaryColor: "#FFF4E0"      # second-level fills (e.g. some subgraphs, notes)
    tertiaryColor: "#F5F5F5"       # third-level fills
---
```

## 3. Colouring boxes

**By meaning (recommended).** Define a class once, then tag nodes. This also tells readers *why* boxes differ, so add a short legend line in your explanation.

```
flowchart TD
    a[Order received] --> b{In stock?}
    b -- Yes --> c[Ship it]:::good
    b -- No --> d[Tell the customer]:::problem
    classDef good fill:#D7F2E3,stroke:#1E7B4F,color:#0F3D27
    classDef problem fill:#FDE2E2,stroke:#B42318,color:#5A1A14
    classDef decision fill:#FFF4D6,stroke:#B7791F,color:#5C3D0A
    class b decision
```

- `:::name` after a node, or `class id1,id2 name` on its own line
- One node only: `style c fill:#D7F2E3,stroke:#1E7B4F,stroke-width:2px,color:#0F3D27`
- Subgraph background: `style backend fill:#F5F8FF,stroke:#9DB4D6`
- Rounded corners: `classDef soft rx:10,ry:10`

## 4. Lines and arrows

- **Curved vs straight:** add to the config block
  ```
  config:
    flowchart:
      curve: basis      # smooth curves; or linear (straight), stepBefore (right angles)
  ```
- **Colour or thicken one arrow:** `linkStyle 2 stroke:#B42318,stroke-width:2px`. The number is the arrow's position in the code, counting from 0. Several at once: `linkStyle 0,3 ...`. All arrows: `linkStyle default stroke:#555`.
- **Dotted (optional/async):** `-.->` · **Thick (main path):** `==>`

## 5. Text and fonts

- **Bigger text:** `themeVariables: { fontSize: "18px" }` (with `theme: base`).
- **Fonts:** leave the default unless asked. A custom `fontFamily` may not apply in exported images if that font isn't installed where the image is rendered. If someone asks, set it, export once, and look at the image to confirm.
- **Line breaks in a label:** `A["First line<br/>second line"]`.

## 6. Ready-made palettes

All of these use light fills with dark text, so the text stays readable (aim for strong contrast; never light text on a light fill).

| Palette | Fill / border / text |
|---|---|
| **Calm blue** | `#E8F1FF` / `#3A6EA5` / `#0B2545` |
| **Warm** | `#FFF1E6` / `#C2652A` / `#4A2410` |
| **Status: good** | `#D7F2E3` / `#1E7B4F` / `#0F3D27` |
| **Status: caution** | `#FFF4D6` / `#B7791F` / `#5C3D0A` |
| **Status: problem** | `#FDE2E2` / `#B42318` / `#5A1A14` |
| **Print grey** | `#F2F2F2` / `#555555` / `#111111` (or just `theme: neutral`) |

**Colour-blind-friendly categories** (Okabe–Ito): orange `#E69F00`, sky blue `#56B4E9`, green `#009E73`, yellow `#F0E442`, blue `#0072B2`, vermillion `#D55E00`, purple `#CC79A7`. Use them as **borders** with a pale fill, or as fills with dark text. Never let colour be the only signal: also differ the label, shape or a legend, so it still works in greyscale.

**Brand colours:** use their hex for borders and lines, a very light tint of it for fills (mix about 85–90% white), and near-black text.

## 7. Per-diagram-type notes

| Type | How to style |
|---|---|
| Flowchart | Everything above |
| Sequence | Theme variables; highlight a section with `rect rgb(232, 241, 255)` … `end` |
| Mind map | Theme only (per-node colour classes are limited); the `base` theme + `primaryColor` works best |
| Timeline | Theme; sections get distinct colours automatically |
| Gantt | Task tags `crit` (red), `done` (grey), `active` (highlighted); theme for the rest |
| State | `classDef` + `class StateName className` |
| ER | Theme only |
| Pie | Theme variables `pie1` … `pie12` set slice colours |

## 8. Checks after styling

- Run `render.py --check`. A config block in the wrong place (anything before the `---`) is the most common styling break.
- If you exported a PNG, look at it if you can. Confirm text is readable and colours match the request.
- For printing, prefer `theme: neutral` or pale fills. Dark fills waste ink and can turn muddy on black-and-white printers.
