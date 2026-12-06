"""H2 · HLD: caching + data."""
import notes_svg as d

A, P, G, B = "acc", "plain", "good", "bad"

SVG = {
"map": lambda: d.cards("h2map", "H2 in one picture: make reads fast, make data big, keep it correct", [
    ("Fast", ["1 Caching strategies", "2 Rate limiter + ID generator"], A),
    ("Big", ["3 SQL vs NoSQL, replication,", "   sharding", "4 Design a key-value store"], A),
    ("Correct", ["5 CAP, PACELC, quorums,", "   2PC, sagas"], A)]),
"aside": lambda: d.seq("ca", "Cache-aside (lazy loading): the app checks the cache, falls back to the DB, fills the cache", ["App", "Redis", "Database"], [
    (0, 1, "GET user:42"), (1, 0, "miss", "dash"), (0, 2, "SELECT * FROM users WHERE id = 42"), (2, 0, "row", "dash"),
    (0, 1, "SET user:42 row EX 300"), (0, 0, "on update: write DB, then DELETE user:42")]),
"strategies": lambda: d.cards("cst", "Where the cache sits in the write path", [
    ("Cache-aside", ["app reads cache, then DB", "app writes DB, deletes key", "most common, simple", "first read is a miss"], G),
    ("Read-through", ["cache loads from DB itself", "app only talks to cache", "cleaner app code", "needs a smart cache"], P),
    ("Write-through", ["write cache + DB together", "cache always fresh", "slower writes", "caches unread data"], A),
    ("Write-back", ["write cache, DB later", "fastest writes", "data loss risk on crash", "counters, analytics"], B)]),
"rl": lambda: d.arch("drl", "Distributed rate limiter: every gateway checks one shared counter store", {
    "c": (90, 150, 130, 48, "Clients", None, P), "g1": (300, 90, 160, 44, "Gateway 1", None, A), "g2": (300, 210, 160, 44, "Gateway 2", None, A),
    "r": (540, 150, 170, 72, "Redis", "atomic Lua:\nrefill + take token", G), "rules": (540, 270, 170, 44, "Rules config", None, P),
    "api": (720, 60, 90, 44, "API", None, P)},
    [("c", "g1", ""), ("c", "g2", ""), ("g1", "r", "check key"), ("g2", "r", ""), ("rules", "r", "limits", "dash"), ("g1", "api", "allowed")], 310,
    ["Rejected requests get 429 + Retry-After and X-RateLimit-Remaining headers. If Redis is down: fail open (allow) or closed (deny), decided per API."]),
"snow": lambda: d.cards("snf", "Snowflake ID: 64 bits, sortable by time, generated locally with no coordination", [
    ("1 bit", ["sign", "always 0"], P), ("41 bits", ["ms since custom epoch", "~69 years"], A),
    ("10 bits", ["machine / worker id", "1,024 generators"], G), ("12 bits", ["sequence per ms", "4,096 ids/ms/worker"], P)]),
"repl": lambda: d.arch("rep", "Leader–follower replication: writes go to the leader; reads can go to followers", {
    "app": (110, 150, 140, 56, "App servers", None, P), "l": (380, 90, 170, 56, "Leader (primary)", "all writes", A),
    "f1": (640, 70, 150, 44, "Follower 1", None, G), "f2": (640, 150, 150, 44, "Follower 2", None, G), "f3": (640, 230, 150, 44, "Follower (other AZ)", None, G)},
    [("app", "l", "writes"), ("app", "f2", "reads", "", (-60, 32)), ("l", "f1", "WAL stream"), ("l", "f2", ""), ("l", "f3", "")], 290,
    ["Async replication = replication lag (stale reads). Sync = no lag but slower writes. Fix read-your-writes by reading your own data from the leader."]),
"shard": lambda: d.arch("shd", "Sharding: a router maps each key to one shard; each shard holds a slice of the data", {
    "app": (110, 150, 140, 56, "App", "user_id = 9137", P), "r": (330, 150, 170, 72, "Shard router", "hash(user_id) % 4\nor a lookup table", A),
    "s0": (610, 60, 140, 40, "Shard 0", None, P), "s1": (610, 120, 140, 40, "Shard 1", None, G), "s2": (610, 180, 140, 40, "Shard 2", None, P), "s3": (610, 240, 140, 40, "Shard 3", None, P)},
    [("app", "r", ""), ("r", "s1", "9137 → shard 1"), ("r", "s0", "", "dash"), ("r", "s2", "", "dash"), ("r", "s3", "", "dash")], 280,
    ["Pick a key that spreads load evenly and keeps most queries on one shard. Use consistent hashing (H3) so adding shards moves little data."]),
"kv": lambda: d.arch("kvs", "Dynamo-style key-value store: consistent-hash ring, N replicas, tunable quorums", {
    "c": (90, 160, 130, 48, "Client", None, P), "co": (290, 160, 170, 72, "Coordinator node", "hash(key) → ring\npreference list", A),
    "n1": (560, 70, 160, 44, "Replica A", None, G), "n2": (560, 160, 160, 44, "Replica B", None, G), "n3": (560, 250, 160, 44, "Replica C", None, G)},
    [("c", "co", "put(k, v)"), ("co", "n1", "write"), ("co", "n2", "write"), ("co", "n3", "write")], 300,
    ["N = 3 replicas. Write succeeds after W = 2 acks; read asks R = 2. Since R + W > N, every read overlaps the latest write."]),
"cap": lambda: d.cards("capc", "CAP: during a network partition, choose consistency or availability", [
    ("CP (consistent)", ["refuse or block requests", "that can't be confirmed", "HBase, ZooKeeper, etcd,", "Spanner, MongoDB (default)"], A),
    ("AP (available)", ["answer from any replica,", "reconcile later", "Cassandra, DynamoDB,", "CouchDB, Riak"], G),
    ("PACELC", ["if Partition: A vs C", "Else: Latency vs Consistency", "most of the time there", "is no partition"], P)]),
"saga": lambda: d.flow("sg", "Saga: a chain of local transactions with compensations instead of one big transaction", [
    ("1 Order service", "create order\n(PENDING)", A), ("2 Payment service", "charge card", A), ("3 Inventory service", "reserve stock", B),
    ("Fails → compensate", "refund payment", P), ("Compensate", "cancel order", P), ("Result", "consistent again\n(eventually)", G)], cols=3),
}

SECTIONS = [
("s1", "Caching strategies, eviction, invalidation, stampede", ["cH2-1"], r"""
A **cache** keeps hot data in fast storage (memory) so most reads never reach the database. Caching is the cheapest big win in most designs, and the source of the hardest bugs.

[[svg:aside]]

[[svg:strategies]]

### Concepts

- **Where caches live**: browser, CDN, reverse proxy, application (in-process), distributed (Redis, Memcached), database buffer pool.
- **Eviction**: LRU (most common), LFU (popularity), FIFO, TTL expiry. Redis offers `allkeys-lru`, `allkeys-lfu`, `volatile-ttl`.
- **Invalidation**: on write, **delete** the key (don't update it) so the next read reloads; TTLs bound staleness if a delete is missed.
- **Cache stampede (thundering herd)**: a hot key expires and thousands of requests hit the DB at once. Fixes: a lock/single-flight so one request reloads, **stale-while-revalidate**, random TTL **jitter**, early probabilistic refresh.
- **Cache penetration**: requests for keys that don't exist always miss → cache "not found" briefly or use a Bloom filter.
- **Hot keys**: one key gets huge traffic → replicate it, or keep a local in-process copy.

```python
import json, random, time, redis
r = redis.Redis()

def get_user(uid):
    key = f"user:{uid}"
    if (hit := r.get(key)) is not None:
        return json.loads(hit)
    if not r.set(f"lock:{key}", 1, nx=True, ex=5):     # stampede guard: one loader
        time.sleep(0.05); return get_user(uid)          # others wait briefly and retry
    try:
        user = db.fetch_user(uid)
        r.set(key, json.dumps(user), ex=300 + random.randint(0, 60))   # TTL + jitter
        return user
    finally:
        r.delete(f"lock:{key}")

def update_user(uid, data):
    db.update_user(uid, data)
    r.delete(f"user:{uid}")                              # invalidate after the DB write
```

### Why / trade-offs

- Every cache trades **freshness for speed**; decide how stale each piece of data may be (profile: minutes; bank balance: never cached without care).
- Delete-after-write can still race (a reader repopulates old data between the DB write and the delete); short TTLs or a delayed second delete reduce it.

### Interview Q&A

??? Why delete the cache key on update instead of setting the new value?
Two concurrent writers can set values in the wrong order and leave a stale value forever; deleting lets the next read load the truth.
???
??? What is a cache stampede and how do you prevent it?
Many requests miss the same expired hot key and all hit the DB. Use a lock so one request reloads, serve stale while refreshing, and add TTL jitter.
???
??? Redis vs Memcached?
Redis: data structures (lists, sets, sorted sets), persistence, replication, Lua, pub/sub. Memcached: simple, multi-threaded string cache. Redis is the default choice.
???

### Traps

- Caching without TTLs (stale forever after a missed invalidation).
- Caching data that is cheap to compute or rarely read (memory cost, extra bugs).
"""),

("s2", "Design: rate limiter + unique ID generator", ["cH2-2"], r"""
Two small, very common design questions. Both are about doing something correctly **across many servers**.

### Distributed rate limiter

[[svg:rl]]

- Requirements: limit per user/IP/API key (e.g. 100 requests/min), low latency (< 1 ms overhead), works across many gateways, clear 429 responses.
- Algorithm: token bucket or sliding-window counter (L3 section 4 compares them).
- Store counters in Redis; make check-and-update **atomic** with a Lua script (or `INCR` + `EXPIRE` for a fixed window).
- Where: in the API gateway or as middleware, before business logic.
- Scale: shard Redis by key; for huge traffic, allow small local budgets per gateway and sync periodically (slightly approximate, much faster).

```lua
-- Fixed-window limiter in Redis: KEYS[1] = "rl:{user}:{minute}", ARGV[1] = limit
local n = redis.call("INCR", KEYS[1])
if n == 1 then redis.call("EXPIRE", KEYS[1], 60) end
return n <= tonumber(ARGV[1])
```

### Unique ID generator

| Option | Pros | Cons |
| --- | --- | --- |
| DB auto-increment | Simple, ordered | Single writer bottleneck; ids leak volume |
| UUID v4 | No coordination | 128-bit, random (bad B-tree locality), not sortable |
| UUID v7 / ULID | Time-ordered, no coordination | 128-bit |
| Ticket server / ranges | Short ids | Central dependency (mitigate with ranges) |
| **Snowflake** | 64-bit, time-sortable, local | Needs unique worker ids, clock-skew handling |

[[svg:snow]]

```python
import threading, time

class Snowflake:
    EPOCH = 1_700_000_000_000          # custom epoch in ms

    def __init__(self, worker_id: int):
        assert 0 <= worker_id < 1024
        self.worker, self.seq, self.last = worker_id, 0, -1
        self.lock = threading.Lock()

    def next_id(self) -> int:
        with self.lock:
            now = int(time.time() * 1000)
            if now < self.last:
                raise RuntimeError("clock moved backwards")
            if now == self.last:
                self.seq = (self.seq + 1) & 0xFFF
                if self.seq == 0:                       # 4,096 used this ms: wait
                    while now <= self.last: now = int(time.time() * 1000)
            else:
                self.seq = 0
            self.last = now
            return ((now - self.EPOCH) << 22) | (self.worker << 12) | self.seq
```

### Interview Q&A

??? Why must the rate-limit check be atomic?
Two gateways could both read "99 used", both allow, and both write 100: the limit is exceeded. INCR or a Lua script makes read-and-update one step.
???
??? Why are Snowflake IDs roughly sortable by time?
The timestamp occupies the high bits, so later IDs are larger (across workers, within clock skew).
???
??? What happens if a server's clock goes backwards?
It could generate duplicate IDs; Snowflake refuses (or waits) until the clock catches up.
???

### Traps

- Rate-limiting in each server's memory only (limits multiply by server count).
- Random UUIDv4 primary keys on large tables (index fragmentation).
"""),

("s3", "Databases at scale: SQL vs NoSQL, replication, sharding", ["cH2-3"], r"""
Once one database server isn't enough, you **replicate** (copies for reads and failover) and eventually **shard** (split data across servers). The database type decides how painful that is.

### SQL vs NoSQL

| Type | Examples | Good at | Weak at |
| --- | --- | --- | --- |
| Relational (SQL) | Postgres, MySQL | Joins, transactions, constraints, ad-hoc queries | Horizontal write scaling (needs sharding work) |
| Key-value | Redis, DynamoDB | Simple lookups at huge scale | Queries beyond the key |
| Document | MongoDB, Firestore | Flexible nested records | Cross-document joins/transactions (limited) |
| Wide-column | Cassandra, ScyllaDB, HBase | Massive writes, time series, known queries | Ad-hoc queries, strong consistency (tunable) |
| Graph | Neo4j | Relationships many hops deep | Bulk analytics |
| Search | Elasticsearch, OpenSearch | Full-text, filters, ranking | Being the source of truth |

Default: **start with Postgres**; pick NoSQL for a specific access pattern at a scale SQL struggles with.

### Replication

[[svg:repl]]

- **Leader–follower**: simple; followers serve reads and take over on failure (failover).
- **Multi-leader**: writes in several regions; needs conflict resolution (last-write-wins, CRDTs).
- **Leaderless** (Dynamo, Cassandra): any replica accepts writes; quorums keep it consistent enough (section 4).

### Sharding (partitioning)

[[svg:shard]]

| Strategy | How | Risk |
| --- | --- | --- |
| Range | user_id 1–1M → shard 0 … | Hot ranges (new users all on the last shard) |
| Hash | hash(key) % N | Resharding moves almost everything → use consistent hashing |
| Directory / lookup | table maps key → shard | The lookup service must be fast and available |
| Geo / tenant | by country or customer | Uneven sizes |

- Cross-shard queries and transactions are expensive: choose a key so most operations touch one shard (shard chat messages by conversation_id, orders by user_id).
- **Hot partitions** (a celebrity) need special handling: split the key, add a random suffix, or cache.

### Interview Q&A

??? When would you choose Cassandra over Postgres?
Very high write throughput across many nodes, multi-region availability, and queries known up front (e.g. messages by conversation and time). Not for complex joins or strict transactions.
???
??? What is replication lag and how does it show up?
Followers apply changes after the leader; a user who writes then reads from a follower may not see their own write. Fix with read-your-writes routing or sync replication for that data.
???
??? How do you choose a shard key?
High cardinality, even load, and present in most queries so they hit one shard; avoid keys that grow monotonically under range sharding.
???

### Traps

- "NoSQL because it scales" with no access-pattern reasoning.
- Sharding before trying indexes, caching and read replicas.
"""),

("s4", "Design: key-value store", ["cH2-4"], r"""
**Design a distributed key-value store** (DynamoDB / Cassandra style): `put(key, value)`, `get(key)`; huge data, always writable, tunable consistency.

[[svg:kv]]

### Building blocks

- **Partitioning**: consistent hashing with virtual nodes spreads keys and makes adding nodes move only ~1/N of the data (H3 section 3).
- **Replication**: each key is stored on the next N nodes clockwise on the ring (its **preference list**), ideally in different racks/AZs.
- **Quorums**: write to N, wait for W acks; read from R. **R + W > N** gives overlap so a read sees the latest acknowledged write. N=3, W=2, R=2 is the common setting; W=1, R=1 favours latency and availability.
- **Versioning + conflicts**: concurrent writes on different replicas → vector clocks or last-write-wins timestamps; clients or the store resolve.
- **Failure handling**:
  - **Sloppy quorum + hinted handoff**: if a replica is down, another node stores the write with a hint and forwards it later.
  - **Read repair**: a read that sees stale replicas fixes them.
  - **Anti-entropy**: background sync using **Merkle trees** to find differing ranges cheaply.
  - **Gossip** protocol to share membership and detect failures.
- **Storage engine per node**: write to a commit log + **memtable**; flush to sorted **SSTables**; compaction merges them; **Bloom filters** skip SSTables that can't contain a key (LSM tree, C4 section 4).

```text
Write path on one node: commit log (durable) → memtable (memory, sorted) → flush to SSTable
Read path: memtable → Bloom filter says "maybe" → check SSTables newest to oldest
```

### Why / trade-offs

- This design chooses **availability and partition tolerance** (AP) and offers tunable consistency per request.
- Strong consistency on every request (W = N) makes writes fail whenever one replica is down.

### Interview Q&A

??? N = 3. Which W and R give strong-ish consistency, and which favour speed?
W = 2, R = 2 (R + W > N) overlaps reads with writes. W = 1, R = 1 is fastest and most available but can return stale data.
???
??? What is hinted handoff?
When a target replica is down, a neighbour accepts the write with a note and delivers it when the replica recovers, so writes stay available.
???
??? Why Merkle trees for anti-entropy?
Comparing tree hashes finds which key ranges differ between replicas without sending all the data.
???

### Traps

- Forgetting how conflicts are resolved after concurrent writes.
- Modulo hashing for placement (adding a node reshuffles everything).
"""),

("s5", "CAP, PACELC, consistency models, quorums, 2PC / saga", ["cH2-5"], r"""
Distributed data forces trade-offs between consistency, availability and latency. These terms let you state your choice precisely.

[[svg:cap]]

### Concepts

- **CAP**: when the network **partitions**, a system must choose **consistency** (refuse some requests) or **availability** (answer, possibly stale). Without a partition you can have both.
- **PACELC**: if Partition → A or C; Else → Latency or Consistency. Captures the everyday trade-off.
- **Consistency models** (strongest → weakest):
  - **Linearizable (strong)**: every read sees the latest write, as if one copy.
  - **Sequential / causal**: everyone sees causally related writes in order (a reply never before its question).
  - **Read-your-writes, monotonic reads**: per-user guarantees, cheap and often enough.
  - **Eventual**: replicas converge if writes stop.
- **Quorums**: R + W > N for overlap (section 4). **Consensus** (Raft, Paxos) elects a leader and replicates a log so a majority agrees; used by etcd, ZooKeeper, CockroachDB.
- **Distributed transactions**:
  - **Two-phase commit (2PC)**: coordinator asks everyone to *prepare*, then *commit*. Atomic, but blocks if the coordinator dies, and is slow across services.
  - **Saga**: a sequence of local transactions, each with a **compensating action** to undo it. Orchestrated (central coordinator) or choreographed (events).
  - **Outbox pattern**: write the business row and an "event to publish" row in one local transaction; a relay publishes it, so DB and message queue never disagree.

[[svg:saga]]

### Why / trade-offs

- Payments and inventory need strong guarantees on their critical rows; likes, views and feeds are fine eventually consistent.
- Sagas give availability and loose coupling at the cost of intermediate states that users may see (an order "pending").

### Interview Q&A

??? Explain CAP with an example.
Two data centres lose their link. A bank account system refuses writes in one of them (CP) so balances never diverge; a social feed keeps accepting posts in both (AP) and merges later.
???
??? 2PC vs saga?
2PC gives atomic commit across participants but blocks on coordinator failure and holds locks; sagas avoid locks and blocking but need compensations and accept temporary inconsistency.
???
??? What is the outbox pattern for?
Atomically saving a change and the event announcing it, so you never publish an event for a rolled-back change or lose an event for a committed one.
???

### Traps

- Saying "we choose CA": partitions happen, so the real choice is during a partition.
- Using 2PC across microservices owned by different teams.
"""),
]

SHORT = {
"s1": ["Cache-aside: read cache → miss → DB → set with TTL. On write: DB then DELETE key.", "Eviction: LRU / LFU / TTL.", "Stampede: lock/single-flight, stale-while-revalidate, TTL jitter.", "Penetration: cache 'not found' or Bloom filter. Hot key: replicate/local copy."],
"s2": ["Rate limiter: atomic Redis Lua / INCR+EXPIRE in the gateway; 429 + Retry-After.", "Snowflake: 41-bit ms time | 10-bit worker | 12-bit sequence.", "UUIDv4 random (bad index locality); v7/ULID time-ordered.", "ID ranges per server avoid a central counter per request."],
"s3": ["Default Postgres; NoSQL for a specific access pattern at scale.", "Leader–follower: reads on followers, lag → read-your-writes issue.", "Shard key: high cardinality, even load, in most queries.", "Hash % N reshuffles everything → consistent hashing."],
"s4": ["Ring + virtual nodes; N replicas on the preference list.", "R + W > N → reads overlap the latest write (N3 W2 R2).", "Hinted handoff, read repair, Merkle anti-entropy, gossip.", "LSM per node: commit log → memtable → SSTables + Bloom filters."],
"s5": ["CAP: during a partition, pick C or A. PACELC: else latency vs consistency.", "Linearizable > causal > read-your-writes > eventual.", "Raft/Paxos = majority consensus.", "2PC blocks; saga = local txns + compensations; outbox = DB + event atomically."],
}

QUIZ = [
("In cache-aside, what should a write do to the cache?", ["Set the new value", "Delete the key", "Nothing"], 1, "Delete avoids out-of-order stale values."),
("A hot key expires and 10k requests hit the DB at once. Name it.", ["Cache penetration", "Cache stampede", "Write-back"], 1, "Fix with a single loader + jitter."),
("Which write strategy risks losing data if the cache node crashes?", ["Write-through", "Write-back", "Cache-aside"], 1, "The DB is updated later."),
("Why make the rate-limit counter update atomic?", ["Speed", "So concurrent gateways can't both pass the limit", "Redis requires it"], 1, "Read-then-write races."),
("In a Snowflake ID, which part makes IDs time-sortable?", ["Sequence bits", "High-order timestamp bits", "Worker id"], 1, "Time is in the top bits."),
("A user updates their profile, refreshes, and sees the old one. Likely cause?", ["Sharding", "Replication lag on a follower read", "CDN purge"], 1, "Read-your-writes problem."),
("Range sharding by signup date mainly risks…", ["Hot shards", "Too many joins", "No replication"], 0, "New users all land on the newest shard."),
("Adding a node with hash(key) % N placement moves…", ["~1/N of keys", "Most keys", "No keys"], 1, "That's why consistent hashing exists."),
("N = 3. Which setting guarantees reads overlap the latest write?", ["W = 1, R = 1", "W = 2, R = 2", "W = 1, R = 2"], 1, "R + W > N."),
("Which mechanism fixes stale replicas during normal reads?", ["Read repair", "Hinted handoff", "Bloom filter"], 0, "Reads update stale copies."),
("During a network partition, a CP system…", ["Keeps accepting all writes", "Refuses requests it can't make consistent", "Ignores the partition"], 1, "It gives up availability."),
("Order → payment → inventory across services; inventory fails. The saga…", ["Rolls back with 2PC", "Runs compensations: refund, cancel order", "Leaves it"], 1, "Compensating actions undo earlier steps."),
]

HANDS = [
("Cache-aside lab", "Add Redis cache-aside to your URL shortener; measure p50/p99 with and without the cache; then simulate a stampede (expire a hot key under load) and add the lock.", "90 min"),
("Redis rate limiter", "Implement the Lua token bucket in Redis; hit it from 2 FastAPI instances and show the limit holds globally.", "60 min"),
("Snowflake", "Implement and test the generator: 1M IDs from 4 threads, assert unique and increasing per worker.", "30 min"),
("Design write-up: KV store", "One page + diagram: partitioning, replication, quorum settings, failure handling. Explain it aloud in 10 minutes.", "60 min"),
]

READ = [
("Redis docs: client-side caching + eviction", "https://redis.io/docs/latest/develop/reference/eviction/", "1", "Eviction policies"),
("AWS: Caching best practices", "https://aws.amazon.com/caching/best-practices/", "1", "Whole page"),
("Twitter Snowflake (archived repo)", "https://github.com/twitter-archive/snowflake", "2", "README"),
("Amazon Dynamo paper (2007)", "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf", "4", "Sections 4–5"),
("Martin Kleppmann: Please stop calling databases CP or AP", "https://martin.kleppmann.com/2015/05/11/please-stop-calling-databases-cp-or-ap.html", "5", "Blog post"),
("microservices.io: Saga pattern", "https://microservices.io/patterns/data/saga.html", "5", "Plus the Transactional outbox page"),
]

TOPIC = {"id": "H2", "title": "HLD: caching + data", "sec": "H2", "map": "map", "quizItem": None,
         "intro": "About 16 h. Make reads fast (caching), handle more data (replication, sharding, NoSQL), and stay correct across machines (quorums, CAP, sagas). Two designs: rate limiter + ID generator, and a key-value store. Pass mark: 10/12.",
         "handsIntro": "Extend your URL shortener with Redis caching and a rate limiter; keep design write-ups in your <code>hld</code> folder.",
         "extra": "<i>Designing Data-Intensive Applications</i> (Kleppmann) ch. 5, 6, 7, 9 is the deep reference for this topic."}
