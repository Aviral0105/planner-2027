"""L2 · Design patterns."""
import notes_svg as d

A, P, G = "acc", "plain", "good"

SVG = {
"map": lambda: d.cards("l2map", "14 patterns in three families: how objects are made, assembled, and behave", [
    ("Creational: making", ["Singleton", "Factory method", "Abstract factory", "Builder"], A),
    ("Structural: assembling", ["Adapter", "Decorator", "Facade", "Proxy"], A),
    ("Behavioural: acting", ["Strategy, Observer, State", "Command", "Chain of responsibility", "Template method"], A)]),
"factory": lambda: d.arch("fac", "Factory: callers ask for 'a notifier for this channel' and never name concrete classes", {
    "cl": (110, 130, 150, 44, "Client code", None, P), "f": (330, 130, 190, 56, "NotifierFactory", "create(channel)", A),
    "i": (570, 60, 190, 44, "«interface» Notifier", None, G),
    "e": (470, 220, 120, 40, "Email", None, P), "s": (600, 220, 100, 40, "SMS", None, P), "p": (700, 220, 80, 40, "Push", None, P)},
    [("cl", "f", "create()"), ("f", "i", "returns", "", (-10, 0)), ("e", "i", "", "dash"), ("s", "i", "", "dash"), ("p", "i", "", "dash")], 260,
    ["Adding WhatsApp = one new class + one line in the factory's registry. Client code doesn't change."]),
"decorator": lambda: d.flow("deco2", "Decorator: wrap an object in layers that add behaviour, same interface outside", [
    ("Caller", "client.get(url)", P), ("LoggingClient", "log, then delegate", A), ("RetryClient", "retry 3× on error,\ndelegate", A), ("CachingClient", "return cached or\ndelegate", A),
    ("HttpClient", "real network call", G)], cols=5,
    notes=["Each wrapper holds the next one. Order matters: logging outside retry logs one call; inside it logs every attempt."]),
"observer": lambda: d.arch("obs", "Observer: the subject keeps a list and notifies everyone; it doesn't know who they are", {
    "s": (150, 140, 190, 72, "OrderService", "subscribers: list\nplace() → notify(event)", A),
    "o1": (520, 60, 200, 44, "EmailOnOrder", None, P), "o2": (520, 140, 200, 44, "InventoryUpdater", None, P), "o3": (520, 220, 200, 44, "AnalyticsTracker", None, P)},
    [("s", "o1", "on_event(OrderPlaced)"), ("s", "o2", ""), ("s", "o3", "")], 270),
"state": lambda: d.arch("stt", "State: each state is a class that decides what an action does and which state comes next", {
    "idle": (110, 110, 140, 44, "Idle", None, A), "has": (330, 110, 150, 44, "HasMoney", None, P), "disp": (560, 110, 150, 44, "Dispensing", None, P),
    "out": (330, 230, 150, 44, "SoldOut", None, "bad")},
    [("idle", "has", "insert_coin"), ("has", "disp", "select(item)"), ("path", "M560 88V66H110V88", "done → back to Idle", 330, 60), ("has", "out", "last item sold", "", (52, 0))], 270,
    ["VendingMachine holds self.state and forwards every call: self.state.insert_coin(self). No if/elif on a status string."]),
"chain": lambda: d.flow("chn", "Chain of responsibility: each handler can stop the request or pass it on", [
    ("Request", "POST /orders", P), ("AuthHandler", "no token → 401", A), ("RateLimitHandler", "over quota → 429", A), ("ValidationHandler", "bad body → 400", A),
    ("OrderController", "does the real work", G)], cols=5,
    notes=["This is exactly how web-framework middleware works. Reorder or add handlers without touching the others."]),
"lock": lambda: d.cards("lckg", "Thread safety choices in LLD code, from simplest to most scalable", [
    ("One global lock", ["simple, always correct", "serialises everything", "fine for interviews", "with low contention"], P),
    ("Lock per object", ["e.g. one per parking", "floor or per account", "more parallelism", "watch lock ordering"], A),
    ("Atomic / CAS", ["counters, flags", "itertools.count / Atomic", "no blocking", "only for simple values"], A),
    ("Queues + workers", ["producer–consumer", "one owner per state", "no shared mutation", "best for pipelines"], G)]),
"round": lambda: d.cards("mcr", "A machine-coding submission the interviewer enjoys reading", [
    ("models.py", ["enums + dataclasses", "(Vehicle, Spot, Ticket)", "no logic beyond", "validation"], P),
    ("strategies.py", ["interfaces for what", "varies (pricing,", "allocation, notify)", "+ 2 implementations"], A),
    ("service.py", ["the use cases:", "park(), unpark()", "owns state + locks", "raises clear errors"], A),
    ("main.py + tests", ["demo script that", "runs the happy path", "+ 3–5 pytest cases", "for edge cases"], G)]),
}

SECTIONS = [
("s1", "Creational: Singleton (thread-safe), Factory, Builder, Abstract Factory", ["cL2-1"], r"""
Creational patterns control **how objects are created**, so calling code doesn't depend on concrete classes or messy constructors.

### Singleton: exactly one instance

```python
import threading

class Config:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:                 # fast path, no lock
            with cls._lock:
                if cls._instance is None:         # double-checked locking
                    cls._instance = super().__new__(cls)
                    cls._instance.values = {}
        return cls._instance

assert Config() is Config()
# Pythonic alternative: a module-level object (modules are imported once).
```

Use for: config, connection pools, loggers. Cost: hidden global state, hard to test (prefer injecting one shared instance).

### Factory (method): create by key, return an interface

[[svg:factory]]

```python
from typing import Protocol

class Notifier(Protocol):
    def send(self, to: str, msg: str) -> None: ...

class Email:  def send(self, to, msg): print("email", to, msg)
class Sms:    def send(self, to, msg): print("sms", to, msg)

class NotifierFactory:
    _registry: dict[str, type] = {"email": Email, "sms": Sms}

    @classmethod
    def register(cls, name, klass): cls._registry[name] = klass

    @classmethod
    def create(cls, channel: str) -> Notifier:
        try:
            return cls._registry[channel]()
        except KeyError:
            raise ValueError(f"unknown channel {channel}")
```

### Abstract factory: families that must match

A `UIFactory` with `DarkUIFactory` / `LightUIFactory`, each creating a matching `Button` and `Checkbox`. Use when products come in **families** that must not be mixed (AWS vs GCP clients, Postgres vs MySQL repositories).

### Builder: step-by-step construction of complex objects

```python
class QueryBuilder:
    def __init__(self, table): self._t, self._where, self._order, self._limit = table, [], None, None
    def where(self, cond):     self._where.append(cond); return self      # fluent
    def order_by(self, col):   self._order = col; return self
    def limit(self, n):        self._limit = n; return self
    def build(self) -> str:
        q = f"SELECT * FROM {self._t}"
        if self._where: q += " WHERE " + " AND ".join(self._where)
        if self._order: q += f" ORDER BY {self._order}"
        if self._limit: q += f" LIMIT {self._limit}"
        return q

print(QueryBuilder("orders").where("amount > 100").order_by("created").limit(10).build())
```

### Interview Q&A

??? How do you make a singleton thread-safe?
Double-checked locking (check, lock, check again, create), or create it eagerly at import time. In Python a module-level instance is the simplest.
???
??? Factory vs abstract factory?
A factory creates one product chosen by a parameter; an abstract factory creates a whole family of related products that must be used together.
???
??? When is a Builder better than a constructor with many parameters?
When there are many optional parts, an order to the steps, or validation at the end (telescoping constructors become unreadable).
???

### Traps

- Singleton as a default: it is global state in disguise.
- A factory full of `if/elif` that must be edited for every new type; use a registry.
"""),

("s2", "Structural: Adapter, Decorator, Facade, Proxy", ["cL2-2"], r"""
Structural patterns **compose objects** into bigger structures while keeping interfaces clean.

### Adapter: make an incompatible class fit your interface

```python
class PaymentGateway(Protocol):
    def pay(self, amount_paise: int) -> str: ...

class LegacyStripe:                      # third-party API you can't change
    def make_charge(self, rupees: float, currency: str): return {"id": "ch_1"}

class StripeAdapter:                     # implements YOUR interface
    def __init__(self, s: LegacyStripe): self.s = s
    def pay(self, amount_paise: int) -> str:
        return self.s.make_charge(amount_paise / 100, "INR")["id"]
```

### Decorator: add behaviour by wrapping

[[svg:decorator]]

```python
class HttpClient:
    def get(self, url): ...                         # real call

class RetryClient:
    def __init__(self, inner, tries=3): self.inner, self.tries = inner, tries
    def get(self, url):
        for i in range(self.tries):
            try: return self.inner.get(url)
            except ConnectionError:
                if i == self.tries - 1: raise

class LoggingClient:
    def __init__(self, inner): self.inner = inner
    def get(self, url):
        print("GET", url); return self.inner.get(url)

client = LoggingClient(RetryClient(HttpClient()))   # stack in any order
```

(Python's `@decorator` syntax is the function version of the same idea; see C1 section 6.)

### Facade: one simple entry point over a complicated subsystem

`VideoUploadFacade.upload(file)` hides `Transcoder`, `ThumbnailMaker`, `S3Uploader` and `MetadataStore`. Callers learn one method.

### Proxy: same interface, controls access to the real object

- **Virtual proxy**: lazy-load an expensive object on first use.
- **Protection proxy**: check permissions before delegating.
- **Caching / remote proxy**: cache results or talk to a remote service (an RPC stub is a proxy).

### Why / trade-offs

| Pattern | Changes the interface? | Adds behaviour? | Typical use |
| --- | --- | --- | --- |
| Adapter | Yes (converts) | No | Third-party / legacy APIs |
| Decorator | No | Yes, stackable | Logging, retries, caching, metrics |
| Facade | Simplifies | No | Hide a subsystem |
| Proxy | No | Controls access | Lazy loading, auth, caching, remote calls |

### Interview Q&A

??? Decorator vs Proxy?
Both wrap with the same interface. A decorator adds features and is meant to be stacked by the client; a proxy controls access to one real object (lazy, auth, remote) and usually manages its lifecycle.
???
??? Adapter vs Facade?
An adapter converts one interface into another that clients expect; a facade gives a new, simpler interface over many classes.
???

### Traps

- Using inheritance to add logging to 5 classes (5 subclasses) instead of one decorator.
- A facade that turns into a God class holding all business logic.
"""),

("s3", "Behavioural: Strategy, Observer, State", ["cL2-3"], r"""
These three appear in almost every LLD problem: **Strategy** for swappable rules, **Observer** for "notify everyone when X happens", **State** for objects whose behaviour depends on their status.

### Strategy: interchangeable algorithms behind one interface

```python
class SpotAllocation(Protocol):
    def pick(self, free_spots: list) -> "Spot | None": ...

class NearestToGate:
    def pick(self, spots): return min(spots, key=lambda s: s.distance, default=None)

class FillLowestFloorFirst:
    def pick(self, spots): return min(spots, key=lambda s: (s.floor, s.number), default=None)

class ParkingLot:
    def __init__(self, allocation: SpotAllocation): self.allocation = allocation
```

### Observer: publish events to subscribers

[[svg:observer]]

```python
from collections import defaultdict

class EventBus:
    def __init__(self): self.subs = defaultdict(list)
    def subscribe(self, event_type, handler): self.subs[event_type].append(handler)
    def publish(self, event):
        for h in self.subs[type(event)]:
            h(event)                      # in production: async / queued, errors isolated

@dataclass
class OrderPlaced: order_id: int; user: str

bus = EventBus()
bus.subscribe(OrderPlaced, lambda e: print("email", e.user))
bus.subscribe(OrderPlaced, lambda e: print("reserve stock", e.order_id))
bus.publish(OrderPlaced(42, "aviral"))
```

### State: one class per state

[[svg:state]]

```python
class State:
    def insert_coin(self, m): raise RuntimeError("not allowed now")
    def select(self, m, item): raise RuntimeError("not allowed now")

class Idle(State):
    def insert_coin(self, m): m.state = HasMoney()

class HasMoney(State):
    def select(self, m, item):
        if m.stock[item] == 0: raise RuntimeError("sold out")
        m.stock[item] -= 1; print("dispensing", item)
        m.state = SoldOut() if sum(m.stock.values()) == 0 else Idle()

class SoldOut(State): pass

class VendingMachine:
    def __init__(self, stock): self.stock, self.state = stock, Idle()
    def insert_coin(self): self.state.insert_coin(self)
    def select(self, item): self.state.select(self, item)
```

### Why / trade-offs

- Strategy and State look the same in code. Strategy is chosen **from outside** (config, user choice); State changes **itself** as events happen.
- Observer decouples the publisher from subscribers, but control flow becomes harder to trace; failures in one subscriber must not break the others.

### Interview Q&A

??? Strategy vs State?
Same structure (an interface with several implementations held by a context). Strategy: the client picks the algorithm. State: the object switches its own state object as it transitions.
???
??? Where have you seen Observer in real systems?
UI event listeners, Django signals, webhooks, pub/sub with Kafka (the distributed version).
???
??? When would you NOT use the State pattern?
With two or three states and simple transitions, an enum plus a transition table is clearer.
???

### Traps

- A giant `if self.status == ...` in every method (that is exactly what State replaces).
- Observers that call back into the subject and cause infinite loops.
"""),

("s4", "Behavioural: Command, Chain of Responsibility, Template Method", ["cL2-4"], r"""
### Command: turn a request into an object

Useful for **undo/redo**, queues of jobs, and logging actions.

```python
class Command(Protocol):
    def execute(self) -> None: ...
    def undo(self) -> None: ...

class InsertText:
    def __init__(self, doc, pos, text): self.doc, self.pos, self.text = doc, pos, text
    def execute(self): self.doc.insert(self.pos, self.text)
    def undo(self): self.doc.delete(self.pos, len(self.text))

class Editor:
    def __init__(self): self.history: list[Command] = []
    def run(self, cmd): cmd.execute(); self.history.append(cmd)
    def undo(self):
        if self.history: self.history.pop().undo()
```

### Chain of responsibility: pass a request along handlers

[[svg:chain]]

```python
class Handler:
    def __init__(self, nxt=None): self.nxt = nxt
    def handle(self, req):
        return self.nxt.handle(req) if self.nxt else None

class Auth(Handler):
    def handle(self, req):
        if not req.get("token"): return 401
        return super().handle(req)

class Validate(Handler):
    def handle(self, req):
        if "amount" not in req: return 400
        return super().handle(req)

class Create(Handler):
    def handle(self, req): return 201

pipeline = Auth(Validate(Create()))
print(pipeline.handle({"token": "t", "amount": 5}))   # 201
```

Also used for: ATM cash dispensing (₹500 handler → ₹200 → ₹100), support escalation (L1 → L2 → manager), logging levels.

### Template method: fixed skeleton, steps filled by subclasses

```python
from abc import ABC, abstractmethod

class ReportExporter(ABC):
    def export(self, rows):                # the template: order is fixed
        data = self.fetch(rows)
        body = self.format(data)
        self.write(body)

    def fetch(self, rows): return rows     # default step
    @abstractmethod
    def format(self, data) -> str: ...
    def write(self, body): print(body)

class CsvExporter(ReportExporter):
    def format(self, data): return "\n".join(",".join(map(str, r)) for r in data)
```

### Why / trade-offs

- Command costs one class per action but buys undo, queuing and auditing for free.
- Template method uses inheritance; when steps vary independently, Strategy (composition) is more flexible.

### Interview Q&A

??? How would you implement undo/redo?
Command objects with `execute`/`undo`, an undo stack and a redo stack; running a new command clears the redo stack.
???
??? Template method vs Strategy?
Template method fixes the algorithm's skeleton in a base class and lets subclasses override steps (inheritance). Strategy swaps a whole algorithm object at runtime (composition).
???

### Traps

- A chain with no terminal handler: requests silently return None.
- Forgetting to clear the redo stack after a new command.
"""),

("s5", "Concurrency in LLD: thread safety, producer–consumer", ["cL2-5"], r"""
LLD interviewers often finish with "now 10 gates call `park()` at the same time". You need to show where shared state is, how you protect it, and that you won't deadlock.

[[svg:lock]]

### Concepts

- **Find shared mutable state**: free-spot sets, counters, maps of bookings, inventory.
- **Make check-then-act atomic**: "is the seat free? then book it" must happen under one lock (or one atomic DB statement), otherwise two users book the same seat.
- **Lock granularity**: start with one lock in the service; mention per-entity locks (per show, per floor) to scale, and a consistent lock order to avoid deadlock.
- **Thread-safe structures**: `queue.Queue`, `collections.deque` appends/pops, `threading.local`.
- **Producer–consumer** for async work: request threads enqueue jobs (emails, receipts), worker threads consume them.
- **Idempotency**: retried requests must not double-book (idempotency keys).

```python
import threading

class SeatInventory:
    def __init__(self, seats):
        self.free = set(seats)
        self.locks = {s: threading.Lock() for s in seats}   # per-seat locks
        self.held: dict[str, str] = {}

    def book(self, user, seats: list[str]) -> bool:
        seats = sorted(seats)                                # global order → no deadlock
        locks = [self.locks[s] for s in seats]
        for l in locks: l.acquire()
        try:
            if not all(s in self.free for s in seats):       # check
                return False
            for s in seats:                                  # then act, under the same locks
                self.free.discard(s); self.held[s] = user
            return True
        finally:
            for l in reversed(locks): l.release()
```

### Why / trade-offs

- In real systems the database often does this for you: `UPDATE seats SET user = ? WHERE id = ? AND user IS NULL` succeeds for exactly one caller.
- Distributed instances need distributed coordination (DB row locks, Redis locks with expiry, or partitioning by key so one worker owns each show). See H3.

### Interview Q&A

??? Two users click the last seat at the same time. How do you make sure only one gets it?
Make check-and-book atomic: a lock around both steps in memory, or a conditional UPDATE / `SELECT ... FOR UPDATE` in the database.
???
??? How do you avoid deadlock when booking multiple seats?
Acquire seat locks in a fixed (sorted) order, or use one lock per show.
???

### Traps

- Locking only the write and not the check.
- Holding a lock while calling a payment API (seconds of blocking). Hold the seat with an expiry instead.
"""),

("s6", "How to run a machine-coding round", ["cL2-6"], r"""
A machine-coding round (Flipkart, Swiggy, Uber, PhonePe, Atlassian, many startups) gives 60–120 minutes to build a working, extensible program, usually in-memory, with no UI.

[[svg:round]]

### Process (also in L1 section 3)

1. Read the problem twice; list requirements as must-have / good-to-have.
2. Write models (enums + dataclasses) first: they are fast and anchor everything else.
3. Code one complete happy path and run it before adding features.
4. Add the remaining must-haves; add good-to-haves only if time remains.
5. Handle errors with custom exceptions and clear messages.
6. Leave 10 minutes for a demo, a few tests and a README of assumptions.

### Evaluation checklist

- [ ] Runs without errors and demonstrates every must-have.
- [ ] Separation: models / strategies / service / main.
- [ ] Extensible: interfaces where behaviour varies; adding a type doesn't edit old code.
- [ ] No God class; methods under ~20 lines.
- [ ] Input validation and clear exceptions.
- [ ] Thread safety discussed (and implemented where cheap).
- [ ] Names read like the problem statement.

```text
parking_lot/
  models.py        # enums, dataclasses
  strategies.py    # pricing, allocation interfaces + implementations
  service.py       # ParkingLotService: park(), unpark(), status()
  exceptions.py
  main.py          # demo of every requirement
  test_service.py  # pytest
```

### Interview Q&A

??? What do you do if you realise your model is wrong halfway?
Say so, explain the better model, and refactor the smallest part that unblocks you; interviewers value the reasoning.
???
??? Should you use a database in a machine-coding round?
Usually no: in-memory repositories behind an interface, so a real database could be plugged in later.
???

### Traps

- Spending 40 minutes on perfect class diagrams and not running any code.
- Printing inside domain classes instead of returning values (hard to test).
"""),
]

SHORT = {
"s1": ["Singleton: double-checked locking; in Python prefer a module-level instance.", "Factory: create by key → interface; use a registry, not if/elif.", "Abstract factory: matching families of products.", "Builder: many optional steps, fluent API, validate in build()."],
"s2": ["Adapter: converts an interface. Facade: simplifies a subsystem.", "Decorator: same interface, adds behaviour, stackable, order matters.", "Proxy: same interface, controls access (lazy, auth, cache, remote)."],
"s3": ["Strategy: client picks the algorithm. State: object switches itself.", "Observer: subject notifies a list of subscribers; isolate failures.", "State replaces if status == ... in every method."],
"s4": ["Command: request as object → undo/redo, queues, audit.", "Chain: handlers pass or stop the request (middleware, ATM notes).", "Template method: fixed skeleton in base class, steps in subclasses."],
"s5": ["Find shared mutable state; make check-then-act atomic.", "Start with one lock, then per-entity locks + global order.", "DB conditional UPDATE is often the real lock.", "Never hold a lock during a network call."],
"s6": ["Models first, one runnable happy path, then features.", "models / strategies / service / main / tests.", "Custom exceptions, no prints in domain classes.", "Keep 10 min for demo + README."],
}

QUIZ = [
("Make a singleton thread-safe in a lazy way:", ["Check once, no lock", "Double-checked locking", "Use two instances"], 1, "Check, lock, check again, create."),
("You want `NotifierFactory.create('whatsapp')` to work without editing the factory. Use…", ["A registry the new class registers into", "More if/elif", "A singleton"], 0, "Open/closed creation."),
("Building a complex HTTP request with many optional parts fits…", ["Builder", "Adapter", "Observer"], 0, "Step-by-step construction."),
("Wrap a third-party payment SDK to match your `PaymentGateway` interface:", ["Decorator", "Adapter", "Facade"], 1, "Interface conversion."),
("Add logging, retries and caching around an HTTP client without subclasses:", ["Decorator", "Template method", "Singleton"], 0, "Stackable wrappers."),
("A protection proxy…", ["Adds features to stack", "Checks permissions before delegating", "Converts interfaces"], 1, "Proxies control access."),
("The user chooses 'cheapest route' or 'fastest route'. Pattern?", ["State", "Strategy", "Command"], 1, "Client-selected algorithm."),
("An order goes Created → Paid → Shipped and behaviour differs in each. Pattern?", ["State", "Facade", "Builder"], 0, "Behaviour depends on internal state."),
("Undo/redo in a text editor is usually built with…", ["Command", "Observer", "Proxy"], 0, "Each action knows how to undo itself."),
("Web-framework middleware (auth → rate limit → validation) is…", ["Chain of responsibility", "Abstract factory", "Singleton"], 0, "Each handler passes or stops."),
("Two users book the last seat at once. The key fix is…", ["Lock only the write", "Make check-and-book atomic", "Retry both"], 1, "Check-then-act must be atomic."),
("Booking seats A3 and A1 with per-seat locks; how to avoid deadlock?", ["Lock in sorted order", "Lock in request order", "Use no locks"], 0, "Global order breaks circular wait."),
]

HANDS = [
("Pattern kata", "Implement each of the 14 patterns in a file of ≤40 lines with a tiny demo (reuse the snippets here, then change the domain).", "3 h"),
("Refactor with State", "Write a vending machine with if/elif on a status string, then refactor to the State pattern and compare.", "40 min"),
("Event bus", "Build the EventBus with per-subscriber error isolation and an async version using a queue + worker thread.", "45 min"),
("Undo/redo editor", "Command-based editor supporting insert, delete, undo, redo; pytest the redo-clearing rule.", "40 min"),
("Concurrent booking test", "Run SeatInventory.book from 50 threads for the same seats; assert each seat is booked once.", "30 min"),
]

READ = [
("Refactoring Guru: design patterns catalogue", "https://refactoring.guru/design-patterns/catalog", "1–4", "Each pattern's page (diagrams + Python)"),
("Python patterns guide (Brandon Rhodes)", "https://python-patterns.guide/", "1–4", "Pythonic takes on GoF patterns"),
("Awesome low-level design (GitHub)", "https://github.com/ashishps1/awesome-low-level-design", "6", "Machine-coding problems"),
]

TOPIC = {"id": "L2", "title": "Design patterns", "sec": "L2", "map": "map", "quizItem": None,
         "intro": "About 19 h. Learn each pattern as 'the problem it solves' plus a short Python version. In interviews you name a pattern only when the problem shows the variation it handles. Pass mark: 10/12.",
         "handsIntro": "Add a <code>patterns/</code> folder to your <code>lld</code> repo: one runnable file per pattern.",
         "extra": "<i>Head First Design Patterns</i> (2nd ed.) is the friendliest book; the GoF book is the reference."}
