# idea-to-diagram (lite)

A Claude Code skill that turns a description into a diagram: flowcharts, mind maps, sequence, state and ER diagrams, Gantt charts, timelines and system designs. Claude opens a page in your browser with the diagram and Print and Download PNG buttons.

This is the script-free edition for Anthropic's plugin directory. The [full edition](https://github.com/sandeshjung/idea-to-diagram) also writes PNG and PDF files for you.

## How to use

Install it from the plugin directory (`/plugin`), then type `/idea-to-diagram` followed by what you want:

```
/idea-to-diagram create a flowchart of how a customer orders a cake from my bakery
/idea-to-diagram create a diagram for backpropagation on a simple algebraic function
/idea-to-diagram design a booking app for a yoga studio
/idea-to-diagram how does this project work? (run inside any repo)
```

Or just ask in plain words ("map out…", "walk me through…").

![Backpropagation computational graph](https://raw.githubusercontent.com/sandeshjung/idea-to-diagram/main/examples/backprop.png)

## Network access

| When | Where | Why |
|---|---|---|
| Opening the page | cdn.jsdelivr.net | the Mermaid 12.4.0 library that draws the diagrams |
| Clicking "Edit online" | mermaid.live | the diagram code travels inside the link |
| Researching a real-world process | sites Claude searches | official pages for dates and rules, using Claude's own web tools |

Nothing else is sent anywhere, and there is no tracking.

## Good to know

- Diagrams are checked with Chrome, Chromium or Edge if one is installed. Otherwise a red box on the page means a diagram needs fixing; paste the message back to Claude.
- Dates, fees and rules it looks up come with their source and the date checked. Confirm them on the official site before acting.

## License

MIT
