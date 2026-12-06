"""H4 · HLD: advanced designs (mock rounds)."""
import notes_svg as d

A, P, G, B = "acc", "plain", "good", "bad"

TRY = "**Mock first**: set a 45-minute timer and design it yourself using the H1 framework before reading further. Then compare section by section."

SVG = {
"map": lambda: d.cards("h4map", "8 mock designs and the core idea each one tests", [
    ("Read-heavy", ["Autocomplete: trie + top-k", "YouTube: transcode + CDN", "Leaderboard: sorted sets"], A),
    ("Sync + location", ["Google Drive: chunks + sync", "Uber: geo index + matching"], A),
    ("Correctness", ["Ticket booking: no double-sell", "Payments: idempotency + ledger"], G),
    ("Scale-out jobs", ["Web crawler: frontier,", "politeness, dedupe"], P)]),
"auto": lambda: d.arch("ac", "Autocomplete: precomputed top-k per prefix, served from memory, rebuilt offline", {
    "u": (80, 110, 120, 44, "User types 'sys'", None, P), "api": (280, 110, 160, 56, "Suggest service", "GET /suggest?q=sys", A),
    "cache": (500, 110, 170, 56, "Prefix → top 10", "Redis / in-memory trie", G),
    "logs": (80, 250, 140, 44, "Search logs", None, P), "agg": (290, 250, 170, 56, "Batch / stream job", "count queries (time-decayed)", A),
    "build": (520, 250, 170, 56, "Trie builder", "top-k at every node", A)},
    [("u", "api", ""), ("api", "cache", "lookup"), ("logs", "agg", "Kafka"), ("agg", "build", ""), ("build", "cache", "publish new snapshot")], 290),
"yt": lambda: d.arch("ytb", "YouTube: upload once, transcode into many renditions, stream from the CDN", {
    "cr": (80, 90, 120, 44, "Creator", None, P), "up": (260, 90, 160, 56, "Upload service", "pre-signed URL,\nresumable", A), "raw": (460, 90, 140, 44, "S3 raw", None, P),
    "q": (640, 90, 140, 44, "Transcode queue", None, P), "tc": (640, 200, 160, 56, "Transcoder fleet", "240p…4K, HLS/DASH\nsegments", A),
    "out": (440, 200, 150, 44, "S3 renditions", None, P), "cdn": (260, 200, 140, 44, "CDN", None, G), "v": (80, 200, 120, 44, "Viewer", None, P),
    "meta": (440, 310, 170, 56, "Metadata DB + search", "title, owner, status,\nview counts (async)", P)},
    [("cr", "up", ""), ("up", "raw", ""), ("raw", "q", "event"), ("q", "tc", ""), ("tc", "out", ""), ("out", "cdn", ""), ("cdn", "v", "ABR"), ("tc", "meta", "ready", "dash")], 350),
"drive": lambda: d.arch("drv", "Google Drive: files split into chunks; only changed chunks upload; other devices get notified", {
    "c1": (90, 110, 140, 56, "Laptop client", "watch folder,\nchunk + hash", P), "api": (320, 110, 170, 56, "Metadata service", "files, versions,\nchunk lists", A),
    "db": (320, 240, 170, 44, "Metadata DB (SQL)", None, P), "blob": (570, 110, 170, 56, "Block storage (S3)", "chunks by hash\n(dedupe)", G),
    "n": (570, 240, 170, 56, "Notification service", "long poll / WebSocket", A), "c2": (90, 240, 140, 44, "Phone client", None, P)},
    [("path", "M90 82V64H570V82", "upload changed chunks", 330, 58), ("c1", "api", "commit"), ("api", "db", ""), ("api", "n", "changed"), ("n", "c2", "", "", (0, 0)), ("path", "M90 218V140", "pull new chunk list", 160, 186)], 290),
"uber": lambda: d.arch("ubr", "Uber: drivers stream locations into a geo index; matching finds nearby free drivers", {
    "drv": (90, 90, 130, 44, "Drivers (every 4 s)", None, P), "loc": (300, 90, 170, 56, "Location service", "update cell of driver", A),
    "geo": (540, 90, 170, 56, "Geo index (Redis)", "geohash / H3 cell →\nfree drivers", G),
    "rider": (90, 230, 130, 44, "Rider requests", None, P), "match": (300, 230, 170, 56, "Matching service", "nearby + ETA +\nlock one driver", A),
    "trip": (540, 230, 170, 56, "Trip service", "state machine,\npayments, history", P)},
    [("drv", "loc", "WS"), ("loc", "geo", ""), ("rider", "match", ""), ("match", "geo", "cells around rider"), ("match", "trip", "create trip"), ("path", "M300 258V300H90V112", "offer ride (accept/decline)", 195, 296)], 320),
"crawl": lambda: d.flow("crw", "Web crawler loop: frontier → fetch → parse → dedupe → back to the frontier", [
    ("URL frontier", "priority queues +\nper-host politeness", A), ("DNS resolver", "cached", P), ("Fetcher pool", "robots.txt, timeouts,\nrate per host", A),
    ("Parser", "extract text + links,\nnormalise URLs", P), ("Dedupe", "seen URLs (Bloom) +\ncontent hash (SimHash)", G), ("Store", "pages → S3,\nindex pipeline", P)], cols=3,
    notes=["New links that pass dedupe go back into the frontier. Partition the frontier by host hash so one worker owns each host (easy politeness)."]),
"ticket": lambda: d.arch("tkt", "Ticket booking at scale: a waiting room shields the system; seat holds are atomic and expire", {
    "u": (80, 120, 110, 44, "Fans", None, P), "wr": (250, 120, 160, 56, "Virtual waiting room", "admit N users/min", A),
    "bk": (460, 120, 160, 56, "Booking service", "hold → pay → confirm", A), "red": (460, 250, 160, 56, "Seat holds", "Redis SET NX EX 600\n(or DB row lock)", G),
    "db": (680, 250, 120, 56, "Bookings DB", "source of truth", P), "pay": (680, 120, 120, 44, "Payments", None, P)},
    [("u", "wr", ""), ("wr", "bk", "token"), ("bk", "red", "hold"), ("bk", "pay", ""), ("red", "db", "confirm")], 300),
"pay": lambda: d.arch("pys", "Payment system: idempotent API, a state machine per payment, and a double-entry ledger", {
    "c": (80, 110, 120, 44, "Checkout", None, P), "api": (270, 110, 170, 56, "Payment service", "idempotency key,\nstate machine", A),
    "psp": (520, 110, 160, 56, "PSP (Razorpay, Stripe)", "cards, UPI", P), "led": (270, 250, 170, 56, "Ledger (double entry)", "immutable entries", G),
    "wh": (520, 250, 160, 56, "Webhook handler", "verify signature,\nupdate state", A), "rec": (680, 185, 110, 56, "Reconcile", "daily vs PSP\nreports", B)},
    [("c", "api", "POST"), ("api", "psp", "create charge"), ("psp", "wh", "webhook"), ("wh", "api", "", "dash"), ("api", "led", "post entries"), ("psp", "rec", "", "dash"), ("led", "rec", "", "dash")], 300),
"states": lambda: d.flow("pst2", "A payment moves through explicit states (never 'maybe paid')", [
    ("CREATED", "idempotency key\nstored", P), ("PENDING", "sent to PSP", A), ("SUCCEEDED", "ledger entries\nposted", G), ("FAILED / EXPIRED", "user can retry\nwith new key", B)], cols=4),
"lb": lambda: d.arch("ldb", "Leaderboard: Redis sorted sets give rank and top-k in O(log n)", {
    "g": (90, 120, 130, 44, "Game servers", None, P), "ss": (320, 120, 190, 56, "Score service", "validate, then\nZINCRBY", A),
    "z": (570, 120, 190, 72, "Redis sorted set", "lb:2026-12 → {user: score}\nsharded by bucket", G),
    "db": (320, 250, 190, 44, "Scores DB (durable)", None, P), "q": (570, 250, 190, 56, "Read API", "ZREVRANGE 0 9\nZREVRANK user", A)},
    [("g", "ss", "scores"), ("ss", "z", ""), ("ss", "db", "persist"), ("q", "z", "")], 290),
}

def sec(sid, title, items, body):
    return (sid, title, items, TRY + "\n\n" + body)

SECTIONS = [
sec("s1", "Design: autocomplete (typeahead)", ["cH4-1"], r"""
**Problem**: as a user types, show the top 5–10 suggestions within ~100 ms. 10 M DAU, ~20 keystrokes per search.

### Requirements + estimates

- ~10 M × 10 searches × 20 keystrokes ≈ 2 B requests/day ≈ 25k QPS (peak 50k+). Very read-heavy; freshness of minutes to hours is fine.

[[svg:auto]]

### Deep dives

- **Data structure**: a **trie** of query prefixes; at each node store the precomputed **top-k** completions so a lookup is O(length of prefix), not a subtree scan.
- **Building**: aggregate query logs (time-decayed counts) in a batch/stream job; build a new trie snapshot offline; swap it in atomically.
- **Serving**: keep the trie (or a flat `prefix → top-k` map) in memory/Redis, sharded by prefix range; cache popular prefixes at the CDN/browser.
- **Client**: debounce keystrokes (~50–100 ms), cancel stale requests, start after 1–2 characters.
- **Extras**: personalisation (blend user history), filtering offensive terms, trending queries via a faster stream path, multi-language.

### Interview Q&A

??? Why store top-k at each trie node?
So each request is a single node lookup; finding the top k under a node at query time would scan a huge subtree.
???
??? How do suggestions stay fresh?
Rebuild periodically from logs (hourly/daily) and blend a small real-time trending layer from a stream job.
???

### Traps

- Updating the trie synchronously on every search.
- No debouncing: 5× more requests than needed.
"""),

sec("s2", "Design: YouTube (video upload + streaming)", ["cH4-2"], r"""
**Problem**: upload videos, transcode them, stream to millions with adaptive quality; show views, likes, search.

### Requirements + estimates

- 500 hours uploaded per minute (YouTube-scale) or scaled-down for your answer; reads ≫ writes; storage in petabytes; bandwidth is the dominant cost → CDN.

[[svg:yt]]

### Deep dives

- **Upload**: resumable multipart uploads straight to object storage via pre-signed URLs (H3 section 7).
- **Transcoding**: split the video into chunks and transcode in parallel (a DAG: inspect → split → encode each resolution/codec → package HLS/DASH → thumbnails); workers pull jobs from a queue; failed chunks retry.
- **Streaming**: the player fetches a manifest, then 2–6 s segments, switching bitrate with bandwidth (**ABR**). Popular videos sit on CDN edges; the long tail is served from origin or regional caches.
- **Metadata**: SQL (sharded by video id) for videos/users; view counts are aggregated asynchronously (Kafka → counters), never one DB write per view.
- **Search + recommendations**: search index over metadata; recommendations as a separate ML service.
- **Cost**: encode only popular videos in every format; use cheaper storage tiers for old, rarely watched videos.

### Interview Q&A

??? How do you keep transcoding fast for long videos?
Split into segments and transcode them in parallel across many workers, then stitch the playlists.
???
??? How do you count billions of views?
Batch events through a stream (Kafka), aggregate in memory/windows, and periodically flush counts; accept that the displayed number lags slightly.
???

### Traps

- Streaming files through your API servers.
- One DB update per view.
"""),

sec("s3", "Design: Google Drive / Dropbox", ["cH4-3"], r"""
**Problem**: store files in the cloud, sync them across a user's devices, share with others, keep versions.

### Requirements + estimates

- 50 M users × 10 GB = 500 PB of storage; most files rarely change; sync must be reliable even offline.

[[svg:drive]]

### Deep dives

- **Chunking**: split files into ~4 MB blocks identified by their content hash. On edit, re-upload only changed blocks (**delta sync**); identical blocks across users are stored once (**deduplication**).
- **Metadata DB** (SQL, strong consistency): users, files, versions, ordered chunk lists, sharing permissions. Strong consistency here prevents corrupt sync.
- **Sync protocol**: client uploads new chunks → commits a new version (with the base version it edited) → metadata service notifies the user's other devices (long poll / WebSocket) → they download the new chunk list and missing chunks.
- **Conflicts**: two devices edit the same base version offline → keep both ("file (conflicted copy)") rather than silently overwrite.
- **Sharing**: ACLs on files/folders; shared links with tokens and expiry.
- **Durability**: object storage replicated across regions; versions retained for N days.

### Interview Q&A

??? Why split files into chunks?
Resumable uploads, parallel transfers, delta sync (only changed chunks move), and dedupe across files and users.
???
??? How do other devices learn about a change?
They hold a long-poll or WebSocket connection to a notification service, which signals "folder X changed"; clients then pull the new metadata.
???

### Traps

- Re-uploading whole files on every change.
- Eventually consistent metadata (clients see half-updated chunk lists).
"""),

sec("s4", "Design: Uber (ride hailing)", ["cH4-4"], r"""
**Problem**: riders request rides; nearby drivers get offers; track the trip live; pay at the end.

### Requirements + estimates

- 1 M active drivers sending location every 4 s → 250k location writes/s (the headline number). Matching must take a few seconds; a driver must never get two trips.

[[svg:uber]]

### Deep dives

- **Geo index**: divide the map into cells (**geohash** or Uber's **H3** hexagons). Keep `cell → set of free drivers` in memory (Redis), updated on every ping; a query checks the rider's cell and its neighbours.
- **Location ingestion**: drivers stream over WebSocket to location servers; only the latest position matters, so writes overwrite (no history in the hot path; history goes to Kafka → storage for analytics).
- **Matching**: rank nearby drivers by ETA (road distance, not straight line); offer to one (or a few) at a time with a timeout; **lock** the driver atomically when they accept so they can't be double-booked.
- **Trip service**: a state machine (requested → accepted → arrived → in progress → completed → paid); live location shared with the rider.
- **Surge pricing**: demand/supply ratio per cell from streaming aggregates.
- **Scale**: partition by city/region; each region mostly independent.

### Interview Q&A

??? How do you find drivers near a rider quickly?
Map positions to geo cells; look up drivers in the rider's cell and adjacent cells from an in-memory index, then rank by ETA.
???
??? How do you stop two riders getting the same driver?
Accepting a trip atomically flips the driver from free to busy (conditional update / lock); the loser's match retries with the next driver.
???

### Traps

- Storing every location ping in a relational DB on the hot path.
- Distance "as the crow flies" for ETA.
"""),

sec("s5", "Design: web crawler", ["cH4-5"], r"""
**Problem**: crawl billions of web pages for a search engine, politely and without duplicates, refreshing important pages often.

### Requirements + estimates

- 1 B pages/month ≈ 400 pages/s; ~100 KB each → ~100 TB/month of raw HTML.

[[svg:crawl]]

### Deep dives

- **URL frontier**: priority (PageRank, freshness needs) + **politeness**: one queue per host, a minimum delay between requests to the same host, obey `robots.txt`.
- **Dedupe**: normalise URLs (lowercase host, strip fragments, sort params); a Bloom filter or KV set of seen URLs; content fingerprints (SimHash) to skip near-duplicate pages.
- **Fetchers**: async I/O with many concurrent connections; timeouts; cached DNS; handle redirects and errors.
- **Traps**: infinite URL spaces (calendars, session ids) → depth/URL-length limits and per-site page caps.
- **Recrawl**: schedule by how often a page changes and how important it is.
- **Distribution**: partition the frontier by host hash across machines so politeness is local; workers are stateless otherwise.

### Interview Q&A

??? How do you avoid hammering one website?
Per-host queues with a delay between fetches, robots.txt crawl-delay, and host-based partitioning so one worker controls each host's rate.
???
??? How do you detect duplicate content at different URLs?
Content fingerprints (hash for exact, SimHash for near-duplicates) checked before storing and extracting links.
???

### Traps

- BFS with one global queue (no politeness, no priority).
- Ignoring spider traps.
"""),

sec("s6", "Design: ticket booking (BookMyShow / Ticketmaster)", ["cH4-6"], r"""
**Problem**: sell seats for shows and concerts. Normal days are quiet; a big concert release brings millions of users in minutes for 50,000 seats. Never sell a seat twice.

### Requirements + estimates

- Browse is read-heavy and cacheable; booking is write-contended on a small set of rows; spikes of 100× normal traffic.

[[svg:ticket]]

### Deep dives

- **Correctness first**: holds are atomic (`SET seat:{show}:{seat} hold NX EX 600` in Redis or a conditional `UPDATE ... WHERE status = 'AVAILABLE'`), confirmed only after payment, and expire automatically (L3 section 8 has the code).
- **Spike handling**: a **virtual waiting room** admits users at a rate the booking path can handle; everyone else gets a queue position. Seat maps are cached and served from the CDN with short TTLs.
- **Contention**: partition by show; for general-admission events, use a counter (`DECR` remaining tickets) instead of per-seat locks.
- **Payments**: idempotent, outside any lock; webhook confirms; timeouts release holds; refund if confirmation fails.
- **Fairness + bots**: per-user limits, CAPTCHA, queue tokens bound to the user.

### Interview Q&A

??? How do you handle 2 M users arriving for 50k seats?
A waiting room meters admission; seat maps come from cache/CDN; only admitted users hit the booking service, which uses atomic holds.
???
??? Redis holds vs database row locks?
Redis is fast and has expiry built in but must be reconciled with the DB; DB conditional updates are simplest and strongly consistent but slower under heavy contention.
???

### Traps

- Locking seats for the whole payment duration with a DB transaction.
- No expiry on holds (abandoned carts lock seats forever).
"""),

sec("s7", "Design: payment system", ["cH4-7"], r"""
**Problem**: accept payments for an e-commerce site through a payment service provider (PSP), never charge twice, never lose money, and reconcile with the bank.

[[svg:pay]]

[[svg:states]]

### Deep dives

- **Idempotency**: the client sends an `Idempotency-Key`; the server stores key → result; retries return the stored result instead of charging again. Also pass an idempotency key to the PSP.
- **State machine**: explicit states, transitions only forward, every change recorded with a timestamp.
- **Webhooks**: the PSP calls you when the charge settles; verify the signature, process idempotently, and also **poll** for payments stuck in PENDING (webhooks can be lost).
- **Double-entry ledger**: every movement writes two entries (debit one account, credit another) that sum to zero; entries are immutable; balances are derived. Makes errors detectable.
- **Reconciliation**: daily job compares your ledger with PSP settlement files; mismatches create alerts/tickets.
- **Security + compliance**: never store raw card numbers (use the PSP's tokenisation and hosted fields: PCI DSS scope); encrypt sensitive data; strict access logs.
- **Consistency across services**: order ↔ payment via saga/outbox (H2 section 5).

```python
def create_payment(req, idem_key):
    with db.transaction():
        row = db.get("idempotency", idem_key)
        if row: return row.response                    # safe retry
        p = db.insert("payments", order_id=req.order_id, amount=req.amount, status="CREATED")
        db.insert("idempotency", key=idem_key, response={"payment_id": p.id})
    psp.charge(p.id, req.amount, idempotency_key=idem_key)  # outside the DB transaction
    db.update("payments", p.id, status="PENDING")
    return {"payment_id": p.id}
```

### Interview Q&A

??? How do you make sure a user isn't charged twice when they double-click Pay?
An idempotency key per checkout: the second request finds the stored key and returns the first result; the PSP call also uses the key.
???
??? Why a double-entry ledger?
Every transaction balances to zero, entries are append-only, and any bug that creates or loses money shows up immediately as an imbalance.
???

### Traps

- Floats for money (use integer minor units).
- Trusting the client redirect ("payment success page") instead of the verified webhook/PSP status.
"""),

sec("s8", "Design: leaderboard + distributed cache", ["cH4-8"], r"""
**Problem**: a global game leaderboard: update scores in real time, show the top 10, and a player's own rank among millions. Plus: how the distributed cache under it works.

[[svg:lb]]

### Leaderboard deep dives

- **Redis sorted set** (skip list + hash): `ZINCRBY lb:2026-12 50 user42` O(log n), `ZREVRANGE lb 0 9 WITHSCORES` for the top 10, `ZREVRANK lb user42` for a player's rank.
- **Durability**: Redis is the serving layer; scores are also written to a database (or Kafka) so the board can be rebuilt.
- **Scale**: one sorted set handles tens of millions of members; beyond that, shard by score range (rank = sum of counts in higher shards + local rank) or keep exact ranks only for the top N and percentiles for everyone else.
- **Time windows**: separate keys per day/week/month; expire old ones.
- **Ties**: encode a tiebreaker in the score (score × 10^10 + (MAX_TS − timestamp)).

```python
r.zincrby("lb:2026-12", 50, "user42")
top10 = r.zrevrange("lb:2026-12", 0, 9, withscores=True)
rank = r.zrevrank("lb:2026-12", "user42")          # 0-based
```

### Distributed cache deep dives

- **Partitioning**: consistent hashing across cache nodes (client-side or a proxy like Twemproxy/Envoy); Redis Cluster uses 16,384 hash slots.
- **Replication + failover**: replica per shard; Sentinel/Cluster promotes on failure.
- **Hot keys**: replicate reads, add a local in-process cache layer, or split the key.
- **Eviction + memory**: maxmemory policy (LRU/LFU), TTLs everywhere, avoid huge values.
- **Consistency with the DB**: cache-aside + delete on write (H2 section 1).

### Interview Q&A

??? Why a sorted set instead of `ORDER BY score LIMIT 10` in SQL?
Ranking millions of rows on every request is expensive; a sorted set keeps the order incrementally, so top-k and rank are O(log n).
???
??? How does Redis Cluster decide which node holds a key?
CRC16(key) mod 16,384 gives a hash slot; slots are assigned to nodes and can move between them for rebalancing.
???

### Traps

- Computing rank with `COUNT(*) WHERE score > x` on every page view.
- Treating the cache as the only copy of the scores.
"""),
]

SHORT = {
"s1": ["Trie with precomputed top-k per node; O(prefix) lookup.", "Build offline from logs (time-decayed), swap snapshots.", "Serve from memory, shard by prefix; debounce on client."],
"s2": ["Pre-signed resumable upload → S3 → queue → parallel transcode DAG.", "HLS/DASH segments + ABR via CDN.", "View counts via Kafka aggregation, not per-view writes."],
"s3": ["4 MB chunks by content hash → delta sync + dedupe.", "Strongly consistent metadata DB (versions, chunk lists, ACLs).", "Notify other devices via long poll/WebSocket; conflicted copies."],
"s4": ["250k location writes/s → in-memory geo cells (geohash/H3).", "Match by ETA among nearby cells; atomic driver lock on accept.", "Trip state machine; partition by city."],
"s5": ["Frontier: priority + per-host politeness + robots.txt.", "URL normalisation + Bloom/seen set; SimHash for near-dupes.", "Partition frontier by host hash; guard spider traps."],
"s6": ["Atomic seat holds with expiry; confirm after payment.", "Virtual waiting room for spikes; seat maps from cache/CDN.", "General admission → atomic counter, not per-seat locks."],
"s7": ["Idempotency key everywhere (API + PSP).", "Explicit state machine; webhooks + polling.", "Double-entry immutable ledger; daily reconciliation.", "Never store card numbers; integer money."],
"s8": ["Redis sorted set: ZINCRBY, ZREVRANGE top-k, ZREVRANK.", "Persist scores elsewhere; key per time window; tiebreak in score.", "Cluster: 16,384 hash slots, replicas, hot-key handling."],
}

QUIZ = [
("Autocomplete answers each keystroke fast mainly because…", ["It scans the DB with LIKE", "Top-k is precomputed at each trie node", "It uses a Bloom filter"], 1, "One node lookup per request."),
("YouTube serves smooth video on bad networks using…", ["One big MP4", "Segmented multi-bitrate streams (ABR)", "Larger buffers only"], 1, "Player switches quality per segment."),
("Drive/Dropbox upload only the changed part of a file thanks to…", ["Compression", "Content-hashed chunks", "Bigger servers"], 1, "Delta sync."),
("Which metadata store suits Drive best?", ["Eventually consistent KV", "Strongly consistent SQL", "Elasticsearch"], 1, "Sync needs exact versions."),
("Uber finds nearby drivers using…", ["Full table scan of drivers", "Geo cells (geohash/H3) in memory", "DNS"], 1, "Query the rider's and adjacent cells."),
("A crawler avoids overloading a site with…", ["Bigger fetcher pool", "Per-host queues and delays + robots.txt", "More DNS servers"], 1, "Politeness."),
("2 M fans for 50k concert seats. First defence?", ["Bigger DB", "Virtual waiting room", "Disable caching"], 1, "Meter admission."),
("A user double-clicks 'Pay'. What prevents a double charge?", ["A faster button", "An idempotency key", "A CDN"], 1, "Retries return the first result."),
("Why also poll the PSP for PENDING payments?", ["Webhooks can be lost or delayed", "Polling is cheaper", "PSPs require it"], 0, "Don't rely on webhooks alone."),
("Top 10 and a player's rank among 20 M players, in real time:", ["SQL ORDER BY each request", "Redis sorted set", "Bloom filter"], 1, "O(log n) rank and top-k."),
("Redis Cluster maps keys to nodes using…", ["16,384 hash slots", "Modulo of node count", "Random"], 0, "CRC16(key) mod 16384."),
("General-admission tickets (no seat numbers) are best sold with…", ["Per-seat locks", "An atomic remaining-count decrement", "A global mutex"], 1, "One counter, no seat map."),
]

HANDS = [
("Mock every Saturday", "One design per Saturday from this list: 45 minutes on Excalidraw with a timer, explaining aloud (record it). Then compare with the notes and list 3 gaps.", "8 Saturdays"),
("Mock with Claude", "Ask Claude: 'Interview me on designing X as a senior engineer would; ask follow-ups and score me.' Do at least 3.", "3 × 1 h"),
("Leaderboard build", "Redis sorted-set leaderboard API with FastAPI: submit score, top 10, my rank; load-test with 1M members.", "90 min"),
("Payment idempotency", "Implement create_payment with an idempotency table in Postgres; prove double submits charge once with a concurrent test.", "60 min"),
]

READ = [
("ByteByteGo: Design a search autocomplete system", "https://bytebytego.com/courses/system-design-interview/design-a-search-autocomplete-system", "1", "Chapter"),
("ByteByteGo: Design YouTube", "https://bytebytego.com/courses/system-design-interview/design-youtube", "2", "Chapter"),
("ByteByteGo: Design Google Drive", "https://bytebytego.com/courses/system-design-interview/design-google-drive", "3", "Chapter"),
("ByteByteGo: Design a web crawler", "https://bytebytego.com/courses/system-design-interview/design-a-web-crawler", "5", "Chapter"),
("Uber engineering: H3 hexagonal index", "https://www.uber.com/blog/h3/", "4", "Blog post"),
("Stripe: Designing robust APIs with idempotency", "https://stripe.com/blog/idempotency", "7", "Blog post"),
("Redis: sorted sets", "https://redis.io/docs/latest/develop/data-types/sorted-sets/", "8", "Whole page"),
("Redis Cluster specification", "https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/", "8", "Key distribution model"),
]

TOPIC = {"id": "H4", "title": "HLD: advanced designs (mock rounds)", "sec": "H4", "map": "map", "quizItem": None,
         "intro": "About 12 h plus Saturday mocks. Eight interview-favourite designs. For each: mock it yourself in 45 minutes first, then read the reference: requirements, estimates, architecture, deep dives and follow-up questions. Pass mark: 10/12.",
         "handsIntro": "Use Excalidraw and record yourself explaining. Keep each design as one page + diagram in your <code>hld</code> folder.",
         "extra": "Alex Xu <i>System Design Interview</i> Vol. 1 + 2 cover most of these; Vol. 2 has payments, proximity (Uber-like) and leaderboard."}
