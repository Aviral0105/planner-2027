"""H3 · HLD: async + building blocks."""
import notes_svg as d

A, P, G, B = "acc", "plain", "good", "bad"

SVG = {
"map": lambda: d.cards("h3map", "H3 in one picture: the parts every large system is built from", [
    ("Async", ["1 Queues, pub/sub, Kafka", "2 Notification system"], A),
    ("Distribution tools", ["3 Consistent hashing,", "   Bloom filters, locks"], A),
    ("Designs", ["4 News feed + chat"], G),
    ("Services", ["5 REST / gRPC / GraphQL,", "   microservices, auth", "6 Reliability", "7 Storage, media, search"], A)]),
"kafka": lambda: d.arch("kfk", "Kafka: a topic is split into partitions; each consumer group reads every message once", {
    "p": (100, 160, 140, 56, "Producers", "key = order_id", P),
    "t": (370, 160, 220, 190, "Topic 'orders'", None, "zone"),
    "p0": (370, 110, 180, 36, "Partition 0: 0 1 2 3 4 …", None, A), "p1": (370, 160, 180, 36, "Partition 1: 0 1 2 …", None, A), "p2": (370, 210, 180, 36, "Partition 2: 0 1 2 3 …", None, A),
    "g1": (650, 100, 170, 56, "Group: billing", "2 consumers", G), "g2": (650, 220, 170, 56, "Group: analytics", "3 consumers", G)},
    [("p", "p1", "hash(key)"), ("t", "g1", "own offsets"), ("t", "g2", "own offsets")], 290,
    ["Order is guaranteed only within a partition, so messages with the same key stay ordered. Max parallel consumers in a group = number of partitions."]),
"notif": lambda: d.arch("ntf", "Notification system: accept fast, fan out through queues, deliver per channel, retry", {
    "svc": (90, 150, 140, 56, "Services", "send(user, template)", P), "api": (270, 150, 150, 72, "Notification API", "validate, prefs,\nrate limit, dedupe", A),
    "pref": (270, 280, 150, 44, "User prefs + tokens DB", None, P),
    "q1": (470, 70, 120, 40, "Push queue", None, P), "q2": (470, 150, 120, 40, "Email queue", None, P), "q3": (470, 230, 120, 40, "SMS queue", None, P),
    "w1": (650, 70, 150, 40, "Workers → APNs/FCM", None, G), "w2": (650, 150, 150, 40, "Workers → SES", None, G), "w3": (650, 230, 150, 40, "Workers → Twilio", None, G),
    "log": (650, 310, 150, 40, "Delivery log + DLQ", None, B)},
    [("svc", "api", ""), ("api", "pref", ""), ("api", "q1", ""), ("api", "q2", ""), ("api", "q3", ""), ("q1", "w1", ""), ("q2", "w2", ""), ("q3", "w3", ""), ("w3", "log", "failed after retries", "", (52, 0))], 350),
"ring": lambda: d.arch("ring", "Consistent hashing: keys go clockwise to the next node; adding a node moves one slice", {
    "a": (380, 70, 110, 40, "Node A", None, A), "b": (600, 170, 110, 40, "Node B", None, A), "c": (380, 270, 110, 40, "Node C", None, A), "dd": (160, 170, 110, 40, "Node D (new)", None, G),
    "k1": (520, 100, 90, 30, "key 'u42'", None, P), "k2": (240, 250, 90, 30, "key 'u7'", None, P)},
    [("a", "b", ""), ("b", "c", ""), ("c", "dd", ""), ("dd", "a", ""), ("k1", "b", "→ B", "dash"), ("k2", "dd", "→ D (was A)", "dash")], 310,
    ["Each physical node owns ~100 virtual points on the ring, so load stays even and a new node takes small slices from every other node."]),
"bloom": lambda: d.cards("blm", "Bloom filter: a bit array + k hash functions; 'no' is certain, 'yes' means maybe", [
    ("Add 'cat'", ["h1, h2, h3 → bits 2, 7, 11", "set them to 1"], P),
    ("Query 'dog'", ["bits 3, 7, 14", "bit 3 is 0 → definitely not"], G),
    ("Query 'cow'", ["bits 2, 7, 11 all 1", "→ maybe (false positive)"], B),
    ("Use for", ["skip disk reads (SSTables)", "'username taken?' pre-check", "crawler seen-URL set"], A)]),
"feed": lambda: d.arch("feed", "News feed: fan-out on write for most users, fan-out on read for celebrities", {
    "u": (90, 90, 140, 44, "User posts", None, P), "ps": (290, 90, 150, 56, "Post service", "store post (DB)", A), "fo": (500, 90, 170, 56, "Fan-out workers", "push post id to each\nfollower's feed cache", A),
    "fc": (500, 230, 170, 56, "Feed cache (Redis)", "feed:{user} → post ids", G), "fr": (270, 230, 160, 56, "Feed service", "read ids, merge\ncelebrity posts, rank", A),
    "r": (90, 230, 120, 44, "User reads", None, P), "cel": (700, 230, 120, 56, "Celebrity posts", "pulled at read", B)},
    [("u", "ps", ""), ("ps", "fo", "event"), ("fo", "fc", "LPUSH"), ("r", "fr", ""), ("fr", "fc", ""), ("path", "M350 258V300H700V258", "merge on read", 525, 294)], 320),
"chat": lambda: d.arch("chat", "Chat (WhatsApp-style): gateways hold connections; a router finds the recipient's gateway", {
    "a": (80, 110, 110, 44, "Alice", None, P), "g1": (250, 110, 150, 56, "WS gateway 1", "holds Alice's socket", A),
    "ms": (450, 110, 150, 72, "Message service", "assign seq id,\nstore, route", A), "g2": (640, 110, 150, 56, "WS gateway 2", "holds Bob's socket", A), "bb": (640, 230, 110, 40, "Bob", None, P),
    "db": (450, 250, 150, 56, "Messages DB", "Cassandra by\nconversation_id", G), "pres": (250, 250, 150, 56, "Session registry", "user → gateway\n(Redis)", G), "push": (450, 340, 150, 40, "Push (if offline)", None, B)},
    [("a", "g1", ""), ("g1", "ms", "send"), ("ms", "g2", "deliver"), ("g2", "bb", ""), ("ms", "db", "persist"), ("ms", "pres", "where is Bob?"), ("db", "push", "", "dash")], 380),
"api": lambda: d.cards("apis", "Three API styles", [
    ("REST", ["resources + HTTP verbs", "JSON, cacheable, simple", "public APIs", "over/under-fetching"], P),
    ("gRPC", ["protobuf over HTTP/2", "typed contracts, fast,", "streaming", "internal service calls"], A),
    ("GraphQL", ["client asks for exact", "fields in one query", "great for many UIs", "caching + N+1 harder"], G)]),
"cb": lambda: d.arch("cbr", "Circuit breaker: stop calling a failing dependency, test it, then recover", {
    "cl": (130, 110, 150, 56, "Closed", "calls pass;\ncount failures", G), "op": (420, 110, 150, 56, "Open", "fail fast\n(fallback)", B), "hf": (275, 240, 170, 56, "Half-open", "let a few calls\nthrough", A)},
    [("cl", "op", "failure rate > 50%"), ("op", "hf", "after 30 s"), ("hf", "cl", "test calls OK"), ("path", "M362 250H470V142", "test call fails", 530, 200)], 290),
"media": lambda: d.flow("med", "Media pipeline: upload directly to object storage, process asynchronously, serve from a CDN", [
    ("1 Get upload URL", "API returns a pre-signed\nS3 URL", P), ("2 Upload", "client → S3 directly\n(multipart, resumable)", A), ("3 Event", "S3 notification\n→ queue", P),
    ("4 Process", "workers: transcode,\nthumbnails, scan", A), ("5 Store outputs", "S3 renditions +\nmetadata in DB", P), ("6 Serve", "CDN in front of S3,\nsigned URLs", G)], cols=3),
}

SECTIONS = [
("s1", "Queues vs pub/sub, Kafka basics, delivery guarantees", ["cH3-1"], r"""
**Asynchronous messaging** lets one service hand work to another without waiting. It absorbs spikes, decouples teams and makes slow work (emails, video processing) invisible to users.

### Concepts

- **Message queue** (SQS, RabbitMQ): each message goes to **one** consumer; deleted after it is acknowledged. Work distribution.
- **Pub/sub** (SNS, Google Pub/Sub, Kafka topics): each message goes to **every subscriber group**. Event broadcasting.
- **Kafka**: an append-only, replicated **log** split into **partitions**. Consumers track **offsets**; messages stay for a retention period, so new consumers can replay history.

[[svg:kafka]]

- **Delivery guarantees**:
  - **At most once**: commit offset before processing; may lose messages.
  - **At least once** (default choice): process, then commit; may duplicate → consumers must be **idempotent** (dedupe by message id, upserts).
  - **Exactly once**: Kafka transactions within Kafka, or at-least-once + idempotent effects end to end.
- **Dead-letter queue (DLQ)**: messages that fail repeatedly go aside for inspection instead of blocking the queue.
- **Back-pressure**: when consumers fall behind, the queue grows (lag); scale consumers (up to the partition count) or slow producers.

```python
# Idempotent consumer: at-least-once delivery, exactly-once effect
def handle(msg):
    if redis.set(f"seen:{msg.id}", 1, nx=True, ex=86400) is None:
        return                                  # duplicate: already processed
    charge_card(msg.order_id, msg.amount)       # the side effect happens once
```

### Why / trade-offs

| Need | Choose |
| --- | --- |
| Simple background jobs, per-message retries | SQS / RabbitMQ / Celery |
| Event streaming, replay, many consumers, ordering per key, huge throughput | Kafka |
| Tiny scale, already using Redis | Redis Streams |

### Interview Q&A

??? Queue vs pub/sub?
A queue delivers each message to one worker (load sharing); pub/sub delivers each message to every subscriber (fan-out).
???
??? How does Kafka keep order?
Only within a partition. Use the entity id as the message key so all its events land in the same partition in order.
???
??? Why make consumers idempotent?
At-least-once delivery means duplicates happen (retries, rebalances); idempotency makes processing a message twice harmless.
???

### Traps

- Promising "exactly once" without explaining idempotency.
- More consumers than partitions (the extras sit idle).
"""),

("s2", "Design: notification system", ["cH3-2"], r"""
**Design a notification service** that sends push, email and SMS for many product teams: millions per day, user preferences respected, no duplicates, retries on failure.

[[svg:notif]]

### Walkthrough

1. **Requirements**: channels (push, email, SMS, in-app), templates, scheduling, user opt-outs and quiet hours, priority (OTP now vs marketing later), ~10 M/day with spikes.
2. **API**: `POST /notify {user_id, template_id, params, channels?, priority, idempotency_key}` → 202 Accepted.
3. **Flow**: API validates, checks preferences and rate limits, dedupes with the idempotency key, renders the template, and enqueues one message per channel.
4. **Workers** per channel call providers (APNs/FCM, SES/SendGrid, Twilio), with retries + exponential backoff, then a DLQ.
5. **Tracking**: delivery log (sent, delivered, opened) from provider webhooks; analytics through Kafka.
6. **Priorities**: separate queues for transactional (OTP) and bulk, so a marketing blast never delays OTPs.

### Deep dives

- **Deduplication**: idempotency key stored for 24 h; providers may still duplicate, so keep messages harmless to repeat.
- **Provider outage**: circuit breaker + fallback provider (section 6).
- **Fan-out for "notify all 5 M users"**: a scheduler splits the audience into batches and enqueues them gradually.

### Interview Q&A

??? How do you ensure OTPs aren't delayed by a marketing campaign?
Separate high-priority queues and worker pools (and provider quotas) for transactional messages.
???
??? What if the SMS provider is down?
Retries with backoff, a circuit breaker to stop hammering it, a secondary provider, and DLQ + alert if all fail.
???

### Traps

- Sending synchronously from the calling service.
- Ignoring user preferences and quiet hours (legal and UX problem).
"""),

("s3", "Consistent hashing, rate-limit algorithms, Bloom filters, distributed locks", ["cH3-3"], r"""
Four tools that keep appearing inside bigger designs.

### Consistent hashing

[[svg:ring]]

- Place nodes and keys on a hash ring; a key belongs to the next node clockwise.
- Adding/removing a node moves only the keys in one arc (≈ 1/N), not everything.
- **Virtual nodes** (many points per server) even out the load and let bigger machines take more points.
- Used in Dynamo/Cassandra, Memcached clients, load balancers with affinity, sharded caches.

```python
import bisect, hashlib

class Ring:
    def __init__(self, nodes, vnodes=100):
        self.ring = sorted((self._h(f"{n}#{i}"), n) for n in nodes for i in range(vnodes))
        self.keys = [h for h, _ in self.ring]
    @staticmethod
    def _h(s): return int(hashlib.md5(s.encode()).hexdigest(), 16)
    def node(self, key):
        i = bisect.bisect(self.keys, self._h(key)) % len(self.ring)
        return self.ring[i][1]
```

### Rate-limit algorithms

Token bucket, leaky bucket, fixed window, sliding log, sliding window counter: compared in L3 section 4; distributed version in H2 section 2.

### Bloom filters

[[svg:bloom]]

- Answers "is X in the set?" with **no false negatives** and a tunable false-positive rate, using a few bits per item.
- Can't delete (use a counting Bloom filter) and can't list members.

### Distributed locks

- Need: only one worker runs a job / edits a resource across machines.
- Redis: `SET lock:job123 <token> NX PX 30000`; release only if the token matches (Lua). Always use an **expiry** so a crashed holder doesn't block forever.
- Problem: a paused holder (GC pause) may still act after its lock expired → protect the resource with a **fencing token** (increasing number checked by the resource).
- For strong guarantees use ZooKeeper/etcd (consensus-based) leases.

### Interview Q&A

??? Why consistent hashing instead of hash % N?
With % N, changing N remaps almost every key (cache wipe, mass data movement); consistent hashing moves only ~1/N.
???
??? Can a Bloom filter say an element is present when it isn't?
Yes (false positive). It never says absent when the element was added.
???
??? What goes wrong with a Redis lock without an expiry? With one?
Without: a crashed holder blocks forever. With: a slow holder may outlive its lease, so use fencing tokens or keep critical work idempotent.
???

### Traps

- Consistent hashing without virtual nodes (uneven load).
- Treating a Redis lock as perfectly safe for money movement.
"""),

("s4", "Design: news feed + chat (WhatsApp)", ["cH3-4"], r"""
Two of the most-asked designs. Both are about **fan-out**: one action reaching many users.

### News feed (Twitter / Instagram home)

[[svg:feed]]

- **Fan-out on write (push)**: when you post, push the post id into every follower's feed cache. Reads are instant; writes are expensive for users with millions of followers.
- **Fan-out on read (pull)**: build the feed at read time from the people you follow. Cheap writes, slow reads.
- **Hybrid** (what large apps do): push for normal users; for celebrities, pull their recent posts at read time and merge.
- Feed cache: Redis list per user of the latest ~800 post ids; post bodies come from a post cache/DB; media from the CDN.
- Ranking: start with reverse-chronological; mention an ML ranker scoring candidates as an extension.
- Pagination with a cursor (last post id/time), not offsets.

### Chat (WhatsApp / Messenger)

[[svg:chat]]

- **Connections**: clients keep a WebSocket to a gateway; a **session registry** (Redis) maps user → gateway.
- **Send**: message service assigns a per-conversation **sequence number**, stores it (Cassandra partitioned by conversation_id, clustered by seq), then routes it to the recipient's gateway, or sends a push notification if offline.
- **Receipts**: sent ✓ (server stored), delivered ✓✓ (device acked), read (blue) as small events back to the sender.
- **Offline sync**: on reconnect, the client asks for messages after its last seen seq per conversation.
- **Groups**: fan out to each member's gateway (cap group size, e.g. 1,024); large broadcast channels behave like a feed.
- **End-to-end encryption** (Signal protocol): the server routes ciphertext and can't read messages.
- **Presence**: heartbeats; "last seen" updated lazily to avoid write storms.

### Interview Q&A

??? Push vs pull for a feed?
Push makes reads fast but costs huge writes for celebrities; pull is cheap to write but slow to read. Use push for most users and pull for celebrities, merging at read time.
???
??? How do you guarantee message order in a chat?
Order within a conversation using a server-assigned sequence number (a per-conversation counter, or a Kafka partition keyed by conversation id); clients sort and dedupe by it.
???
??? How does a message reach a user connected to a different server?
The message service looks up the recipient's gateway in the session registry and forwards it there (or via pub/sub channels per gateway).
???

### Traps

- Fan-out on write for everyone, including accounts with 100 M followers.
- Using timestamps from client devices to order messages.
"""),

("s5", "APIs + services: REST / gRPC / GraphQL, microservices, auth", ["cH3-5"], r"""
How services talk to clients and to each other, how to split a system into services, and how to know who is calling.

[[svg:api]]

### Concepts

- **REST design**: nouns (`/users/42/orders`), correct verbs and status codes, cursor pagination, filtering via query params, **versioning** (`/v1/`), **idempotency keys** on POST for payments.
- **gRPC**: protobuf contracts generate clients/servers; binary + HTTP/2 → fast; supports streaming; less friendly for browsers.
- **GraphQL**: one endpoint; the client asks for exactly the fields it needs; watch for N+1 queries (use DataLoader) and complex caching.
- **Monolith vs microservices**:

| | Monolith (modular) | Microservices |
| --- | --- | --- |
| Deploy | One unit | Independent per service |
| Team scale | Fine up to tens of devs | Many teams, clear ownership |
| Complexity | Low | Network calls, distributed data, observability, versioning |
| Start with | Yes | When team/scale demands it |

- **Service discovery** (Kubernetes DNS, Consul), **service mesh** (Envoy/Istio sidecars for mTLS, retries, metrics).
- **Auth**:
  - **Authentication** = who you are; **authorization** = what you can do (RBAC/ABAC).
  - **Sessions** (server-side store, cookie) vs **JWT** (signed token; stateless; short expiry + refresh token).
  - **OAuth 2.0** (authorization: "let app X access my Google Drive") and **OpenID Connect** (login on top of OAuth: "Sign in with Google").
  - Service-to-service: mTLS or signed service tokens.

### Interview Q&A

??? When would you use gRPC over REST?
Internal high-throughput service-to-service calls where typed contracts, low latency and streaming matter; keep REST/GraphQL for public and browser clients.
???
??? JWT vs server sessions?
JWTs avoid a session lookup and work across services, but can't be revoked before expiry without extra machinery; sessions are easy to revoke but need a shared store.
???
??? OAuth vs OpenID Connect?
OAuth grants an app delegated access to a resource (an access token). OIDC adds an ID token that says who the user is, so it's used for login.
???

### Traps

- Starting a new project as 15 microservices.
- Long-lived JWTs stored in localStorage (XSS risk); prefer short-lived tokens and HttpOnly cookies.
"""),

("s6", "Reliability: retries, circuit breakers, monitoring", ["cH3-6"], r"""
Everything fails eventually: networks, disks, providers, deployments. Reliable systems **expect** failure, limit its blast radius, and detect it fast.

### Concepts

- **Timeouts** on every network call (no timeout = a stuck thread forever).
- **Retries** with **exponential backoff + jitter**, only for idempotent operations, with a retry budget so retries don't multiply load during an outage.
- **Circuit breaker**: after repeated failures, fail fast for a while instead of waiting on a dead dependency.

[[svg:cb]]

- **Bulkheads**: separate pools per dependency so one slow service can't use up every thread.
- **Graceful degradation**: serve cached or partial results (feed without recommendations).
- **Load shedding + rate limiting**: reject early when overloaded rather than slowing everyone down.
- **Redundancy**: multiple instances across availability zones, health checks, automatic failover.
- **Deploy safety**: canary releases, feature flags, fast rollback.
- **Observability**:
  - **Metrics** (Prometheus, Grafana): the RED method (Rate, Errors, Duration) for services; USE (Utilisation, Saturation, Errors) for resources.
  - **Logs** (structured JSON, with request ids).
  - **Traces** (OpenTelemetry, Jaeger): one request across many services.
  - **SLI / SLO / SLA**: what you measure (p99 latency) / your target (99.9% of requests < 300 ms) / the contract with penalties. **Error budget** = 100% − SLO.
  - Alert on symptoms users feel (error rate, latency), not on every CPU spike.

```python
import random, time

def call_with_retry(fn, attempts=4, base=0.1, cap=2.0):
    for i in range(attempts):
        try:
            return fn()
        except TimeoutError:
            if i == attempts - 1: raise
            time.sleep(random.uniform(0, min(cap, base * 2 ** i)))   # full jitter
```

### Interview Q&A

??? Why add jitter to retries?
Without it, all clients retry at the same moments and hit the recovering service in synchronized waves.
???
??? What does a circuit breaker protect?
The caller (threads not stuck waiting) and the failing service (it gets room to recover).
???
??? SLI vs SLO vs SLA?
SLI is the measurement, SLO the internal target for it, SLA the external promise with consequences.
???

### Traps

- Retrying non-idempotent calls (double charges).
- Dashboards with 200 graphs and no alert on user-facing errors.
"""),

("s7", "Storage + media + search: S3, video pipelines, inverted index", ["cH3-7"], r"""
Large files don't belong in databases, and text search doesn't belong in SQL `LIKE`. Use the right store for each.

### Object storage + media

- **Object storage** (S3, GCS): files by key, practically unlimited, very durable (S3 is designed for 11 nines), cheap; tiers for cold data. Store only the key + metadata in your DB.
- **Pre-signed URLs**: clients upload/download directly to S3 with a short-lived signed link, so your servers never carry the bytes.
- **Multipart / resumable uploads** for big files.

[[svg:media]]

- **Video**: transcode into several resolutions and bitrates, split into 2–6 s segments (HLS/DASH), serve via CDN; the player switches quality as bandwidth changes (**adaptive bitrate streaming**).

### Search

- **Inverted index**: term → list of documents containing it (with positions). Built by tokenising, lower-casing, removing stop words, stemming.
- Ranking: TF-IDF / **BM25**, plus signals (recency, popularity); semantic search adds vector embeddings.
- **Elasticsearch/OpenSearch**: sharded and replicated inverted indexes; near-real-time indexing.
- Keep the database as the source of truth; stream changes to the search index (CDC with Debezium, or events) and accept a small delay.

```text
Docs: 1 "redis cache guide"   2 "cache stampede fix"   3 "redis streams"
Inverted index:
  cache   → [1, 2]
  redis   → [1, 3]
  stampede→ [2]
Query "redis cache" → intersect [1, 3] ∩ [1, 2] = [1]
```

### Interview Q&A

??? Why upload directly to S3 with pre-signed URLs?
Your app servers don't proxy gigabytes; S3 handles the bandwidth and scaling; the URL limits what and how long the client can upload.
???
??? How does YouTube stream smoothly on a bad connection?
Videos are pre-encoded at several bitrates and split into short segments; the player picks the next segment's quality based on measured bandwidth.
???
??? Why not use the database for search?
`LIKE '%term%'` can't use normal indexes and has no relevance ranking; an inverted index answers term queries fast and ranks results.
???

### Traps

- Storing images as BLOBs in Postgres at scale.
- Treating the search index as the source of truth.
"""),
]

SHORT = {
"s1": ["Queue = one consumer per message; pub/sub = every subscriber group.", "Kafka: partitioned log, offsets, retention, replay; order only within a partition (use a key).", "At-least-once + idempotent consumer = exactly-once effect.", "DLQ for poison messages; watch consumer lag."],
"s2": ["Accept fast (202), queue per channel, workers per provider.", "Prefs, quiet hours, rate limits, idempotency key.", "Separate high-priority queue for OTPs.", "Retries + backoff, circuit breaker, fallback provider, DLQ."],
"s3": ["Consistent hashing: next node clockwise; adding a node moves ~1/N; virtual nodes for balance.", "Bloom filter: no false negatives, some false positives.", "Redis lock: SET NX PX + token; fencing tokens for safety.", "Strong locks: ZooKeeper/etcd leases."],
"s4": ["Feed: push for normal users, pull for celebrities, merge at read.", "Feed cache = Redis list of post ids per user; cursor pagination.", "Chat: WS gateways + session registry + message service + Cassandra by conversation.", "Per-conversation sequence numbers; push if offline; receipts as events."],
"s5": ["REST public, gRPC internal, GraphQL for many UIs.", "Start modular monolith; microservices when teams/scale need it.", "AuthN = who, AuthZ = what. JWT stateless, sessions revocable.", "OAuth = delegated access; OIDC = login."],
"s6": ["Timeouts everywhere; retries with exponential backoff + jitter, idempotent only.", "Circuit breaker: closed → open → half-open.", "Bulkheads, graceful degradation, load shedding.", "Metrics (RED/USE), logs, traces. SLI → SLO → SLA, error budget."],
"s7": ["Files in S3, keys in DB; pre-signed URLs for direct upload.", "Video: transcode → segments (HLS/DASH) → CDN → adaptive bitrate.", "Inverted index: term → docs; BM25 ranking.", "DB is truth; stream changes to Elasticsearch (CDC)."],
}

QUIZ = [
("Each message should be processed by exactly one of 10 workers. Use…", ["Pub/sub", "A work queue", "A Bloom filter"], 1, "Queues share work."),
("How do you keep all events for one order in sequence in Kafka?", ["One topic per order", "Use order_id as the message key", "More consumers"], 1, "Same key → same partition → ordered."),
("At-least-once delivery means consumers must be…", ["Fast", "Idempotent", "Stateless"], 1, "Duplicates will happen."),
("Topic with 6 partitions; consumer group with 10 consumers. Active consumers?", ["6", "10", "1"], 0, "One partition per consumer within a group."),
("OTPs are delayed by a marketing blast. Best fix?", ["Bigger servers", "Separate priority queues and workers", "Send OTPs by email"], 1, "Isolate transactional traffic."),
("Adding a node to a consistent-hash ring moves roughly…", ["All keys", "~1/N of keys", "No keys"], 1, "Only one arc changes owner."),
("A Bloom filter says 'not present'. That answer is…", ["Always correct", "Sometimes wrong", "Random"], 0, "No false negatives."),
("Why use fan-out on read for celebrities in a news feed?", ["Their posts are private", "Pushing to millions of followers per post is too expensive", "Reads are free"], 1, "Hybrid push/pull."),
("How should chat messages be ordered within a conversation?", ["Client timestamps", "Server-assigned sequence numbers", "Random ids"], 1, "Clocks on devices disagree."),
("Internal service-to-service calls needing speed and typed contracts:", ["GraphQL", "gRPC", "SOAP"], 1, "Protobuf over HTTP/2."),
("Main reason to add jitter to retries?", ["Shorter waits", "Avoid synchronized retry storms", "Encryption"], 1, "Spread the load."),
("Circuit breaker state that lets a few test calls through:", ["Closed", "Open", "Half-open"], 2, "Then closes or reopens."),
("Best way for mobile clients to upload 2 GB videos?", ["Through the API server", "Pre-signed URL direct to object storage (multipart)", "Store in Postgres"], 1, "Servers never carry the bytes."),
("Structure that maps each word to the documents containing it:", ["B+ tree", "Inverted index", "Bloom filter"], 1, "Core of search engines."),
]

HANDS = [
("Kafka locally", "Run Kafka (Docker), produce order events keyed by order_id to a 3-partition topic, consume with two groups; observe ordering and lag.", "90 min"),
("Consistent hashing experiment", "Use the Ring class: place 100k keys on 4 nodes, add a 5th, measure the share of keys that moved (≈ 20%); compare with % N.", "30 min"),
("Design write-ups", "One page + diagram each: notification system, news feed, WhatsApp. Explain each aloud in 10–12 minutes.", "3 h"),
("Resilient client", "Wrap an HTTP call with timeout + retry (backoff + jitter) + circuit breaker; test against a flaky FastAPI endpoint.", "60 min"),
]

READ = [
("Kafka: introduction (official)", "https://kafka.apache.org/intro", "1", "Whole page"),
("ByteByteGo: Design a notification system", "https://bytebytego.com/courses/system-design-interview/design-a-notification-system", "2", "Chapter"),
("ByteByteGo: Design consistent hashing", "https://bytebytego.com/courses/system-design-interview/design-consistent-hashing", "3", "Chapter"),
("ByteByteGo: Design a news feed system", "https://bytebytego.com/courses/system-design-interview/design-a-news-feed-system", "4", "Chapter"),
("ByteByteGo: Design a chat system", "https://bytebytego.com/courses/system-design-interview/design-a-chat-system", "4", "Chapter"),
("Google SRE book: Service level objectives", "https://sre.google/sre-book/service-level-objectives/", "6", "Chapter 4"),
("AWS Builders' Library: Timeouts, retries and backoff with jitter", "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/", "6", "Whole article"),
("Elasticsearch: what is an inverted index (guide)", "https://www.elastic.co/guide/en/elasticsearch/reference/current/documents-indices.html", "7", "Documents and indices"),
]

TOPIC = {"id": "H3", "title": "HLD: async + building blocks", "sec": "H3", "map": "map", "quizItem": None,
         "intro": "About 20 h. The building blocks of real systems: queues and Kafka, consistent hashing, Bloom filters, distributed locks, API styles, reliability patterns, object storage and search. Designs: notification system, news feed and chat. Pass mark: 12/14.",
         "handsIntro": "Run Kafka and Redis locally with Docker Compose; keep design write-ups in your <code>hld</code> folder.",
         "extra": "Alex Xu Vol. 1 (notifications, feed, chat) and DDIA ch. 11 (stream processing) cover this topic in depth."}
