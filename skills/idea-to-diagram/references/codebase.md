# Diagramming an existing codebase

Use this when the person wants a picture of how a project they already have works: "how does this repo work", "draw the architecture of this project", "explain this codebase", "onboarding diagram", "how does login work in this app".

**Accuracy beats completeness.** A developer will trust this diagram and act on it. One invented box (a cache or queue the code doesn't have) does more harm than a missing detail. Every box and arrow must come from code or config you actually read.

## Contents
1. Scope
2. Survey the repo
3. Find the entry points
4. Trace the connections
5. The evidence rule
6. Which diagrams to draw
7. Big repos
8. Stamp, save and explain

---

## 1. Scope

- **Whole project** ("how does this work"): architecture overview first, then one main flow.
- **One feature** ("how does checkout work"): find that feature's entry point and trace it. A sequence diagram of the real calls is usually the main picture; add a small architecture view only if it helps.
- **A folder or module**: treat it as the project, but show what it talks to outside the folder as `:::muted` boxes.

If they're inside a repo and just say "draw this", it's the whole project.

## 2. Survey the repo

Cheap reads first, in this order. Stop reading a category once you understand it.

1. `README` and any `docs/` or `ARCHITECTURE` file. Treat what they say as claims to confirm in code, because docs go stale.
2. The top two levels of the file tree, skipping dependencies and build output (`node_modules`, `.git`, `dist`, `build`, `.venv`, `vendor`, `target`, `__pycache__`). For example: `git ls-files | cut -d/ -f1-2 | sort -u | head -80`, or `find . -maxdepth 2 -not -path '*/.*' -not -path '*/node_modules*'`.
3. **Manifests**, to learn the language, framework and main libraries: `package.json`, `pyproject.toml`, `requirements*.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, `build.gradle`, `Gemfile`, `composer.json`. Libraries tell you what to look for (SQLAlchemy → database models, `redis` → cache or queue, `stripe` → payments, `celery`/`bullmq`/`sidekiq` → background jobs).
4. **How it runs**: `docker-compose*.yml`, `Dockerfile`, `Procfile`, Kubernetes or Helm files, `serverless.yml`, Terraform, `vercel.json`, `fly.toml`. Services listed here are the runtime boxes (web, worker, database, cache).
5. **Configuration**: `.env.example`, settings modules, `config/`. Variable names reveal external services (`STRIPE_KEY`, `SMTP_HOST`, `S3_BUCKET`, `OPENAI_API_KEY`). Never print secret values from real `.env` files; names are enough.

## 3. Find the entry points

Where execution starts. Look for the conventions of the framework you found:

| Kind | Look for |
|---|---|
| Web server | `main.py`/`app.py` creating the app, `server.js`/`index.ts` calling `listen`, FastAPI/Flask routers, Express `app.use`, Django `urls.py`, Rails `config/routes.rb`, Next.js `app/` or `pages/api/`, Spring `@RestController` |
| CLI | `[project.scripts]` or `bin` in the manifest, `click`/`typer`/`argparse`, Go `cmd/`, Rust `src/main.rs` with `clap` |
| Workers and jobs | Celery tasks, queue consumers, cron entries, scheduled functions, `worker` services in compose |
| Serverless | handler functions named in `serverless.yml`, Lambda or Cloud Functions config |
| Frontend | the router (`app/`, `src/routes`, `react-router`) and where it calls the backend (`fetch`, `axios`, generated clients) |
| Library | the public API: `__init__.py` exports, `index.ts` exports, `lib.rs` |

## 4. Trace the connections

For each entry point, follow the calls one or two levels deep and grep for outbound connections. Useful patterns (adapt to the language):

- HTTP out: `requests.`, `httpx.`, `fetch(`, `axios`, `http.Client`, SDK clients (`Stripe(`, `OpenAI(`, `boto3.client`)
- Database: ORM models (`class .*\(Base\)`, `models.Model`, `@Entity`, `prisma.`), `SELECT`/`INSERT`, migrations folder
- Cache and queues: `redis`, `.publish(`, `.enqueue(`, `.delay(`, `send_task`, `sqs`, `kafka`
- Storage, email and others: `s3`, `upload`, `smtp`, `sendgrid`, `webhook`

Write each connection down as **from (file) → to (what), how (protocol or call)** before drawing. That list is the diagram.

## 5. The evidence rule

- **Every box names where it lives** on a second line: `api["API server<br/>backend/app/main.py"]`. Use the folder for groups (`backend/app/api/`) and the file for single things. This lets readers check the diagram and find the code.
- **Arrows carry the real thing**: the protocol, the function or the route: `-- "POST /api/v1/login" -->`, `Service->>DB: get_user_by_email()`.
- **Declared but not used**: a service in `docker-compose.yml` or a dependency in the manifest that no code you read uses. Leave it out, or show it as `:::muted` with "(declared, not seen in code)".
- **Inferred**: if you're confident but didn't read the exact line (for example, a frontend that calls the API through a generated client you didn't open), add "(inferred)" to the label and list it in your reply.
- **Never add what "usually" exists.** No load balancer, CDN, cache, queue or monitoring box unless the repo shows it.
- **Don't read or show secrets.** Variable names are fine; values are not.

## 6. Which diagrams to draw

Pick two or three. Don't draw all of them.

1. **Architecture overview** (almost always): `references/layouts.md` §7. For a web system, `flowchart LR` with Clients → Edge → Backend → Data → External services subgraphs. For a CLI or library, `flowchart LR` of entry point → core modules → adapters and outputs, with subgraphs named after the real top-level folders.
2. **One main flow** (almost always): the most important request or command, as a sequence diagram (`references/layouts.md` §8), with the real routes and function names as messages. Pick the flow the README or the person cares about (sign-up, checkout, the main CLI command).
3. **Data model**, if there are ORM models or a schema: an ER diagram (§9) with the main entities and only the key fields (ids, foreign keys, status). Name it after the file it came from.
4. **State diagram**, if an important model has a status field with defined values (order status, job status): the real values and the functions that change them.

## 7. Big repos

- Overview diagram: at most about 15 boxes. Group by top-level folder or service with `subgraph`, and collapse folders that just hold helpers.
- Then one diagram per important module or service, each with the same evidence rule.
- Monorepos: overview of the packages or apps and how they depend on each other first (read the workspace config: `pnpm-workspace.yaml`, `turbo.json`, `nx.json`, Cargo or Go workspaces).
- If you couldn't read everything, say which parts you skipped.

## 8. Stamp, save and explain

- **Stamp every diagram** with what it was drawn from, the same way researched diagrams carry a source: a `:::muted` box (flowcharts) or the title (sequence, ER): `src["Drawn from code @ 3f1c824<br/>2 Dec 2026"]:::muted`. Get the commit with `git rev-parse --short HEAD` (skip it if it's not a git repo). Keep it to exactly those two short lines with the `<br/>`, or it wraps into a tall, narrow box.
- **Where to save**: in `docs/diagrams/` if the repo's `docs/` folder holds documentation, otherwise `diagrams/` at the repo root. Some projects keep data in `docs/` (policy files for RAG, fixtures, a static site); don't add files there. Tell the person where, and don't commit anything unless they ask.
- **The reply** adds three things to the usual explanation:
  - a short **"Box → code"** table so they can find each part (box name, file or folder);
  - **Not shown**: what you left out on purpose (tests, helpers, admin scripts) and anything declared but unused;
  - **Inferred**: anything you didn't confirm line by line.
