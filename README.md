# idea-to-diagram

A Claude Code plugin that turns a description, or the code in your project, into a diagram: flowcharts, mind maps, sequence, state and ER diagrams, Gantt charts, timelines and system designs. You get a PNG, a PDF and a page in your browser with print and download buttons.

![Typing /idea-to-diagram in Claude Code and getting the diagram page](examples/demo.gif)

## Install

```
/plugin install idea-to-diagram --marketplace sandeshjung/idea-to-diagram
```

On Claude Code older than 2.1.275, run `/plugin marketplace add sandeshjung/idea-to-diagram` first, then `/plugin install idea-to-diagram@sandeshjung-tools`.

Or install it as a skill with [`skills`](https://skills.sh) from your terminal:

```bash
npx skills add sandeshjung/idea-to-diagram          # this project
npx skills add sandeshjung/idea-to-diagram -g       # all projects
```

It asks which agents to install for. It's tested with Claude Code only.

## How to use

Type `/idea-to-diagram` followed by what you want:

```
/idea-to-diagram create a flowchart of how a customer orders a cake from my bakery
/idea-to-diagram create a diagram for backpropagation on a simple algebraic function
/idea-to-diagram show me the steps to apply for an Erasmus Mundus scholarship
/idea-to-diagram design a booking app for a yoga studio
/idea-to-diagram how does this project work? (run inside any repo)
/idea-to-diagram make a month-by-month plan for my wedding, I want to print it
```

You can also just ask in plain words ("map out…", "walk me through…") and Claude picks the skill up by itself. Ask for colours if you don't want the default black-and-white style.

## Examples

![Backpropagation computational graph](examples/backprop.png)

![Application overview with deadlines](examples/application-overview.png)

![Architecture diagram](examples/architecture.png)

## Good to know

- The first time it runs, Claude sets up a renderer (Mermaid CLI, about 450 MB) in `~/.cache/idea-to-diagram`. If you don't have Node.js, you still get the diagram page, and Claude offers to install a private copy.
- Dates, fees and rules it looks up come with their source and the date checked. Confirm them on the official site before acting.
- The page loads Mermaid from cdn.jsdelivr.net, and "Edit online" puts the diagram in a mermaid.live link. Skip that button for anything confidential.
- Tested on macOS with Claude Code.

A script-free edition for Anthropic's plugin directory lives on the [`lite` branch](https://github.com/sandeshjung/idea-to-diagram/tree/lite).

## License

MIT
