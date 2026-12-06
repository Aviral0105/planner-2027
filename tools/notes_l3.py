"""L3 · Machine-coding problems."""
import notes_svg as d

A, P, G = "acc", "plain", "good"

SVG = {
"map": lambda: d.cards("l3map", "8 problems, each drilling a pattern you'll reuse", [
    ("Data structures", ["LRU cache: hash map + list", "Rate limiter: token bucket", "Logger: chain + appenders"], A),
    ("Games + state", ["Tic-tac-toe: O(1) win", "Elevator: State + SCAN", "Parking lot: Strategy"], A),
    ("Business systems", ["Splitwise: split strategies", "BookMyShow: seat locking", ""], A)]),
"parking": lambda: d.arch("pk", "Parking lot: the service owns floors and tickets; strategies decide spot and price", {
    "svc": (150, 145, 210, 72, "ParkingLotService", "park(vehicle) → Ticket\nunpark(ticket_id) → fee", A),
    "fl": (150, 285, 190, 56, "ParkingFloor", "spots by SpotType", P), "sp": (420, 285, 160, 56, "Spot", "id, type, vehicle", P),
    "tk": (650, 145, 160, 56, "Ticket", "id, vehicle, spot, t_in", P),
    "al": (420, 85, 170, 50, "«interface»", "SpotAllocation", G), "pr": (420, 205, 170, 50, "«interface»", "PricingStrategy", G)},
    [("svc", "fl", "1..* floors"), ("fl", "sp", "1..*"), ("path", "M256 145H570", "issues", 530, 139), ("svc", "al", "uses", "dash"), ("svc", "pr", "uses", "dash")], 330),
"lru": lambda: d.arch("lru", "LRU cache: the map finds a node in O(1); the list keeps recency order in O(1)", {
    "map": (130, 90, 200, 56, "dict key → node", None, A),
    "h": (110, 210, 90, 40, "head", None, P), "n1": (250, 210, 110, 40, "k3 (newest)", None, G), "n2": (390, 210, 90, 40, "k1", None, P),
    "n3": (530, 210, 110, 40, "k2 (oldest)", None, "bad"), "t": (670, 210, 90, 40, "tail", None, P)},
    [("h", "n1", "", "both"), ("n1", "n2", "", "both"), ("n2", "n3", "", "both"), ("n3", "t", "", "both"), ("map", "n1", "", "dash"), ("map", "n2", "", "dash"), ("map", "n3", "", "dash")], 250,
    ["get(k): move node to the front. put(k): insert at the front; if over capacity, remove the node before tail and delete it from the map."]),
"logger": lambda: d.arch("lg", "Logger: one entry point, a level filter, many appenders with their own formatters", {
    "app": (110, 140, 150, 56, "Your code", "log.info(...)", P), "lg": (330, 140, 190, 72, "Logger", "min_level\nappenders: list", A),
    "c": (600, 60, 190, 44, "ConsoleAppender", None, P), "f": (600, 140, 190, 44, "FileAppender", None, P), "r": (600, 220, 190, 44, "RemoteAppender (async)", None, G)},
    [("app", "lg", ""), ("lg", "c", "level ≥ INFO"), ("lg", "f", "level ≥ DEBUG"), ("lg", "r", "level ≥ ERROR")], 270),
"bucket": lambda: d.arch("tb", "Token bucket: tokens refill at a steady rate; each request spends one", {
    "refill": (130, 120, 190, 56, "Refill", "r tokens / second", P), "b": (380, 120, 190, 72, "Bucket", "capacity C\ntokens now: t", A),
    "ok": (640, 70, 160, 44, "allow (t − 1)", None, G), "no": (640, 170, 160, 44, "reject → 429", None, "bad")},
    [("refill", "b", "refill"), ("b", "ok", "t ≥ 1"), ("b", "no", "t < 1")], 220,
    ["Bursts up to C are allowed, then the long-run rate is r. One bucket per key (user, IP, API key)."]),
"ttt": lambda: d.cards("ttt", "Tic-tac-toe O(1) win check: count marks per row, column and diagonal", [
    ("Board 3×3", ["X . O", ". X O", ". . X"], P),
    ("Counters", ["rows[r] += +1 (X) / −1 (O)", "cols[c] += same", "diag if r == c", "anti if r + c == n − 1"], A),
    ("Win when", ["|rows[r]| == n", "or |cols[c]| == n", "or |diag| == n", "or |anti| == n"], G)]),
"split": lambda: d.arch("spl", "Splitwise: an expense + a split strategy updates a balance sheet; simplify settles it", {
    "e": (130, 110, 190, 72, "Expense", "paid_by, amount\nparticipants", P), "s": (130, 250, 190, 56, "«interface» SplitStrategy", "Equal · Exact · Percent", G),
    "b": (420, 110, 210, 72, "BalanceSheet", "net[user]: + owed to\n− owes", A), "sim": (420, 250, 210, 56, "simplify()", "greedy: max creditor ↔\nmax debtor", P),
    "out": (670, 180, 120, 56, "Payments", "A pays B ₹x", G)},
    [("e", "b", "apply"), ("s", "e", "shares", "", (-46, 0)), ("b", "sim", ""), ("sim", "out", "")], 300),
"elevator": lambda: d.arch("elv", "Elevator: a dispatcher picks a car; each car serves stops in one direction (SCAN)", {
    "btn": (110, 130, 160, 56, "Hall call", "floor 7, UP", P), "dis": (340, 130, 200, 72, "Dispatcher", "strategy: nearest car\nmoving toward caller", A),
    "e1": (610, 70, 200, 56, "Elevator 1", "floor 3, UP, stops {5, 7}", G), "e2": (610, 190, 200, 56, "Elevator 2", "floor 9, DOWN, stops {2}", P)},
    [("btn", "dis", "request"), ("dis", "e1", "assign"), ("dis", "e2", "", "dash")], 240,
    ["Each car keeps up_stops and down_stops (sorted sets); it continues in its direction until no stops remain, then reverses or idles."]),
"bms": lambda: d.flow("bms", "BookMyShow: hold seats briefly, confirm only after payment", [
    ("Browse", "city → movie → show\n→ seat map", P), ("Select seats", "client sends\nshow_id + seat ids", P), ("Hold (atomic)", "all seats free? mark\nHELD for 10 min", A),
    ("Pay", "payment gateway\n(outside any lock)", P), ("Confirm", "HELD → BOOKED,\nissue ticket", G), ("Expire", "unpaid holds return\nto AVAILABLE", "bad")], cols=3),
}

SECTIONS = [
("s1", "Parking lot", ["cL3-1"], r"""
**Problem**: a multi-floor parking lot with spots for bikes, cars and trucks. Vehicles get a ticket on entry and pay on exit (hourly, by vehicle type). Several gates operate at once.

[[svg:parking]]

### Key decisions

- Enums: `VehicleType`, `SpotType`; a map of which spot types fit which vehicles.
- `SpotAllocation` strategy (nearest / lowest floor) and `PricingStrategy` (hourly, weekend) are interfaces → open for new rules.
- The service keeps `free` spots per type in sets for O(1) allocation and a lock around park/unpark.

??? Reference solution (try it yourself first)
```python
import threading, itertools, math
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Protocol

class VehicleType(Enum): BIKE = 1; CAR = 2; TRUCK = 3
class SpotType(Enum): SMALL = 1; MEDIUM = 2; LARGE = 3
FITS = {VehicleType.BIKE: [SpotType.SMALL, SpotType.MEDIUM, SpotType.LARGE],
        VehicleType.CAR: [SpotType.MEDIUM, SpotType.LARGE],
        VehicleType.TRUCK: [SpotType.LARGE]}

@dataclass(frozen=True)
class Vehicle: plate: str; type: VehicleType

@dataclass
class Spot:
    id: str; floor: int; type: SpotType; vehicle: Vehicle | None = None

@dataclass
class Ticket:
    id: int; vehicle: Vehicle; spot: Spot; t_in: datetime

class SpotAllocation(Protocol):
    def pick(self, candidates: list[Spot]) -> Spot | None: ...

class LowestFloorFirst:
    def pick(self, c): return min(c, key=lambda s: (s.floor, s.id), default=None)

class PricingStrategy(Protocol):
    def fee(self, t: Ticket, t_out: datetime) -> int: ...

class HourlyPricing:
    RATE = {VehicleType.BIKE: 20, VehicleType.CAR: 50, VehicleType.TRUCK: 100}
    def fee(self, t, t_out):
        hours = max(1, math.ceil((t_out - t.t_in).total_seconds() / 3600))
        return hours * self.RATE[t.vehicle.type]

class LotFull(Exception): pass

class ParkingLotService:
    def __init__(self, spots: list[Spot], alloc: SpotAllocation, pricing: PricingStrategy):
        self.free = {st: {s.id: s for s in spots if s.type == st} for st in SpotType}
        self.alloc, self.pricing = alloc, pricing
        self.tickets: dict[int, Ticket] = {}
        self.ids = itertools.count(1)
        self.lock = threading.Lock()

    def park(self, v: Vehicle, now: datetime | None = None) -> Ticket:
        with self.lock:                                  # check-then-act is atomic
            cands = [s for st in FITS[v.type] for s in self.free[st].values()]
            spot = self.alloc.pick(cands)
            if spot is None:
                raise LotFull(f"no spot for {v.type.name}")
            del self.free[spot.type][spot.id]
            spot.vehicle = v
            t = Ticket(next(self.ids), v, spot, now or datetime.now())
            self.tickets[t.id] = t
            return t

    def unpark(self, ticket_id: int, now: datetime | None = None) -> int:
        with self.lock:
            t = self.tickets.pop(ticket_id)
            t.spot.vehicle = None
            self.free[t.spot.type][t.spot.id] = t.spot
        return self.pricing.fee(t, now or datetime.now())

if __name__ == "__main__":
    spots = [Spot(f"F{f}-{i}", f, st) for f in (1, 2) for i, st in enumerate(SpotType)]
    lot = ParkingLotService(spots, LowestFloorFirst(), HourlyPricing())
    t = lot.park(Vehicle("PB10AB1234", VehicleType.CAR))
    print(t.spot.id, lot.unpark(t.id))
```
???

### Follow-ups interviewers add

- Display board of free spots per floor → Observer on park/unpark.
- Electric spots with charging → new SpotType + pricing rule (no edits to the service).
- Multiple gates on different machines → state moves to a database; `UPDATE spots SET vehicle = ? WHERE id = ? AND vehicle IS NULL`.

### Interview Q&A

??? How do you prevent two gates assigning the same spot?
The pick-and-remove from the free set happens under one lock (or one conditional DB update), so only one caller can take a spot.
???
??? How would you add monthly passes?
A new PricingStrategy (or a decorator around HourlyPricing) that returns 0 for pass holders; the service doesn't change.
???

### Traps

- Scanning every spot on every park (O(n)); keep free sets per type.
- Computing the fee inside the lock (fine here, but never call a payment API there).
"""),

("s2", "LRU cache", ["cL3-2"], r"""
**Problem**: a fixed-capacity cache with O(1) `get` and `put` that evicts the least recently used key. Must be safe for concurrent use. (LeetCode 146, asked everywhere.)

[[svg:lru]]

### Key decisions

- Hash map for O(1) lookup + doubly linked list for O(1) move-to-front and evict-from-back.
- Sentinel `head` and `tail` nodes remove edge cases.
- One lock around each operation (reads also mutate order, so a read lock is not enough).

??? Reference solution (try it yourself first)
```python
import threading

class Node:
    __slots__ = ("k", "v", "prev", "next")
    def __init__(self, k=None, v=None): self.k, self.v, self.prev, self.next = k, v, None, None

class LRUCache:
    def __init__(self, capacity: int):
        if capacity <= 0: raise ValueError("capacity must be positive")
        self.cap, self.map = capacity, {}
        self.head, self.tail = Node(), Node()
        self.head.next, self.tail.prev = self.tail, self.head
        self.lock = threading.Lock()

    def _unlink(self, n):
        n.prev.next, n.next.prev = n.next, n.prev

    def _push_front(self, n):
        n.prev, n.next = self.head, self.head.next
        self.head.next.prev = n
        self.head.next = n

    def get(self, k, default=None):
        with self.lock:
            n = self.map.get(k)
            if n is None: return default
            self._unlink(n); self._push_front(n)
            return n.v

    def put(self, k, v):
        with self.lock:
            if k in self.map:
                n = self.map[k]; n.v = v
                self._unlink(n); self._push_front(n); return
            if len(self.map) == self.cap:
                lru = self.tail.prev
                self._unlink(lru); del self.map[lru.k]
            n = Node(k, v); self.map[k] = n; self._push_front(n)

c = LRUCache(2); c.put(1, "a"); c.put(2, "b"); c.get(1); c.put(3, "c")
assert c.get(2) is None and c.get(1) == "a"
```
???

### Follow-ups

- **TTL per key**: store expiry in the node; check on get, plus a background sweep.
- **LFU** instead: map key → (value, freq) + map freq → ordered keys + track min freq.
- **Higher concurrency**: shard into N caches by `hash(key) % N`, each with its own lock.
- **Distributed**: that is Redis/Memcached with consistent hashing (H3).

### Interview Q&A

??? Why a doubly linked list and not a singly linked one?
Removing a node from the middle needs its previous node in O(1).
???
??? Can you do it in Python without writing a linked list?
`collections.OrderedDict` with `move_to_end` and `popitem(last=False)`; mention it, but interviewers usually want the manual version.
???

### Traps

- Forgetting to update order on `put` of an existing key.
- Forgetting to delete the evicted key from the map.
"""),

("s3", "Logger", ["cL3-3"], r"""
**Problem**: a logging library: levels (DEBUG < INFO < WARN < ERROR), several destinations (console, file, remote) each with its own minimum level and format, safe from many threads, and cheap for the caller.

[[svg:logger]]

### Key decisions

- `Level` as an ordered enum; `Appender` interface with `append(record)`; `Formatter` interface.
- A shared logger per name (registry), not a strict singleton, so modules can configure their own.
- Slow appenders (remote) go behind a queue + worker thread so callers never block.

??? Reference solution (try it yourself first)
```python
import threading, queue, sys, time
from dataclasses import dataclass
from enum import IntEnum
from typing import Protocol

class Level(IntEnum): DEBUG = 10; INFO = 20; WARN = 30; ERROR = 40

@dataclass(frozen=True)
class Record: ts: float; level: Level; logger: str; msg: str

class Formatter(Protocol):
    def format(self, r: Record) -> str: ...

class SimpleFormatter:
    def format(self, r): return f"{time.strftime('%H:%M:%S', time.localtime(r.ts))} {r.level.name:<5} {r.logger}: {r.msg}"

class Appender:
    def __init__(self, min_level=Level.DEBUG, fmt: Formatter = SimpleFormatter()):
        self.min_level, self.fmt, self.lock = min_level, fmt, threading.Lock()
    def handle(self, r: Record):
        if r.level >= self.min_level:
            with self.lock: self.write(self.fmt.format(r))
    def write(self, line: str): raise NotImplementedError

class ConsoleAppender(Appender):
    def write(self, line): print(line, file=sys.stderr)

class FileAppender(Appender):
    def __init__(self, path, **kw): super().__init__(**kw); self.f = open(path, "a", buffering=1)
    def write(self, line): self.f.write(line + "\n")

class AsyncAppender(Appender):                 # decorator: wraps a slow appender
    def __init__(self, inner: Appender):
        super().__init__(inner.min_level); self.inner, self.q = inner, queue.Queue(10_000)
        threading.Thread(target=self._run, daemon=True).start()
    def handle(self, r):
        try: self.q.put_nowait(r)
        except queue.Full: pass                # drop rather than block the app
    def _run(self):
        while True: self.inner.handle(self.q.get())

class Logger:
    _registry: dict[str, "Logger"] = {}
    _reg_lock = threading.Lock()

    @classmethod
    def get(cls, name="root"):
        with cls._reg_lock:
            return cls._registry.setdefault(name, cls(name))

    def __init__(self, name): self.name, self.appenders, self.level = name, [], Level.DEBUG
    def add(self, a: Appender): self.appenders.append(a); return self
    def log(self, level, msg):
        if level < self.level: return          # cheap early exit
        r = Record(time.time(), level, self.name, msg)
        for a in self.appenders: a.handle(r)
    def info(self, m): self.log(Level.INFO, m)
    def error(self, m): self.log(Level.ERROR, m)

log = Logger.get("orders").add(ConsoleAppender(Level.INFO)).add(FileAppender("app.log"))
log.info("order 42 placed")
```
???

### Interview Q&A

??? How do you stop logging from slowing down requests?
Filter early by level, and hand records to a bounded queue drained by a background thread; drop or sample when the queue is full.
???
??? Which patterns are here?
Strategy (formatters), Decorator (AsyncAppender wraps an appender), Observer-like fan-out to appenders, and a registry for named loggers.
???

### Traps

- Formatting the message before checking the level (wasted work).
- Unbounded queues: a log storm can eat all memory.
"""),

("s4", "Rate limiter (LLD)", ["cL3-4"], r"""
**Problem**: `allow(key) -> bool` limiting each user/API key to N requests per window, with swappable algorithms. (H2 covers the distributed version.)

[[svg:bucket]]

### Algorithms

| Algorithm | How | Pros | Cons |
| --- | --- | --- | --- |
| Fixed window | count per minute bucket | tiny memory | 2× burst at window edges |
| Sliding log | store timestamps, drop old ones | exact | memory O(requests) |
| Sliding window counter | weighted mix of current + previous window | cheap, near-exact | approximate |
| Token bucket | refill r/s up to C, spend 1 | allows bursts, smooth | two parameters to tune |
| Leaky bucket | queue drained at fixed rate | smooth output | adds latency |

??? Reference solution (try it yourself first)
```python
import threading, time
from collections import deque, defaultdict
from typing import Protocol

class RateLimiter(Protocol):
    def allow(self, key: str) -> bool: ...

class TokenBucket:
    def __init__(self, rate: float, capacity: int, clock=time.monotonic):
        self.rate, self.cap, self.clock = rate, capacity, clock
        self.state: dict[str, tuple[float, float]] = {}      # key → (tokens, last)
        self.lock = threading.Lock()

    def allow(self, key):
        now = self.clock()
        with self.lock:
            tokens, last = self.state.get(key, (self.cap, now))
            tokens = min(self.cap, tokens + (now - last) * self.rate)   # lazy refill
            ok = tokens >= 1
            self.state[key] = (tokens - 1 if ok else tokens, now)
            return ok

class SlidingLog:
    def __init__(self, limit: int, window_s: float, clock=time.monotonic):
        self.limit, self.win, self.clock = limit, window_s, clock
        self.logs: dict[str, deque] = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, key):
        now = self.clock()
        with self.lock:
            q = self.logs[key]
            while q and q[0] <= now - self.win: q.popleft()
            if len(q) < self.limit:
                q.append(now); return True
            return False

# Deterministic test with a fake clock
t = [0.0]
tb = TokenBucket(rate=1, capacity=2, clock=lambda: t[0])
assert [tb.allow("u") for _ in range(3)] == [True, True, False]
t[0] = 1.0
assert tb.allow("u") is True
```
???

### Interview Q&A

??? Why inject a clock?
So tests are deterministic and fast (no `sleep`).
???
??? How does this change across 20 API servers?
State moves to a shared store (Redis) and the check-and-decrement must be atomic there (a Lua script or atomic INCR with expiry).
???

### Traps

- A background thread refilling every bucket: refill lazily on access instead.
- Never evicting idle keys (memory grows forever); expire them.
"""),

("s5", "Snake & ladder / tic-tac-toe", ["cL3-5"], r"""
**Problem**: an n×n tic-tac-toe for two players (or snake & ladder for N players) that announces the winner, rejects invalid moves, and is easy to extend (bigger boards, more players, bots).

[[svg:ttt]]

### Key decisions

- `Board`, `Player`, `Game` (turn order, status). A `MoveStrategy` interface lets humans and bots share the game loop.
- O(1) win detection with counters instead of scanning the board after every move.

??? Reference solution (try it yourself first)
```python
from enum import Enum

class Status(Enum): IN_PROGRESS = 0; WON = 1; DRAW = 2

class TicTacToe:
    def __init__(self, n=3, players=("X", "O")):
        self.n, self.players, self.turn = n, players, 0
        self.board = [[None] * n for _ in range(n)]
        self.rows, self.cols = [0] * n, [0] * n
        self.diag = self.anti = 0
        self.moves, self.status, self.winner = 0, Status.IN_PROGRESS, None

    def play(self, r: int, c: int):
        if self.status is not Status.IN_PROGRESS: raise ValueError("game over")
        if not (0 <= r < self.n and 0 <= c < self.n) or self.board[r][c]:
            raise ValueError("invalid move")
        p = self.players[self.turn]
        self.board[r][c] = p
        d = 1 if self.turn == 0 else -1
        self.rows[r] += d; self.cols[c] += d
        if r == c: self.diag += d
        if r + c == self.n - 1: self.anti += d
        self.moves += 1
        if self.n in (abs(self.rows[r]), abs(self.cols[c]), abs(self.diag), abs(self.anti)):
            self.status, self.winner = Status.WON, p
        elif self.moves == self.n * self.n:
            self.status = Status.DRAW
        self.turn ^= 1
        return self.status

g = TicTacToe()
for m in [(0, 0), (0, 1), (1, 1), (0, 2), (2, 2)]: g.play(*m)
assert g.winner == "X"
```

Snake & ladder sketch: `Board(size, jumps: dict[int, int])` where snakes and ladders are both jumps; `Dice` interface (fair, loaded, two dice); `Game` cycles a `deque` of players until one reaches `size`.
???

### Interview Q&A

??? How do you check a win in O(1)?
Keep running sums per row, column and both diagonals (+1 for X, −1 for O); a sum of ±n means a full line.
???
??? How would you add a computer player?
A `MoveStrategy` interface with `HumanMove` (reads input) and `BotMove` (e.g. win-if-possible, block, else centre/corner); the game loop just calls `next_move(board)`.
???

### Traps

- Scanning the whole board after every move (works, but say why counters are better).
- Mixing input/output code into the Game class (can't test it).
"""),

("s6", "Splitwise", ["cL3-6"], r"""
**Problem**: users add expenses paid by one person and split among several (equally, by exact amounts, or by percentage). Show who owes whom, and simplify debts into the fewest payments.

[[svg:split]]

### Key decisions

- Store money as integers (paise) to avoid floating-point errors; give the rounding remainder to the first participant.
- `SplitStrategy` interface with `Equal`, `Exact`, `Percent` (validation lives in each).
- Keep one **net balance per user** (positive = is owed). Simplify by repeatedly matching the biggest creditor with the biggest debtor (heaps).

??? Reference solution (try it yourself first)
```python
import heapq
from collections import defaultdict
from typing import Protocol

class SplitStrategy(Protocol):
    def shares(self, amount: int, users: list[str], meta) -> dict[str, int]: ...

class Equal:
    def shares(self, amount, users, meta=None):
        base, rem = divmod(amount, len(users))
        return {u: base + (1 if i < rem else 0) for i, u in enumerate(users)}

class Exact:
    def shares(self, amount, users, meta):
        if sum(meta) != amount: raise ValueError("exact shares must add up")
        return dict(zip(users, meta))

class Percent:
    def shares(self, amount, users, meta):
        if sum(meta) != 100: raise ValueError("percentages must add to 100")
        s = {u: amount * p // 100 for u, p in zip(users, meta)}
        s[users[0]] += amount - sum(s.values())        # rounding remainder
        return s

class Splitwise:
    def __init__(self): self.net = defaultdict(int)

    def add_expense(self, paid_by, amount, users, strategy: SplitStrategy, meta=None):
        for u, share in strategy.shares(amount, users, meta).items():
            self.net[u] -= share
        self.net[paid_by] += amount

    def settle(self) -> list[tuple[str, str, int]]:
        cred = [(-v, u) for u, v in self.net.items() if v > 0]
        debt = [(v, u) for u, v in self.net.items() if v < 0]
        heapq.heapify(cred); heapq.heapify(debt)
        out = []
        while cred and debt:
            c, cu = heapq.heappop(cred); dv, du = heapq.heappop(debt)
            pay = min(-c, -dv)
            out.append((du, cu, pay))
            if -c - pay: heapq.heappush(cred, (c + pay, cu))
            if -dv - pay: heapq.heappush(debt, (dv + pay, du))
        return out

s = Splitwise()
s.add_expense("A", 900_00, ["A", "B", "C"], Equal())
s.add_expense("B", 300_00, ["A", "C"], Percent(), [50, 50])
print(s.settle())    # [('C', 'A', 45000)]: B's ₹300 and share cancel out
```
???

### Interview Q&A

??? Why integers for money?
Floats can't represent 0.1 exactly, so sums drift; paise (or `Decimal`) are exact.
???
??? Is greedy debt simplification optimal?
It produces at most n − 1 payments and is the standard answer; finding the true minimum is NP-hard in general (subset-sum style), so mention that.
???

### Traps

- Shares that don't add up to the amount after rounding.
- Storing pairwise debts only (A owes B, B owes A) and never netting them.
"""),

("s7", "Elevator system", ["cL3-7"], r"""
**Problem**: a building with N floors and M elevators. Hall calls (floor + direction) and car calls (destination) must be served efficiently and safely.

[[svg:elevator]]

### Key decisions

- `Elevator` holds floor, direction (UP / DOWN / IDLE), door state, and two sets of stops.
- **SCAN (elevator algorithm)**: keep moving in the current direction while stops remain ahead, then reverse.
- `DispatchStrategy` picks a car for a hall call: idle-nearest, or a car already moving toward the caller in the same direction; swappable (time-of-day, zoning).
- Simulation via `step()` (one floor per tick) keeps it testable.

??? Reference solution (try it yourself first)
```python
from enum import Enum

class Dir(Enum): UP = 1; DOWN = -1; IDLE = 0

class Elevator:
    def __init__(self, eid, floor=0):
        self.id, self.floor, self.dir = eid, floor, Dir.IDLE
        self.up, self.down = set(), set()

    def add_stop(self, f):
        if f == self.floor: return
        (self.up if f > self.floor else self.down).add(f)
        if self.dir is Dir.IDLE: self.dir = Dir.UP if f > self.floor else Dir.DOWN

    def step(self):
        if self.dir is Dir.IDLE: return
        self.floor += self.dir.value
        stops = self.up if self.dir is Dir.UP else self.down
        if self.floor in stops:
            stops.discard(self.floor); print(f"E{self.id} opens at {self.floor}")
        if not stops:                                   # nothing ahead: reverse or idle
            other = self.down if self.dir is Dir.UP else self.up
            self.dir = (Dir.DOWN if self.dir is Dir.UP else Dir.UP) if other else Dir.IDLE

    def cost(self, f, d):
        if self.dir is Dir.IDLE: return abs(self.floor - f)
        toward = (f - self.floor) * self.dir.value >= 0
        return abs(self.floor - f) if toward and d is self.dir else 2 * 100 + abs(self.floor - f)

class NearestCarDispatch:
    def pick(self, cars, floor, d): return min(cars, key=lambda e: e.cost(floor, d))

class Controller:
    def __init__(self, n_cars, strategy=NearestCarDispatch()):
        self.cars, self.strategy = [Elevator(i) for i in range(n_cars)], strategy
    def hall_call(self, floor, d): self.strategy.pick(self.cars, floor, d).add_stop(floor)
    def car_call(self, car_id, floor): self.cars[car_id].add_stop(floor)
    def tick(self):
        for e in self.cars: e.step()

c = Controller(2); c.hall_call(5, Dir.UP); c.car_call(0, 8)
for _ in range(9): c.tick()
```
???

### Interview Q&A

??? Why SCAN instead of serving requests first-come-first-served?
FCFS makes the car zig-zag; SCAN serves everything on the way in one sweep, cutting travel and wait time (same idea as disk scheduling).
???
??? Which pattern models door/motion rules?
State: Idle, MovingUp, MovingDown, DoorsOpen, Maintenance, each allowing only valid actions.
???

### Traps

- One global request queue served in order.
- Forgetting capacity, emergency stop and maintenance mode when asked "what else?".
"""),

("s8", "BookMyShow (movie ticket booking)", ["cL3-8"], r"""
**Problem**: users pick a city, movie, show and seats, then pay. Two users must never get the same seat, and abandoned selections must free up.

[[svg:bms]]

### Key decisions

- Entities: `Movie`, `Theatre`, `Screen`, `Show` (movie + screen + time), `ShowSeat` (status per show: AVAILABLE / HELD / BOOKED), `Booking`.
- **Hold then confirm**: seats are HELD with an expiry while the user pays; payment happens outside the lock; confirmation flips HELD → BOOKED only if the hold is still theirs.
- Lock **per show** (all seat changes for a show go through it), so different shows never contend.
- Pricing per seat category via a strategy (weekday/weekend, recliner).

??? Reference solution (try it yourself first)
```python
import threading, time, uuid
from dataclasses import dataclass, field
from enum import Enum

class SeatStatus(Enum): AVAILABLE = 0; HELD = 1; BOOKED = 2

@dataclass
class ShowSeat:
    seat_id: str; price: int
    status: SeatStatus = SeatStatus.AVAILABLE
    hold_id: str | None = None; hold_until: float = 0.0

@dataclass
class Show:
    id: str; movie: str; screen: str; start: str
    seats: dict[str, ShowSeat] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

class SeatsUnavailable(Exception): pass

class BookingService:
    HOLD_SECONDS = 600

    def __init__(self, clock=time.monotonic): self.shows: dict[str, Show] = {}; self.clock = clock

    def _release_expired(self, show):
        now = self.clock()
        for s in show.seats.values():
            if s.status is SeatStatus.HELD and s.hold_until < now:
                s.status, s.hold_id = SeatStatus.AVAILABLE, None

    def hold(self, show_id: str, seat_ids: list[str]) -> str:
        show = self.shows[show_id]
        with show.lock:                                   # check + hold is atomic
            self._release_expired(show)
            seats = [show.seats[s] for s in seat_ids]
            if any(s.status is not SeatStatus.AVAILABLE for s in seats):
                raise SeatsUnavailable(seat_ids)
            hid, until = uuid.uuid4().hex, self.clock() + self.HOLD_SECONDS
            for s in seats:
                s.status, s.hold_id, s.hold_until = SeatStatus.HELD, hid, until
            return hid

    def confirm(self, show_id: str, hold_id: str, payment_ok: bool) -> bool:
        show = self.shows[show_id]
        with show.lock:
            seats = [s for s in show.seats.values() if s.hold_id == hold_id]
            if not seats or not payment_ok or any(s.hold_until < self.clock() for s in seats):
                for s in seats: s.status, s.hold_id = SeatStatus.AVAILABLE, None
                return False                              # refund if money was taken
            for s in seats: s.status = SeatStatus.BOOKED
            return True
```
???

### Scaling it (bridge to HLD)

- Seat state lives in the database: `UPDATE show_seats SET status='HELD', hold_id=?, hold_until=? WHERE show_id=? AND seat_id = ANY(?) AND status='AVAILABLE'` and check that the row count equals the number of seats.
- Or Redis `SET seat:{show}:{seat} {hold} NX EX 600` per seat for fast holds, with the DB as the source of truth.
- Payment webhooks are idempotent (keyed by hold_id).

### Interview Q&A

??? Why not lock the seat until payment completes?
Payments take seconds to minutes; holding a lock that long blocks everyone. A hold with an expiry is a lease, not a lock.
???
??? What if payment succeeds after the hold expired and someone else booked the seat?
Confirm fails, so refund automatically; the user sees "seat no longer available".
???

### Traps

- One global lock for all shows (kills throughput on release days).
- Trusting the client's seat status instead of re-checking on the server.
"""),
]

SHORT = {
"s1": ["Enums for vehicle/spot types + FITS map.", "Free spots kept per type for O(1) picks.", "Allocation + pricing are strategies.", "park/unpark under one lock (or conditional DB update)."],
"s2": ["Hash map + doubly linked list with sentinels → O(1).", "get moves to front; put evicts tail.prev.", "Lock every op (reads change order).", "Scale: shard by key hash."],
"s3": ["Ordered Level enum; filter early.", "Appender interface + formatter strategy.", "Async appender = decorator + bounded queue.", "Named logger registry, not a hard singleton."],
"s4": ["Token bucket: lazy refill min(C, t + Δt·r), spend 1.", "Sliding log exact but memory-heavy.", "Inject a clock for tests.", "Distributed → Redis atomic ops."],
"s5": ["O(1) win: row/col/diag/anti sums ±1, win at ±n.", "MoveStrategy for human/bot.", "Snake & ladder: snakes + ladders = one jumps map."],
"s6": ["Money in paise (ints).", "SplitStrategy: Equal / Exact / Percent with validation.", "Net balance per user; greedy heaps to settle (≤ n − 1 payments)."],
"s7": ["SCAN: keep direction while stops ahead, then reverse.", "Up/down stop sets per car.", "DispatchStrategy picks the car (nearest moving toward caller).", "State pattern for doors/motion."],
"s8": ["ShowSeat status per show: AVAILABLE / HELD / BOOKED.", "Hold with expiry, pay outside the lock, confirm if hold still valid.", "Lock per show.", "DB: conditional UPDATE ... WHERE status = 'AVAILABLE'."],
}

QUIZ = [
("Why keep free spots in a set per spot type in the parking lot?", ["Less code", "O(1) allocation instead of scanning all spots", "Python needs it"], 1, "Scanning is O(n) per car."),
("In the LRU cache, why sentinel head/tail nodes?", ["Speed", "No special cases for empty list or ends", "Thread safety"], 1, "Every real node always has neighbours."),
("LRU get() must also…", ["Do nothing else", "Move the node to the front", "Evict the tail"], 1, "Reads change recency."),
("Fastest way to keep logging cheap for callers?", ["Format first, then check level", "Check level first, queue slow appenders", "Write synchronously to a remote server"], 1, "Filter early; async for slow sinks."),
("Token bucket with capacity 5, rate 1/s, full. 7 requests arrive at once. Allowed?", ["1", "5", "7"], 1, "Burst up to capacity."),
("Fixed-window rate limiting's main flaw?", ["Too much memory", "Up to 2× the limit across a window boundary", "Can't count"], 1, "Requests at the end of one window and start of the next."),
("Tic-tac-toe O(1) win detection uses…", ["Scanning the board", "Row/column/diagonal sums", "Recursion"], 1, "±n means a full line."),
("Why store Splitwise amounts in paise?", ["Smaller numbers", "Integers are exact; floats drift", "Faster printing"], 1, "Avoid floating-point errors."),
("Greedy debt simplification produces at most…", ["n − 1 payments", "n² payments", "1 payment"], 0, "Each step settles at least one person."),
("The SCAN elevator algorithm…", ["Serves calls first-come-first-served", "Continues in one direction while stops remain, then reverses", "Always returns to floor 0"], 1, "Like disk-arm scheduling."),
("BookMyShow: payment takes 2 minutes. You should…", ["Hold the seat lock for 2 minutes", "Mark seats HELD with an expiry, pay outside the lock", "Book first, ask for payment later"], 1, "A lease, not a lock."),
("Best lock granularity for seat booking?", ["One global lock", "One lock per show", "No locks, trust the client"], 1, "Different shows never contend."),
]

HANDS = [
("Do all 8 yourself", "For each problem: requirements (5 min) → class diagram (10) → code (40) → tests (10), without opening the reference. Then compare and note 2 improvements.", "8 × 1–1.5 h"),
("Timed mock", "Pick one you haven't done in a week; do it in 75 minutes with a timer, then ask Claude to review it like an interviewer.", "Saturdays"),
("Extension drill", "For each solution, implement the first follow-up listed in its section without editing existing classes (only adding).", "2 h"),
]

READ = [
("Awesome low-level design (GitHub)", "https://github.com/ashishps1/awesome-low-level-design", "all", "More problems + solutions in several languages"),
("Refactoring Guru: Strategy / State / Observer", "https://refactoring.guru/design-patterns/strategy", "1, 5, 7", "Pattern refreshers"),
("LeetCode 146: LRU Cache", "https://leetcode.com/problems/lru-cache/", "2", "Submit your solution"),
]

TOPIC = {"id": "L3", "title": "Machine-coding problems", "sec": "L3", "map": "map", "quizItem": None,
         "intro": "About 16 h: eight classic LLD problems. Each has requirements, a class diagram, the key decisions, a hidden reference solution in Python, follow-ups and interview questions. Always attempt first, then reveal. Pass mark: 10/12.",
         "handsIntro": "One folder per problem in your <code>lld</code> repo: <code>README.md</code> (requirements + diagram), code, and <code>test_*.py</code>. Ask Claude to review each like an interviewer.",
         "extra": ""}
