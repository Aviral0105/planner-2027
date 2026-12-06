"""C4 · DBMS."""
import notes_svg as d

A, P = "acc", "plain"

SVG = {
"map": lambda: d.cards("c4map", "C4 in one picture: design the tables, store them, run queries, keep them correct", [
    ("Design", ["1 Keys + relational model", "2 ER → tables", "3 Normalisation"], A),
    ("Store + run", ["4 Storage + indexing", "5 How queries run"], A),
    ("Correctness", ["6 Transactions + ACID", "7 Isolation, locks, MVCC", "8 Recovery (WAL)"], A)]),
"keys": lambda: d.cards("keys", "Every key is a set of columns; they differ in what they guarantee", [
    ("Super key", ["Any column set that", "identifies a row", "{id}, {id, name}", "{email, phone}"], P),
    ("Candidate key", ["A minimal super key", "(drop any column →", "no longer unique)", "{id}, {email}"], A),
    ("Primary key", ["The candidate key", "you choose", "NOT NULL + unique", "one per table"], "good"),
    ("Foreign key", ["Column referencing", "another table's key", "keeps links valid", "ON DELETE CASCADE…"], P)]),
"er": lambda: d.arch("er4", "ER → tables: 1:N puts a foreign key on the many side; M:N needs a join table", {
    "stu": (120, 100, 170, 56, "Student", "id, name", A), "enr": (380, 100, 200, 56, "Enrollment (join table)", "student_id, course_id, grade", "good"),
    "crs": (640, 100, 170, 56, "Course", "id, title, dept_id", A), "dep": (640, 230, 170, 56, "Department", "id, name", P)},
    [("stu", "enr", "1 : N"), ("crs", "enr", "1 : N"), ("dep", "crs", "1 : N (course.dept_id)")], 270,
    ["Student ↔ Course is M:N, so it becomes two 1:N links through Enrollment. Attributes of the relationship (grade) live there."]),
"norm": lambda: d.flow("norm", "Normalisation splits a table until every fact is stored once", [
    ("Unnormalised", "orders(id, customer,\ncity, items='pen,ink')", "bad"), ("1NF", "atomic values: one\nitem per row", P), ("2NF", "no partial dependency\non part of a composite key", P),
    ("3NF", "no transitive dependency\n(non-key → non-key)", P), ("BCNF", "every determinant\nis a candidate key", "good"), ("Result", "customers, orders,\norder_items tables", A)], cols=3),
"storage": lambda: d.cards("stor", "Index structures: B+ tree is the default; hash only for equality", [
    ("B+ tree", ["sorted, balanced, fan-out ~100s", "equality + range + ORDER BY", "3–4 levels for millions", "default everywhere"], "good"),
    ("Hash index", ["key → bucket", "O(1) equality lookups", "no ranges, no sorting", "Postgres HASH, memory DBs"], P),
    ("Clustered", ["table rows stored in", "key order (InnoDB PK)", "one per table", "range scans are cheap"], A),
    ("Non-clustered", ["separate structure", "→ points to rows", "many per table", "extra lookup per row"], A)]),
"joinalg": lambda: d.cards("ja", "Three join algorithms; the planner picks by size, indexes and sort order", [
    ("Nested loop", ["for each row in outer:", "  find matches in inner", "great: small outer +", "index on inner", "worst: O(n × m)"], P),
    ("Hash join", ["build hash table on", "the smaller input,", "probe with the other", "equality joins only", "O(n + m), needs memory"], "good"),
    ("Sort-merge join", ["sort both on the key,", "walk them together", "good when inputs are", "already sorted (indexes)", "O(n log n + m log m)"], A)]),
"txn": lambda: d.arch("txs", "A transaction ends in exactly one of two ways: committed or aborted", {
    "act": (110, 120, 130, 44, "Active", None, A), "pc": (330, 120, 170, 44, "Partially committed", None, P), "com": (560, 120, 140, 44, "Committed", None, "good"),
    "fail": (330, 240, 130, 44, "Failed", None, "bad"), "ab": (560, 240, 140, 44, "Aborted", None, "bad")},
    [("act", "pc", "done"), ("pc", "com", "log flushed"), ("act", "fail", "error"), ("pc", "fail", "can't commit"), ("fail", "ab", "rollback")], 280),
"lost": lambda: d.gantt("lu", "Lost update: two transactions read the same balance, the second write wins", [
    ("T1", [(0, 1, "read 100", P), (2, 3, "write 100 − 30 = 70", A)]),
    ("T2", [(1, 2, "read 100", P), (3, 4, "write 100 + 50 = 150", "bad")])],
    4, 1, ["Correct result is 120. Fixes: SELECT ... FOR UPDATE, an atomic UPDATE balance = balance + 50, a version column, or SERIALIZABLE."]),
"mvcc": lambda: d.arch("mvcc", "MVCC: writers make new row versions; each reader sees the snapshot from its start", {
    "v1": (130, 100, 190, 56, "Row v1: balance 100", "created by txn 10", P), "v2": (380, 100, 190, 56, "Row v2: balance 150", "created by txn 20", A),
    "r": (130, 230, 190, 56, "Reader (snapshot at 15)", "sees v1 = 100", "good"), "w": (380, 230, 190, 56, "Reader (snapshot at 25)", "sees v2 = 150", "good"),
    "vac": (630, 100, 170, 56, "VACUUM / purge", "removes versions no\nsnapshot can see", P)},
    [("v1", "v2", "update"), ("r", "v1", ""), ("w", "v2", ""), ("v2", "vac", "old v1 later")], 290,
    ["Readers never block writers and writers never block readers. Two writers on the same row still conflict."]),
"wal": lambda: d.flow("wal", "Write-ahead logging: the log hits disk before the data page does", [
    ("UPDATE", "change page in the\nbuffer pool (memory)", P), ("Log record", "append redo info to\nthe WAL buffer", A), ("COMMIT", "fsync WAL to disk\n(sequential, fast)", "good"),
    ("Later", "checkpoint writes dirty\npages to data files", P), ("Crash", "memory lost", "bad"), ("Recovery", "replay WAL from last\ncheckpoint (redo)", "good")], cols=3),
}

SECTIONS = [
("s1", "Keys + relational model", ["cC4-1"], r"""
The relational model stores data in **relations** (tables) of **tuples** (rows) with typed **attributes** (columns). Keys are how rows are identified and linked.

[[svg:keys]]

### Concepts

- **Super key** ⊇ **candidate key** (minimal) → one chosen as **primary key**; the others are **alternate keys**.
- **Composite key**: more than one column (`(student_id, course_id)`).
- **Surrogate key** (auto-increment id, UUID) vs **natural key** (email, PAN). Surrogates don't change when business data changes.
- **Foreign key**: a column referencing another table's key. Enforces **referential integrity**; `ON DELETE CASCADE / SET NULL / RESTRICT` decides what happens when the parent goes.
- **Integrity constraints**: domain (types, CHECK), entity (PK not null), referential (FK), unique.
- **Relational algebra** (what SQL is built on): select σ, project π, join ⋈, union ∪, difference −, rename ρ.

```sql
CREATE TABLE users (
  id BIGSERIAL PRIMARY KEY,                -- surrogate primary key
  email TEXT NOT NULL UNIQUE,              -- candidate (alternate) key
  age INT CHECK (age >= 13));
CREATE TABLE posts (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE);
```

### Why / trade-offs

- Surrogate keys are stable and compact; natural keys avoid an extra unique index but break when "unique" business data turns out not to be.
- UUID keys avoid coordination across services but are larger and, if random (v4), fragment B+ tree inserts; time-ordered UUIDv7 fixes that.

### Interview Q&A

??? Candidate key vs primary key?
Every minimal unique column set is a candidate key; the primary key is the one you pick. The rest stay as UNIQUE constraints.
???
??? Can a foreign key be NULL?
Yes, unless declared NOT NULL; NULL means "no related row".
???
??? Surrogate vs natural key?
Surrogate: system-generated, meaningless, never changes. Natural: real-world unique value. Prefer surrogates for PKs and keep natural keys UNIQUE.
???

### Traps

- Calling any unique column a "primary key".
- Forgetting an index on foreign-key columns: joins and cascaded deletes become slow (Postgres doesn't create it automatically).
"""),

("s2", "ER modeling → tables", ["cC4-2"], r"""
An **ER diagram** models entities (things), attributes and relationships with cardinality. Turning it into tables follows fixed rules.

[[svg:er]]

### Concepts

| ER element | Becomes |
| --- | --- |
| Strong entity | A table with its own PK |
| Weak entity (no key of its own, e.g. OrderItem) | A table whose PK includes the owner's key |
| 1:1 relationship | FK (with UNIQUE) on either side, often merged |
| 1:N relationship | FK on the **N** side |
| M:N relationship | A **join table** with both FKs as a composite PK |
| Multivalued attribute (phone numbers) | Its own table |
| Derived attribute (age from DOB) | Not stored; computed |
| Generalisation (Employee → Manager, Engineer) | One table + type column, a table per subtype, or both |

- **Participation**: total (every order must have a customer → NOT NULL FK) or partial.

### Why / trade-offs

- Join tables are the only correct way to store M:N; a comma-separated list of ids breaks 1NF, indexing and FKs.
- For inheritance, a single table with a type column is fastest to query but leaves many NULL columns; separate tables are cleaner but need joins.

### Interview Q&A

??? Design tables for students, courses and grades.
students(id, name), courses(id, title), enrollments(student_id, course_id, grade, PK(student_id, course_id)) with FKs to both.
???
??? Where does the FK go in a 1:N relationship?
On the N side: each order row stores customer_id.
???
??? What is a weak entity?
An entity identified only together with its owner, e.g. a line item numbered 1, 2, 3 within an order; its PK is (order_id, line_no).
???

### Traps

- Putting a list of ids in one column instead of a join table.
- Storing derived values (totals, ages) that then drift out of sync.
"""),

("s3", "Normalisation: 1NF → BCNF, functional dependencies", ["cC4-3"], r"""
Normalisation removes **redundancy**, so each fact is stored once and **update, insert and delete anomalies** disappear.

[[svg:norm]]

### Concepts

- **Functional dependency (FD)** X → Y: rows that agree on X agree on Y (`student_id → name`).
- **Closure** X⁺: every attribute X determines. X is a key if X⁺ is the whole table.
- **1NF**: atomic values, no repeating groups.
- **2NF**: 1NF + no non-key attribute depends on **part** of a composite key.
- **3NF**: 2NF + no non-key attribute depends on another non-key attribute (no **transitive** dependency).
- **BCNF**: for every FD X → Y, X is a super key. Stricter than 3NF.
- Decompositions should be **lossless** (join gives back the original) and ideally **dependency-preserving**.

Worked example: `enrollment(student_id, course_id, student_name, course_title, instructor, instructor_phone, grade)` with key (student_id, course_id).

| Problem | FD | Fix |
| --- | --- | --- |
| Partial dependency (breaks 2NF) | student_id → student_name; course_id → course_title, instructor | Move to students(...) and courses(...) |
| Transitive dependency (breaks 3NF) | instructor → instructor_phone | Move to instructors(name, phone) |
| Left in enrollment | (student_id, course_id) → grade | Fine: depends on the whole key |

```text
Closure example: R(A, B, C, D), FDs: A → B, B → C, C → D
A+ = {A, B, C, D}  → A is a candidate key
B+ = {B, C, D}     → B is not a key
```

### Why / trade-offs

- Normalised schemas are easy to keep correct (one place to update).
- **Denormalisation** (copying data to avoid joins) speeds reads in analytics and high-traffic apps, at the cost of keeping copies in sync. Normalise first, denormalise deliberately.

### Interview Q&A

??? What anomalies does normalisation prevent?
Update (change a phone in many rows, miss one), insert (can't add an instructor without a course), delete (deleting the last course loses the instructor).
???
??? 3NF vs BCNF?
3NF allows X → Y where Y is part of a candidate key even if X isn't a super key; BCNF does not. BCNF may lose dependency preservation.
???
??? When would you denormalise?
Read-heavy paths where joins are the bottleneck: dashboards, feeds, analytics tables, caches of counts.
???

### Traps

- Saying "3NF = no duplicate rows".
- Forgetting to check the closure before calling something a key.
"""),

("s4", "Storage + indexing: B+ trees, hash, clustered vs non-clustered", ["cC4-4"], r"""
Databases store tables in fixed-size **pages** (8 KB in Postgres, 16 KB in InnoDB) on disk, cache them in a **buffer pool**, and use **indexes** to avoid reading pages they don't need.

[[svg:storage]]

### Concepts

- **Heap file**: rows in no particular order (Postgres tables). **Clustered / index-organised**: rows stored inside the primary-key B+ tree (InnoDB).
- **B+ tree**: all values in leaves, leaves linked for range scans, internal nodes hold only keys → high fan-out, so 3–4 levels cover millions of rows.
- **B tree vs B+ tree**: B trees store data in internal nodes too; B+ trees keep internal nodes small and make range scans a leaf walk.
- **Hash index**: O(1) equality, no range queries.
- **Secondary index in InnoDB** stores the primary key, so a lookup is: secondary tree → PK → clustered tree.
- **Covering index**: contains all columns a query needs → no table access.
- **LSM tree** (RocksDB, Cassandra): buffer writes in memory, flush sorted files, merge in background. Faster writes, slower reads than B+ trees.

### Why / trade-offs

- Disk (and even SSD) reads happen a page at a time, so the goal is fewest page reads: that is why trees are wide and shallow.
- Every index speeds some reads and slows every write.
- B+ trees favour read-heavy OLTP; LSM trees favour write-heavy workloads (logs, time series).

### Interview Q&A

??? Why do databases use B+ trees rather than binary search trees?
A BST is deep (~20 levels for a million rows), each level a random disk read. A B+ tree node fills a page with hundreds of keys, so it is 3–4 levels deep.
???
??? Clustered vs non-clustered index?
Clustered: the table's rows are physically ordered by that key; only one per table. Non-clustered: a separate sorted structure pointing to the rows; many allowed.
???
??? When is a hash index better than a B+ tree?
Pure equality lookups on a high-cardinality key with no range or ORDER BY needs.
???

### Traps

- Saying an index always speeds a query: low-selectivity filters still scan.
- Random UUIDv4 as a clustered PK: inserts land all over the tree (page splits).
"""),

("s5", "How queries and joins run", ["cC4-5"], r"""
A query goes **parse → rewrite → plan (optimise) → execute**. The optimiser estimates costs from table statistics and picks scan methods, join order and join algorithms.

[[svg:joinalg]]

### Concepts

- **Cost-based optimiser**: estimates rows per step from statistics (row counts, histograms, distinct values).
- **Join order** matters: joining the two smallest results first keeps intermediate sizes small.
- **Predicate pushdown**: apply filters as early as possible.
- **Execution model**: plans are trees of operators; most databases pull rows up the tree one at a time (iterator model).
- When estimates are wrong (stale stats, correlated columns), plans go bad: refresh with `ANALYZE`.

```text
Hash join of orders (1M rows) and employees (5k rows) on emp_id
1. Build: hash table of employees by id       (5k entries, fits in memory)
2. Probe: for each order, look up emp_id      (1M O(1) probes)
Cost ≈ 1M + 5k, versus 1M × 5k for a naive nested loop
```

### Why / trade-offs

- Nested loop wins for tiny outer inputs with an index on the inner table (typical OLTP lookups).
- Hash join wins for big unsorted equality joins (analytics), if memory allows.
- Merge join wins when both sides are already sorted (e.g. by indexes).

### Interview Q&A

??? What does a query optimiser do?
Generates candidate plans (scan methods, join orders, algorithms), estimates their cost from statistics, and picks the cheapest.
???
??? When is a nested-loop join a good choice?
When the outer input is small and the inner side has an index on the join key.
???
??? Why might the same query suddenly get slow?
Data grew or changed and statistics are stale, so the optimiser picks a bad plan; or a parameter value with very different selectivity.
???

### Traps

- Assuming the join order you write is the order executed.
- Forgetting hash joins can't do range conditions (`a.x < b.y`).
"""),

("s6", "Transactions + ACID", ["cC4-6"], r"""
A **transaction** groups statements into one unit of work: all of it happens, or none of it does.

[[svg:txn]]

### Concepts

- **Atomicity**: all or nothing (rollback on failure). Implemented with the log (undo).
- **Consistency**: constraints hold before and after (FKs, CHECKs, your invariants).
- **Isolation**: concurrent transactions don't see each other's partial work (section 7).
- **Durability**: once committed, it survives crashes. Implemented by flushing the WAL (section 8).

```sql
BEGIN;
UPDATE accounts SET balance = balance - 500 WHERE id = 1;
UPDATE accounts SET balance = balance + 500 WHERE id = 2;
-- if anything fails: ROLLBACK;
COMMIT;
```

```python
# Python + psycopg: the `with conn` block commits, or rolls back on an exception
with conn:
    with conn.cursor() as cur:
        cur.execute("UPDATE accounts SET balance = balance - %s WHERE id = %s", (500, 1))
        cur.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (500, 2))
```

### Why / trade-offs

- Without atomicity, a crash between the two updates destroys ₹500.
- Long transactions hold locks and old row versions: keep them short, and never wait for user input or a network call inside one.
- Across services there is no single ACID transaction: use the saga pattern or outbox pattern (H2).

### Interview Q&A

??? Explain ACID with a bank transfer.
A: both updates or neither. C: total money unchanged, balance ≥ 0. I: another transfer doesn't see half of this one. D: after COMMIT returns, a power cut won't undo it.
???
??? How is atomicity implemented?
With a log: undo information lets the database roll back partial changes; in MVCC systems uncommitted versions are simply never made visible.
???
??? What is a savepoint?
A marker inside a transaction you can roll back to without aborting the whole transaction.
???

### Traps

- Thinking autocommit mode gives multi-statement atomicity (each statement is its own transaction).
- Calling an external API inside a DB transaction: you can't roll the API call back.
"""),

("s7", "Isolation levels, locking, MVCC", ["cC4-7"], r"""
Isolation levels trade correctness for concurrency by allowing (or preventing) specific **anomalies**.

[[svg:lost]]

### Concepts

| Anomaly | What happens |
| --- | --- |
| Dirty read | Read another transaction's uncommitted data |
| Non-repeatable read | Re-read a row and get a different value |
| Phantom read | Re-run a range query and get new rows |
| Lost update | Two read-modify-writes, one overwrites the other |
| Write skew | Two transactions read overlapping data and write different rows, breaking an invariant (both doctors go off call) |

| Level | Dirty | Non-repeatable | Phantom | Notes |
| --- | --- | --- | --- | --- |
| Read uncommitted | possible | possible | possible | Postgres treats it as read committed |
| Read committed | prevented | possible | possible | Postgres default |
| Repeatable read | prevented | prevented | possible in the SQL standard | MySQL InnoDB default; Postgres RR is snapshot isolation (no phantoms) |
| Serializable | prevented | prevented | prevented | Same result as some serial order |

- **Two-phase locking (2PL)**: growing phase (acquire), shrinking phase (release); strict 2PL holds write locks until commit. Gives serializability, with blocking and deadlocks.
- **Shared (S) vs exclusive (X) locks**; row vs table locks; `SELECT ... FOR UPDATE` takes row locks.
- **MVCC**: keep multiple versions; each transaction reads a snapshot.

[[svg:mvcc]]

- **Optimistic concurrency**: read a version number, `UPDATE ... WHERE id = ? AND version = ?`; if 0 rows changed, retry.

```sql
-- Pessimistic: lock the row while deciding
BEGIN;
SELECT balance FROM accounts WHERE id = 1 FOR UPDATE;
UPDATE accounts SET balance = balance - 30 WHERE id = 1;
COMMIT;

-- Optimistic: detect conflicts instead of locking
UPDATE accounts SET balance = 70, version = version + 1
WHERE id = 1 AND version = 7;      -- 0 rows updated → someone else won, retry
```

### Why / trade-offs

- Higher isolation = fewer anomalies but more blocking/aborts. Most apps run read committed and fix hot spots with `FOR UPDATE` or atomic updates.
- Optimistic locking suits low-contention data (profiles); pessimistic suits hot rows (inventory, seats).

### Interview Q&A

??? How do you prevent a lost update?
Atomic `UPDATE ... SET x = x + 1`, `SELECT ... FOR UPDATE`, an optimistic version column, or SERIALIZABLE isolation.
???
??? What is MVCC and why do Postgres/MySQL use it?
Multi-version concurrency control: updates create new row versions and readers use a snapshot, so reads don't block writes and writes don't block reads.
???
??? Repeatable read vs serializable?
Repeatable read keeps rows you read stable; serializable additionally prevents phantoms and write skew, making the result equal to some serial order.
???

### Traps

- Assuming the default level prevents lost updates (read committed doesn't).
- Retrying a serialization failure is the application's job: catch it and re-run the transaction.
"""),

("s8", "Recovery: write-ahead log", ["cC4-8"], r"""
**Write-ahead logging (WAL)**: before a changed data page is written to disk, the log record describing the change must already be on disk. Commit only waits for the log.

[[svg:wal]]

### Concepts

- **Buffer pool**: pages are changed in memory; writing them back happens later.
- **Log record**: transaction id, page, before/after (undo/redo) info, LSN (log sequence number).
- **Commit** = the commit record is flushed (`fsync`) to the log. Sequential appends are fast.
- **Checkpoint**: periodically flush dirty pages and note the position, so recovery starts from there.
- **ARIES recovery**: (1) analysis: find active transactions and dirty pages at the crash; (2) redo: replay history from the checkpoint; (3) undo: roll back transactions that never committed.
- **Steal / no-force**: the buffer pool may write uncommitted pages (steal → needs undo) and need not write pages at commit (no-force → needs redo).
- The WAL also feeds **replication** (replicas replay it) and **point-in-time recovery**.

### Why / trade-offs

- Writing the log sequentially at commit is much cheaper than writing every changed page randomly.
- `synchronous_commit = off` (Postgres) commits before the fsync: faster, but a crash can lose the last few hundred ms of commits.

### Interview Q&A

??? How does a database guarantee durability without writing every page at commit?
It flushes the WAL at commit; after a crash it replays the log to rebuild any pages that weren't written.
???
??? What is a checkpoint for?
To bound recovery time: pages before the checkpoint are known to be on disk, so replay starts there.
???
??? What are redo and undo?
Redo re-applies committed changes missing from data pages; undo reverts changes of transactions that didn't commit.
???

### Traps

- Saying "durable = written to the data file".
- Ignoring that disks with write caches can lie about fsync (why databases need proper hardware settings).
"""),
]

SHORT = {
"s1": ["Super ⊇ candidate (minimal) → primary (chosen). Others = alternate keys.",
       "FK = referential integrity; ON DELETE CASCADE / SET NULL / RESTRICT.",
       "Surrogate PK (stable) + UNIQUE natural key.",
       "Index your FK columns."],
"s2": ["1:N → FK on the N side. M:N → join table with composite PK.",
       "Weak entity → PK includes owner's key.",
       "Multivalued attribute → own table. Derived → don't store.",
       "Never store id lists in one column."],
"s3": ["FD X → Y. Closure X⁺ = all X determines; key if X⁺ = all columns.",
       "2NF: no partial dependency. 3NF: no transitive. BCNF: every determinant is a super key.",
       "Normalisation kills update/insert/delete anomalies.",
       "Denormalise deliberately for read-heavy paths."],
"s4": ["Pages + buffer pool. Goal: fewest page reads.",
       "B+ tree: data in linked leaves, 3–4 levels, ranges OK.",
       "Hash: equality only. Clustered: rows in key order, one per table.",
       "LSM trees: fast writes (RocksDB, Cassandra)."],
"s5": ["Parse → plan (cost-based, uses statistics) → execute.",
       "Nested loop: small outer + index. Hash join: big equality joins. Merge: sorted inputs.",
       "Push filters down; join smallest results first.",
       "Stale stats → bad plans → ANALYZE."],
"s6": ["ACID: atomic, consistent, isolated, durable.",
       "Atomicity via log/undo; durability via WAL flush at commit.",
       "Keep transactions short; no network calls inside.",
       "Across services: saga / outbox, not one transaction."],
"s7": ["Anomalies: dirty, non-repeatable, phantom, lost update, write skew.",
       "RC (Postgres default) → RR (MySQL default) → Serializable.",
       "MVCC: readers don't block writers. 2PL: lock-based serializability.",
       "Lost update fix: atomic UPDATE, FOR UPDATE, version column, SERIALIZABLE."],
"s8": ["WAL rule: log on disk before the data page.",
       "Commit = fsync the log (sequential, fast).",
       "Checkpoint bounds recovery. ARIES: analysis, redo, undo.",
       "WAL also powers replication and point-in-time recovery."],
}

QUIZ = [
("A minimal set of columns that uniquely identifies a row is a…", ["Super key", "Candidate key", "Foreign key"], 1, "Minimal + unique = candidate key."),
("Where does the foreign key go for Customer 1:N Order?", ["On customers", "On orders", "In a join table"], 1, "On the many side."),
("How do you store an M:N relationship?", ["Comma-separated ids", "A join table", "Two FKs on one side"], 1, "Join table with both FKs."),
("R(A, B, C) with A → B and B → C. What normal form is violated?", ["1NF", "2NF", "3NF"], 2, "A → B → C is a transitive dependency."),
("A non-key column depends on part of a composite key. That violates…", ["2NF", "3NF only", "BCNF only"], 0, "Partial dependency = 2NF."),
("Why are B+ trees shallow?", ["They're balanced binary trees", "Each node holds hundreds of keys (high fan-out)", "They store data in the root"], 1, "Wide nodes → 3–4 levels."),
("Which index cannot answer `WHERE price BETWEEN 10 AND 20`?", ["B+ tree", "Hash", "Clustered B+ tree"], 1, "Hash indexes have no order."),
("How many clustered indexes can a table have?", ["One", "One per column", "Unlimited"], 0, "Rows can only be physically ordered one way."),
("Best join algorithm for a 1M-row and a 5k-row table on equality, no indexes?", ["Nested loop", "Hash join", "Cross join"], 1, "Build on the small side, probe with the large."),
("Which ACID property is provided by flushing the WAL at commit?", ["Atomicity", "Consistency", "Durability"], 2, "Committed data survives crashes."),
("Postgres default isolation level?", ["Read committed", "Repeatable read", "Serializable"], 0, "MySQL InnoDB defaults to repeatable read."),
("Reading another transaction's uncommitted change is a…", ["Phantom", "Dirty read", "Lost update"], 1, "Dirty read."),
("Two `read balance → write balance + x` transactions run at once; one change vanishes. Name it.", ["Write skew", "Lost update", "Phantom"], 1, "The classic lost update."),
("With MVCC, what does a reader do when a row is being updated?", ["Waits for the lock", "Reads the version in its snapshot", "Aborts"], 1, "Readers don't block on writers."),
("During recovery, changes of transactions that never committed are…", ["Redone", "Undone", "Ignored forever on disk"], 1, "Undo rolls them back."),
]

HANDS = [
("Model a college system", "ER diagram (draw.io or paper) for students, courses, instructors, departments, enrollments; then CREATE TABLE statements with PKs, FKs and constraints.", "45 min"),
("Normalise a messy table", "Start from the enrollment table in section 3 with 10 sample rows; show each anomaly with an UPDATE/DELETE, then decompose to 3NF and prove the join gives the original rows back.", "45 min"),
("B+ tree by hand", "Insert keys 5, 15, 25, 35, 45, 55, 65, 75 into a B+ tree of order 3 on paper; show each split.", "30 min"),
("Join plans", "With 1M orders and 5k employees, run EXPLAIN ANALYZE for a join with and without an index on orders.emp_id; note which algorithm Postgres picks.", "30 min"),
("Lost update demo", "Open two psql sessions and reproduce the lost update from section 7, then fix it with FOR UPDATE and with a version column.", "30 min"),
("Isolation playground", "Repeat a non-repeatable read in READ COMMITTED, then show it disappears in REPEATABLE READ.", "20 min"),
]

READ = [
("CMU 15-445 Database Systems (free lectures)", "https://15445.courses.cs.cmu.edu/", "all", "Lectures on storage, indexes, joins, concurrency, recovery"),
("PostgreSQL: transaction isolation", "https://www.postgresql.org/docs/current/transaction-iso.html", "7", "Whole page"),
("PostgreSQL: MVCC introduction", "https://www.postgresql.org/docs/current/mvcc-intro.html", "7", "Whole page"),
("PostgreSQL: WAL introduction", "https://www.postgresql.org/docs/current/wal-intro.html", "8", "Whole page"),
("PostgreSQL: index types", "https://www.postgresql.org/docs/current/indexes-types.html", "4", "B-tree and hash"),
("Use The Index, Luke: anatomy of an index", "https://use-the-index-luke.com/sql/anatomy", "4", "Whole chapter"),
]

TOPIC = {"id": "C4", "title": "DBMS", "sec": "C4", "map": "map", "quizItem": "cC4-9",
         "intro": "About 11 h. SQL (C3) is how you talk to a database; this is how it works inside. Design tables well, know how they are stored and searched, and know how transactions stay correct under concurrency and crashes. Pass mark: 12/15.",
         "handsIntro": "Use the Postgres from C3. Keep a <code>c4-dbms</code> folder with your ER diagram image, SQL files and a README of what you observed.",
         "extra": "Optional deep book: <i>Designing Data-Intensive Applications</i> (Kleppmann), ch. 3 and 7. You'll buy it for HLD anyway."}
