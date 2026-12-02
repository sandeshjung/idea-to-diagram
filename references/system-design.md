# System Design Guide

Use this when someone asks how to design, architect or build a system. The goal is a design they could actually start building: right-sized, honest about trade-offs, and readable.

## Contents
1. Size it first
2. Back-of-envelope estimates
3. Document template
4. Component cheat sheet
5. Common patterns and when they're worth it
6. Interview mode
7. Example: right-sizing the same idea

---

## 1. Size it first

Before choosing any component, work out which tier the system is in. Over-engineering is the most common failure: it makes the design costly, slow to build and harder to run.

| Tier | Typical scale | Sensible default architecture |
|---|---|---|
| **Personal / prototype** | < 100 users | One app on a managed platform (or serverless) + one managed database (or even SQLite). No queues, no caches. |
| **Small business / startup MVP** | 100 – 50k users, < 50 req/s | Monolith app, managed Postgres/MySQL, object storage for files, CDN for static assets, a background job runner if there are slow tasks. |
| **Growing product** | 50k – 5M users, 50 – 5k req/s | Load-balanced stateless app servers, cache (Redis), read replicas, message queue for async work, search index if needed, monitoring/alerting. |
| **Large scale** | 5M+ users, 5k+ req/s | Split services where teams or scaling needs differ, sharding/partitioning, event streaming, multi-region, dedicated data platform. |

If the person doesn't give the scale, ask once, or assume the smallest tier that fits the description and **say so**. Always add a short "at 10× / 100×" section so they can see how the design would grow.

## 2. Back-of-envelope estimates

Show the working in a few lines; precision isn't the point.

- 1 day ≈ 86,400 s ≈ **10⁵ s**. So 1M requests/day ≈ **12 req/s on average**. Peak is usually 2–10× the average.
- Daily active users ≈ 10–30% of total users for most consumer apps.
- Storage/year = items per day × size per item × 365. Text record ≈ 1 KB, photo ≈ 0.5–3 MB, minute of compressed video ≈ 5–50 MB.
- Rough latencies: memory ~100 ns · SSD read ~100 µs · same-region network round trip ~0.5–1 ms · cross-continent ~100–150 ms.
- A single modest server with a good database comfortably handles hundreds of simple req/s. Many systems never need more.

## 3. Document template

Scale each section to the request. A quick question gets sections 1, 4 and 7 in a few lines each; a full design or interview answer gets everything.

1. **Summary:** what it is and the single most important design decision, in two sentences.
2. **Requirements**
   - Functional: the 3–7 things the system must do.
   - Non-functional: scale, latency, availability, consistency needs, cost limits, privacy/compliance.
   - Out of scope: what you deliberately aren't designing.
   - Assumptions.
3. **Estimates:** users → req/s (avg and peak) → storage/year → bandwidth if media-heavy.
4. **Architecture diagram:** `flowchart LR` with subgraphs (`Clients`, `Edge`, `Backend`, `Data`, `External`). Label arrows with what flows. Use cylinders `[(...)]` for databases and stadiums for users.
5. **Key flows:** a `sequenceDiagram` for the 1–2 most important or most complex paths. Include the failure branch (`alt`) where it matters.
6. **Data model:** `erDiagram` with the main entities and key fields; mention indexes on hot lookups.
7. **Component choices:**

   | Component | Choice | Why | Simpler option | At larger scale |
   |---|---|---|---|---|

8. **API sketch** (developer audiences): 3–6 main endpoints or events.
9. **Scaling & bottlenecks:** what fails first as load grows (usually the database), and the fix at each step.
10. **Reliability:** single points of failure, retries with idempotency, backups, what happens if a dependency is down.
11. **Security & privacy:** authentication, authorisation, encryption in transit/at rest, secrets, rate limiting, personal data handling. Mention regulations (GDPR, HIPAA, PCI-DSS) only when the data calls for it.
12. **Cost:** a rough monthly order of magnitude for the chosen tier when useful.
13. **Trade-offs & open questions:** what was given up and what the person needs to decide.
14. **Build plan:** Phase 1 MVP → Phase 2 → Phase 3, each a few bullets.

## 4. Component cheat sheet

Name the *kind* of component first and give examples. Don't push one vendor unless the person uses that stack.

| Need | Kind | Examples |
|---|---|---|
| Run the app | Managed platform / containers / serverless | Render, Fly.io, Vercel, AWS ECS, Cloud Run, Lambda |
| Relational data | Managed SQL database | Postgres, MySQL (RDS, Cloud SQL, Neon, Supabase) |
| Flexible documents / huge key lookups | NoSQL | MongoDB, DynamoDB, Cassandra |
| Speed up repeated reads, sessions, rate limits | In-memory cache | Redis, Memcached |
| Files, images, video, backups | Object storage | S3, GCS, Azure Blob, R2 |
| Serve static/media files fast worldwide | CDN | Cloudflare, CloudFront, Fastly |
| Slow or retryable background work | Job queue / message queue | SQS, RabbitMQ, Sidekiq, Celery, BullMQ |
| Many consumers of the same event stream | Event streaming | Kafka, Kinesis, Pub/Sub |
| Full-text / fuzzy search | Search index | Postgres full-text (small), OpenSearch/Elasticsearch, Meilisearch |
| Semantic / AI search | Vector index | pgvector, Pinecone, Weaviate, Qdrant |
| Login | Auth provider | Auth0, Clerk, Cognito, Supabase Auth, or the framework's built-in |
| Payments | Payment provider (never store raw card numbers) | Stripe, Adyen, PayPal |
| Email/SMS/push | Notification service | SES, SendGrid, Twilio, FCM/APNs |
| Real-time updates | WebSockets / SSE / managed pub-sub | Socket.IO, Pusher, Ably |
| Know when it breaks | Logs, metrics, alerts, tracing | Grafana, Datadog, Sentry, OpenTelemetry |

## 5. Common patterns and when they're worth it

| Pattern | Use when | Skip when |
|---|---|---|
| Cache-aside | The same data is read far more than it's written, and reads are slow | Data changes constantly or must always be fresh |
| Read replicas | Database reads dominate and are the bottleneck | Write-heavy, or traffic is small |
| Queue + workers | Tasks are slow (emails, video processing, AI calls) or must survive retries | Everything finishes in < ~200 ms |
| CDN | Static or media files, global users | Internal tool with a handful of users |
| Sharding/partitioning | One database can't hold the data or write load | You haven't yet tried indexes, replicas and a bigger machine |
| Microservices | Separate teams or very different scaling needs | One small team; start with a modular monolith |
| Rate limiting | Public APIs, login endpoints, anything abusable | Never skip it on public auth endpoints |
| Idempotency keys | Payments, orders, anything retried over a network | Pure reads |
| Fan-out on write vs read | Feeds: on write for normal users, on read for celebrities (hybrid) | Non-feed systems |

## 6. Interview mode

When the person says it's for a system design interview:
- Start with clarifying questions and *state* the answers you assume.
- Do the estimates explicitly. Interviewers want to see the reasoning.
- Present the simple design first, then evolve it: "This works to X req/s; past that, the database becomes the bottleneck, so…"
- Go deep on 1–2 components (e.g. feed generation, ID generation, consistency of the counter).
- End with a **"Likely follow-up questions"** list (5–8) with one-line answers.

## 7. Example: right-sizing the same idea

**"Design a booking system for my yoga studio"** (one studio, about 300 members):
→ A single web app on a managed platform, managed Postgres, Stripe for payments, an email service for confirmations, and a nightly backup. No cache, no queue (or the framework's simple background jobs for emails). About $20–50/month.

**"Design a booking system like a national fitness-class marketplace"** (2M users, flash demand when popular classes open):
→ Stateless app servers behind a load balancer, Postgres with row-level locking or reservation holds to prevent double-booking, Redis for seat counters and rate limiting, a queue for notifications, a CDN, read replicas for browsing, and monitoring. Discuss the hot-row problem of everyone booking the same class at 9:00:00.

The same words, "booking system", lead to very different designs. Always size it first.
