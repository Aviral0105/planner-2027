"""H1 · HLD framework + scale."""
import notes_svg as d

A, P, G, B = "acc", "plain", "good", "bad"

SVG = {
"map": lambda: d.flow("h1map", "H1 in one picture: a repeatable method, then the first building blocks", [
    ("1 Framework", "requirements → estimates\n→ API → design → deep dive", A), ("2 Scale basics", "vertical vs horizontal,\nstateless servers", A),
    ("3 Edge + traffic", "DNS, CDN, load\nbalancers, gateways", A), ("4 URL shortener", "the first full design", G)], cols=4),
"frame": lambda: d.flow("fw", "The 45-minute system design interview", [
    ("1 Requirements (5)", "functional + non-functional\n(scale, latency, availability)", P), ("2 Estimates (5)", "QPS, storage, bandwidth,\nread:write ratio", P),
    ("3 API + data model (5)", "endpoints, entities,\nwhich database", P), ("4 High-level design (10)", "boxes and arrows for\nevery use case", A),
    ("5 Deep dive (15)", "bottlenecks, scaling,\nfailure, trade-offs", A), ("6 Wrap-up (5)", "summary, what you'd\nimprove, monitoring", G)], cols=3),
"evolve": lambda: d.flow("evo", "How a system grows from one box to many (and why each step happens)", [
    ("1 One server", "app + DB together;\nfine for a prototype", P), ("2 Separate DB", "scale and back up\nthe DB on its own", P), ("3 LB + N app servers", "stateless apps,\nsessions in Redis", A),
    ("4 Cache", "Redis in front of the\nDB for hot reads", A), ("5 Read replicas", "reads spread out,\nwrites to the primary", A), ("6 CDN + async", "static files at the edge,\nqueues for slow work", A),
    ("7 Shard", "split data by key when\none primary can't keep up", G), ("8 Multi-region", "latency + disaster\nrecovery", G)], cols=4),
"edge": lambda: d.arch("edge", "A request's path through the edge: DNS → CDN → load balancer → gateway → services", {
    "u": (80, 170, 110, 48, "User", None, P), "dns": (80, 82, 110, 40, "DNS", None, P),
    "cdn": (250, 170, 160, 56, "CDN edge", "cached static,\nTLS near the user", A), "lb": (440, 170, 150, 56, "Load balancer", "L4/L7, health checks", A),
    "gw": (640, 170, 160, 56, "API gateway", "auth, rate limit, routing", G), "s1": (560, 285, 130, 40, "Service A", None, P), "s2": (710, 285, 100, 40, "Service B", None, P)},
    [("u", "dns", "resolve"), ("u", "cdn", ""), ("cdn", "lb", "miss"), ("lb", "gw", ""), ("gw", "s1", ""), ("gw", "s2", "")], 320),
"lbalgo": lambda: d.cards("lba", "Load-balancing algorithms", [
    ("Round robin", ["next server in turn", "simple, equal servers"], P), ("Least connections", ["fewest active", "long-lived requests"], A),
    ("Weighted", ["bigger servers get", "a bigger share"], P), ("IP / consistent hash", ["same key → same server", "caches, sticky sessions"], G)]),
"url": lambda: d.arch("urls", "URL shortener: write path makes a short code; read path is a cached redirect", {
    "c": (90, 150, 130, 48, "Client", None, P), "lb": (250, 150, 120, 48, "LB", None, P),
    "app": (420, 150, 150, 72, "URL service", "POST /urls\nGET /{code} → 301/302", A),
    "id": (420, 270, 150, 56, "ID generator", "counter ranges or\nSnowflake → base62", G), "cache": (640, 80, 150, 56, "Redis cache", "code → long URL", P),
    "db": (640, 220, 150, 56, "KV / NoSQL DB", "code (PK) → long URL,\nowner, expiry", P), "an": (640, 320, 150, 44, "Click analytics (Kafka)", None, P)},
    [("c", "lb", ""), ("lb", "app", ""), ("app", "id", "new id"), ("app", "cache", "read (hit ~90%)"), ("app", "db", "miss / write"), ("app", "an", "click event", "dash")], 360),
}

NUMBERS = r"""
| Number to know | Value |
| --- | --- |
| Seconds per day | ~86,400 ≈ 10^5 |
| 1 M requests/day | ≈ 12 QPS (peak ≈ 2–3× average) |
| 1 B requests/day | ≈ 12,000 QPS |
| L1 cache / RAM read | ~1 ns / ~100 ns |
| SSD random read | ~100 µs |
| Same-datacentre round trip | ~0.5 ms |
| Disk seek (HDD) | ~10 ms |
| Cross-continent round trip | ~150 ms |
| One server (simple web app) | ~1k–10k QPS |
| Redis | ~100k ops/s per node |
| Postgres (simple reads, one node) | ~10k+ QPS with indexes and caching |
| 1 char / 1 int / 1 UUID | 1 byte / 4–8 bytes / 16 bytes |
"""

SECTIONS = [
("s1", "Interview framework + back-of-envelope estimation", ["cH1-1"], r"""
System design interviews are open-ended on purpose. A fixed **framework** keeps you on track and makes sure you cover what interviewers score: requirements, scale, a working design, and trade-offs.

[[svg:frame]]

### Requirements

- **Functional**: what users do (shorten a URL, redirect, see click counts). Pick the top 3; say what is out of scope.
- **Non-functional**: scale (DAU, QPS), latency targets (p99 < 100 ms), availability (99.9% = 8.8 h downtime a year; 99.99% = 53 min), consistency needs, durability, cost.

### Back-of-envelope estimation

Round aggressively and say your assumptions out loud.
""" + NUMBERS + r"""
```text
Example: a photo app with 10 M DAU
Writes: each user uploads 0.2 photos/day → 2 M uploads/day ≈ 23/s (peak ~70/s)
Reads: each user views 50 photos/day → 500 M/day ≈ 5,800/s (peak ~15k/s) → read-heavy, cache + CDN
Storage: 2 M × 2 MB = 4 TB/day → ~1.5 PB/year → object storage (S3), not a database
Bandwidth: 15k/s × 200 KB (thumbnails) ≈ 3 GB/s at peak → CDN is mandatory
```

### Why / trade-offs

- Estimates decide the design: 50 QPS fits one Postgres; 50k QPS needs caching, replicas and maybe sharding.
- Spending 20 minutes on numbers is a mistake; 3–5 minutes of rough math is enough.

### Interview Q&A

??? What should the first five minutes of a design interview look like?
Clarify functional requirements and scope, then non-functional ones (users, QPS, latency, availability, consistency), and confirm them with the interviewer before drawing anything.
???
??? 100 M DAU, each makes 20 requests a day. Average and peak QPS?
2 B requests/day ÷ 10^5 s ≈ 20k QPS average; peak roughly 2–3× ≈ 50k QPS.
???
??? What does 99.99% availability mean?
About 53 minutes of downtime per year (4.4 minutes per month).
???

### Traps

- Jumping into Kafka and microservices before knowing the scale.
- Precise arithmetic: interviewers want orders of magnitude.
"""),

("s2", "Scalability basics: vertical vs horizontal, stateless", ["cH1-2"], r"""
**Scaling** means handling more load by adding resources. Almost every design follows the same evolution.

[[svg:evolve]]

### Concepts

- **Vertical scaling** (bigger machine): simple, no code change, but has a ceiling and a single point of failure.
- **Horizontal scaling** (more machines): near-unlimited, fault tolerant, but needs a load balancer and **stateless** servers.
- **Stateless server**: no user data kept in local memory between requests; sessions go to Redis or a signed token, files to object storage. Any server can handle any request.
- **Latency vs throughput**: time per request vs requests per second. **p50/p95/p99**: percentiles; the tail (p99) is what users complain about.
- **Availability** through redundancy: no **single point of failure** (two LBs, replicas, multiple AZs).
- **Scalability bottleneck** moves: app servers → database → network. Find it with metrics, not guesses.

### Why / trade-offs

| | Vertical | Horizontal |
| --- | --- | --- |
| Effort | Low | Higher (LB, stateless, distributed data) |
| Limit | Biggest machine | Practically none |
| Failure | Single point | Survives node loss |
| Good for | Databases early on | Web/app tier, caches, queues |

### Interview Q&A

??? How do you make a web tier horizontally scalable?
Make servers stateless (sessions in Redis or JWTs, uploads in S3), put them behind a load balancer with health checks, and autoscale on CPU or request rate.
???
??? Why do databases usually scale vertically first?
Splitting data across machines (sharding) is complex; a bigger box plus read replicas and caching goes a long way.
???
??? Why look at p99 latency instead of the average?
The average hides slow requests; with many calls per page, most users hit the tail at least once.
???

### Traps

- Sticky sessions as the scaling plan (a node dies → users logged out).
- Saying "add more servers" when the bottleneck is the database.
"""),

("s3", "DNS, CDN, load balancers (L4/L7), proxy vs gateway", ["cH1-3"], r"""
These components sit **between users and your code**. They decide latency, availability and how traffic spreads.

[[svg:edge]]

### Concepts

- **DNS** (C5): GeoDNS/latency routing sends users to the nearest region; low TTLs enable failover.
- **CDN**: edge servers worldwide cache static content (images, JS, video segments) and even API responses. **Push** (you upload) vs **pull** (edge fetches from origin on a miss). Cache-Control headers and versioned file names control freshness.
- **Load balancer**: spreads requests over healthy servers.
  - **L4**: routes by IP/port, very fast, can't see HTTP.
  - **L7**: reads HTTP; routes by path/host/header, terminates TLS, does retries.
  - **Health checks** remove dead servers. Run LBs in pairs (active–passive or managed) to avoid a single point of failure.
- **Forward proxy**: sits in front of clients (corporate proxy). **Reverse proxy** (nginx, Envoy): sits in front of servers; TLS, compression, caching, routing.
- **API gateway**: a reverse proxy for APIs with auth, rate limiting, request transformation, and routing to microservices.

[[svg:lbalgo]]

### Why / trade-offs

- CDNs cut latency and origin load dramatically; the cost is cache invalidation (use versioned URLs like `app.3f9c.js`).
- L7 balancers are smarter but add a little latency and CPU; L4 is used for raw TCP or extreme throughput.
- A gateway centralises cross-cutting concerns but can become a bottleneck or a single point of failure if not scaled.

### Interview Q&A

??? L4 vs L7 load balancer?
L4 forwards TCP/UDP by IP and port without reading content. L7 understands HTTP, so it can route by URL or header, terminate TLS, and retry failed requests.
???
??? How does a CDN know when content changed?
TTLs from Cache-Control, explicit purge APIs, or (best) changing the URL when the content changes.
???
??? Reverse proxy vs API gateway?
A gateway is a reverse proxy specialised for APIs: it adds auth, rate limiting, request shaping and per-route policies.
???

### Traps

- Putting user-specific API responses on a CDN without proper cache keys (users see each other's data).
- One load balancer with no redundancy.
"""),

("s4", "Design: URL shortener", ["cH1-4"], r"""
**Design bit.ly**: create a short code for a long URL; redirect visitors fast; optional custom aliases, expiry and click analytics. The classic first HLD problem.

### 1. Requirements + estimates

- Functional: shorten, redirect, custom alias, expiry, analytics (async).
- Non-functional: redirects < 50 ms p99, highly available, read-heavy (100:1).
- Scale: 100 M new URLs/month ≈ 40 writes/s; reads 4,000/s (peak ~10k/s). 5 years ≈ 6 B URLs × ~500 bytes ≈ 3 TB.
- Code length: base62 with 7 characters = 62^7 ≈ 3.5 trillion codes, plenty.

### 2. API

```text
POST /api/urls        {long_url, alias?, expires_at?}  → 201 {short_url}
GET  /{code}          → 301/302 Location: long_url  (404 / 410 if missing / expired)
GET  /api/urls/{code}/stats → clicks by day, country, referrer
```

### 3. Design

[[svg:url]]

### 4. Deep dives

**Generating codes**

| Approach | How | Trade-off |
| --- | --- | --- |
| Hash (MD5/SHA) of URL, take 7 chars | deterministic | collisions → check and retry; same URL → same code |
| Global counter → base62 | unique, short | counter is a bottleneck/SPOF → give each server a range of 1M ids from a coordinator (ZooKeeper / DB sequence) |
| Snowflake-style ID → base62 | no coordination per request | 64-bit IDs → ~11 chars |
| Random 7 chars + uniqueness check | simple | extra read per write; fine at 40 writes/s |

```python
ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

def base62(n: int) -> str:
    s = []
    while n:
        n, r = divmod(n, 62)
        s.append(ALPHABET[r])
    return "".join(reversed(s)) or "0"

print(base62(125_000_000_000))   # '2crtgcg' (7 chars)
```

- **Storage**: a key-value lookup by code → DynamoDB/Cassandra or Postgres with code as the primary key. No joins needed.
- **Caching**: hot links follow a power law; an LRU Redis cache absorbs most reads.
- **301 vs 302**: 301 is cached by browsers (less load, but you lose click counts); 302 hits you every time (analytics). Most shorteners use 302.
- **Analytics**: write click events to Kafka; aggregate asynchronously so the redirect stays fast.
- **Abuse**: rate-limit creation per user/IP, scan URLs against malware lists.

### Interview Q&A

??? How do you avoid two servers generating the same code with a counter?
Each server reserves a block of ids (e.g. 1,000,000) from a central sequence and hands them out locally; the coordinator is touched once per block.
???
??? Which database would you pick?
A key-value/NoSQL store scales simple lookups horizontally (DynamoDB, Cassandra); Postgres also works at this write rate with a cache in front.
???
??? How do you handle custom aliases?
Insert with a uniqueness constraint on the code; if it exists, reject with 409.
???

### Traps

- Using the hash of the URL without handling collisions.
- Counting clicks synchronously in the redirect path.
"""),
]

SHORT = {
"s1": ["Framework: requirements → estimates → API/data → high-level → deep dive → wrap-up.", "1 day ≈ 10^5 s. 1 M/day ≈ 12 QPS. Peak ≈ 2–3× average.", "99.9% ≈ 8.8 h/yr down; 99.99% ≈ 53 min.", "Estimates pick the design; round hard."],
"s2": ["Vertical = bigger box (ceiling, SPOF). Horizontal = more boxes (needs LB + stateless).", "Stateless: sessions in Redis/JWT, files in S3.", "Watch p99, not average.", "Growth: one box → DB split → LB → cache → replicas → CDN/queues → shards → regions."],
"s3": ["CDN: edge cache for static (+ some API); version file names.", "L4 = IP/port, fast. L7 = HTTP-aware, TLS, path routing.", "Reverse proxy fronts servers; gateway adds auth + rate limits.", "LB algorithms: round robin, least connections, weighted, consistent hash."],
"s4": ["Base62 × 7 chars ≈ 3.5 T codes.", "IDs: counter ranges per server, Snowflake, or random + check.", "KV store by code + Redis cache (power law).", "302 for analytics, 301 for less load. Clicks → Kafka, async."],
}

QUIZ = [
("Roughly how many seconds in a day, for estimates?", ["10^4", "10^5", "10^6"], 1, "86,400 ≈ 10^5."),
("10 M requests per day is about…", ["12 QPS", "120 QPS", "1,200 QPS"], 1, "10^7 / 10^5 = 100 → ~120."),
("99.99% availability allows about how much downtime per year?", ["53 minutes", "8.8 hours", "3.6 days"], 0, "Four nines ≈ 53 min."),
("What must be true to add app servers behind a load balancer freely?", ["Servers are stateless", "Servers share a disk", "Sticky sessions"], 0, "Any server must handle any request."),
("Main downside of vertical scaling?", ["Code changes", "A hardware ceiling and single point of failure", "Needs a CDN"], 1, "One big box has limits."),
("Which load balancer can route /api and /images to different services?", ["L4", "L7", "DNS round robin"], 1, "Needs to read HTTP."),
("Best way to update a cached JS file on a CDN?", ["Wait for TTL", "Change the file name (versioned URL)", "Disable the CDN"], 1, "New URL = guaranteed fresh."),
("Which component typically handles auth and per-client rate limits for microservices?", ["CDN", "API gateway", "DNS"], 1, "Gateway = smart reverse proxy."),
("How many 7-character base62 codes exist?", ["~3.5 billion", "~3.5 trillion", "~62 million"], 1, "62^7 ≈ 3.5 × 10^12."),
("Why might a shortener prefer 302 over 301?", ["302 is faster", "Browsers cache 301, so clicks aren't counted", "301 is deprecated"], 1, "302 keeps every click visible."),
("Biggest issue with a single global counter for IDs?", ["IDs too long", "Bottleneck and single point of failure", "Not unique"], 1, "Fix: hand out ranges."),
("Where should click analytics be processed?", ["Synchronously in the redirect", "Asynchronously via a queue", "In the browser only"], 1, "Keep the redirect fast."),
]

HANDS = [
("Estimation drill", "Estimate QPS, storage and bandwidth for: Instagram feed, WhatsApp messages, YouTube uploads. Write assumptions first.", "45 min"),
("Draw the URL shortener", "Redraw the design from memory (Excalidraw), then explain it aloud in 10 minutes as if in an interview; record yourself.", "40 min"),
("Build a mini shortener", "FastAPI + Postgres + Redis: POST to create (base62 of a sequence), GET to redirect (cache-aside). Load-test reads with `hey` or `locust`.", "2 h"),
]

READ = [
("System Design Primer (GitHub)", "https://github.com/donnemartin/system-design-primer", "all", "Scalability + numbers sections"),
("ByteByteGo: Scale from zero to millions", "https://bytebytego.com/courses/system-design-interview/scale-from-zero-to-millions-of-users", "2", "Chapter (from Alex Xu's book)"),
("ByteByteGo: Design a URL shortener", "https://bytebytego.com/courses/system-design-interview/design-a-url-shortener", "4", "Chapter"),
("Latency numbers every programmer should know", "https://gist.github.com/jboner/2841832", "1", "Memorise the orders of magnitude"),
("Cloudflare: What is a CDN?", "https://www.cloudflare.com/learning/cdn/what-is-a-cdn/", "3", "Whole article"),
]

TOPIC = {"id": "H1", "title": "HLD: framework + scale", "sec": "H1", "map": "map", "quizItem": None,
         "intro": "About 10 h. Learn the interview method and the numbers, then the first building blocks (scaling, CDN, load balancers), and finish with a complete URL shortener design. Pass mark: 10/12.",
         "handsIntro": "Make an <code>hld</code> folder: one Excalidraw diagram + a one-page write-up per design. Practise explaining aloud.",
         "extra": "Alex Xu's <i>System Design Interview</i> Vol. 1 + 2 (on your Purchases tab) follow the same order as H1–H4."}
