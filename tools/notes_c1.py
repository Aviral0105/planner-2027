"""C1 · OOP + Python internals: full notes, short notes, quiz, hands-on, reading."""

SECTIONS = [
("s1", "Classes, objects and the four pillars", ["cC1-1"], r"""
A class is a blueprint that bundles **state** (attributes) with **behaviour** (methods); an object is one instance of it. In Python a class is itself an object (an instance of `type`), which is why you can pass classes around and create them at runtime.

### Concepts

- **Instance vs class attributes**: `self.x` lives in the instance's `__dict__`; an attribute set in the class body is shared by all instances.
- **Methods**: an instance method gets `self`; `@classmethod` gets `cls` (alternative constructors like `Date.from_string`); `@staticmethod` gets neither (a plain function namespaced in the class).
- **Encapsulation**: hide internal state behind a small interface. Python has no `private`: `_x` is a convention, `__x` triggers name mangling to `_ClassName__x` (avoids clashes in subclasses; it is not security). Use `@property` to add validation later without changing callers.
- **Abstraction**: expose *what* an object does, not *how*. In Python: an abstract base class or a `Protocol`.
- **Inheritance**: a subclass reuses and extends a parent ("is-a"). Python supports multiple inheritance.
- **Polymorphism**: one interface, many implementations. Python adds **duck typing**: if it has `.read()`, it is file-like, no shared base class needed.

[[svg:lookup]]

This order is why `@property` beats an instance attribute of the same name, and why `__getattr__` is a safe fallback for proxies.

```python
class Account:
    interest = 0.04            # class attribute, shared

    def __init__(self, owner, balance=0):
        self.owner = owner      # instance attribute
        self._balance = balance # "internal" by convention

    @property
    def balance(self):
        return self._balance

    def deposit(self, amt):
        if amt <= 0:
            raise ValueError("amount must be positive")
        self._balance += amt

    @classmethod
    def from_csv(cls, row: str):
        owner, bal = row.split(",")
        return cls(owner, float(bal))
```

### Why / trade-offs

- OOP pays off when state and the rules guarding it belong together (an account must never go negative). For pure data transformation, plain functions are often simpler.
- Deep inheritance trees are brittle: a change in a parent silently changes every child. Prefer shallow hierarchies plus composition (section 4).
- `@property` lets you start with a plain attribute and add logic later without breaking callers, which is why Python rarely uses Java-style getters.

### Interview Q&A

??? `@classmethod` vs `@staticmethod`?
A classmethod receives the class, so it works correctly for subclasses (`SavingsAccount.from_csv` returns a `SavingsAccount`). A staticmethod receives nothing; use it for a helper that logically belongs to the class.
???
??? Does Python have private members?
No enforcement. `_x` signals internal use; `__x` is name-mangled to `_Class__x` to avoid accidental override in subclasses. Anyone can still reach it.
???
??? Explain polymorphism with an example.
`len()` works on lists, strings and dicts because each implements `__len__`. Callers depend on the behaviour, not the type.
???
??? Abstraction vs encapsulation?
Abstraction is the interface you expose (design level). Encapsulation is hiding the state behind it (implementation level).
???

### Traps

- A mutable class attribute (`items = []` in the class body) is shared by every instance; appending in one shows up in all. Initialise it in `__init__`.
- `self.interest = 0.05` on one instance creates a new instance attribute; it does not change the class attribute for others.
- Saying "everything must be a class": classes are a tool, not a rule.
"""),

("s2", "Inheritance: MRO, super(), abc, dataclasses", ["cC1-2"], r"""
With multiple inheritance Python decides which parent's method runs using the **Method Resolution Order (MRO)**, computed by the C3 linearisation algorithm. `super()` does not mean "my parent": it means "the next class in the MRO of the object I'm called on".

[[svg:mro]]

### Concepts

- **MRO**: inspect with `ClassName.__mro__`. C3 guarantees each class appears before its parents, and the left-to-right order of bases is kept.
- **Diamond problem**: `D(B, C)` where both `B` and `C` inherit `A`. MRO is `D → B → C → A → object`, so `A` runs once.
- **Cooperative `super()`**: every class in the chain calls `super().__init__(**kwargs)`, so each `__init__` runs exactly once. Mixins rely on this.
- **`abc.ABC` + `@abstractmethod`**: a class with an unimplemented abstract method cannot be instantiated (`TypeError` at creation, not at call time).
- **`typing.Protocol`**: structural typing. A class matches if it has the right methods, no inheritance needed. Checked by type checkers (mypy), not at runtime unless `@runtime_checkable`.
- **`@dataclass`**: generates `__init__`, `__repr__`, `__eq__` from annotated fields. `frozen=True` (immutable + hashable), `order=True` (comparisons), `slots=True` (less memory). Mutable defaults need `field(default_factory=list)`.

```python
class A:
    def hi(self): return "A"
class B(A):
    def hi(self): return "B" + super().hi()
class C(A):
    def hi(self): return "C" + super().hi()
class D(B, C):
    def hi(self): return "D" + super().hi()

print(D().hi())                         # DBCA  (not DBA!)
print([k.__name__ for k in D.__mro__])  # ['D', 'B', 'C', 'A', 'object']
```

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

@dataclass(frozen=True)
class Rect(Shape):
    w: float
    h: float
    def area(self): return self.w * self.h
```

### Why / trade-offs

- ABCs give an early, loud failure when a subclass forgets a method; Protocols give flexibility for code you don't own. ABC inside your own hierarchy, Protocol at boundaries.
- Dataclasses remove boilerplate for value objects. Use `frozen=True` for anything used as a dict key or shared across threads.
- Multiple inheritance is fine for small **mixins** (`LoggingMixin`, `JsonMixin`); it gets painful when two parents both hold state.

### Interview Q&A

??? What does `super()` actually call?
The next class after the current one in the MRO of `type(self)`. In the diamond above, `B`'s `super()` calls `C`, not `A`.
???
??? How does Python solve the diamond problem?
C3 linearisation gives one consistent order where each class appears once and before its parents; cooperative `super()` walks it.
???
??? ABC vs Protocol?
ABC is nominal (you must inherit) and enforced at instantiation. Protocol is structural (any class with the methods fits) and checked statically.
???
??? Why can't a dataclass field default be `[]`?
It would be shared by every instance; dataclasses raise `ValueError` and force `field(default_factory=list)`.
???

### Traps

- Calling `Parent.__init__(self)` directly in a multiple-inheritance chain: some `__init__`s run twice, others never.
- `class X(A, B)` where `B` is a subclass of `A`: `TypeError: Cannot create a consistent method resolution order`.
- Assuming `frozen=True` makes nested objects immutable: a frozen dataclass holding a list still lets you mutate the list.
"""),

("s3", "Dunder methods and the data model", ["cC1-3"], r"""
Dunder methods are how your class plugs into Python's syntax: `a + b` calls `a.__add__(b)`, `len(x)` calls `x.__len__()`, `for i in x` calls `x.__iter__()`. Implement the right ones and your object behaves like a built-in.

[[svg:create]]

### Concepts

| Group | Methods | Triggered by |
| --- | --- | --- |
| Creation | `__new__`, `__init__`, `__del__` | `Cls()` |
| Text | `__repr__`, `__str__`, `__format__` | REPL / `repr()`; `print()`; f-strings |
| Comparison | `__eq__`, `__lt__`, `__hash__` | `==`, `<`, dict keys and sets |
| Containers | `__len__`, `__getitem__`, `__contains__`, `__iter__` | `len`, `x[i]`, `in`, `for` |
| Arithmetic | `__add__`, `__radd__`, `__iadd__` | `+`, reversed `+`, `+=` |
| Callables | `__call__` | `obj()` |
| Context | `__enter__`, `__exit__` | `with` (section 6) |
| Attributes | `__getattr__`, `__getattribute__`, `__setattr__`, `__slots__` | attribute access and storage |

```python
from functools import total_ordering

@total_ordering
class Money:
    __slots__ = ("paise",)
    def __init__(self, rupees): self.paise = round(rupees * 100)
    def __repr__(self): return f"Money({self.paise / 100:.2f})"
    def __eq__(self, o): return isinstance(o, Money) and self.paise == o.paise
    def __lt__(self, o): return self.paise < o.paise
    def __hash__(self): return hash(self.paise)
    def __add__(self, o):
        if not isinstance(o, Money): return NotImplemented
        m = Money(0); m.paise = self.paise + o.paise; return m
    def __radd__(self, o):           # makes sum([...]) work (0 + Money)
        return self if o == 0 else NotImplemented

print(sum([Money(10.5), Money(2.25)]))   # Money(12.75)
```

### Why / trade-offs

- `__repr__` should be unambiguous (ideally valid code to recreate the object); `__str__` is for end users. If you write only one, write `__repr__`.
- Returning `NotImplemented` (not raising) lets Python try the other operand's reflected method, so mixed types can still work.
- `__slots__` removes the per-instance `__dict__`: much less memory for millions of small objects, but no dynamic attributes and trickier inheritance.
- `__getattr__` runs only when normal lookup fails (safe for proxies); `__getattribute__` runs on every access (easy infinite recursion).

### Interview Q&A

??? `__new__` vs `__init__`?
`__new__` creates and returns the instance; `__init__` initialises it. Override `__new__` for immutables (subclassing `int`, `str`, `tuple`) or singletons.
???
??? You define `__eq__`. What happens to `__hash__`?
Python sets `__hash__ = None`, so the object becomes unhashable unless you define `__hash__` too. Equal objects must have equal hashes.
???
??? How does `for` work under the hood?
It calls `iter(obj)` (→ `__iter__`), then `next()` (→ `__next__`) until `StopIteration`. With no `__iter__`, it falls back to `__getitem__` with 0, 1, 2…
???
??? What does `@total_ordering` do?
From `__eq__` plus one of `__lt__`/`__le__`/`__gt__`/`__ge__`, it generates the rest.
???

### Traps

- Raising `TypeError` inside `__add__` instead of returning `NotImplemented` blocks the reflected operation.
- A `__hash__` based on mutable fields: change the field after inserting into a set and the object becomes unfindable.
- Relying on `__del__` for cleanup: timing is not guaranteed. Use a context manager.
"""),

("s4", "SOLID and composition over inheritance", ["cC1-4"], r"""
SOLID is five rules for classes that stay easy to change. In LLD rounds you are judged less on naming them and more on whether your design shows them without being asked.

| Principle | One-line rule | Smell that breaks it | Fix |
| --- | --- | --- | --- |
| **S**ingle responsibility | One reason to change | `Invoice` that calculates, prints and emails | `Invoice`, `InvoicePrinter`, `InvoiceMailer` |
| **O**pen/closed | Add behaviour by adding code, not editing | `if type == "upi": … elif "card": …` growing forever | `PaymentMethod` interface + one class each |
| **L**iskov substitution | A subclass works anywhere its parent does | `Square(Rectangle)` where width also sets height | Share a `Shape` interface instead |
| **I**nterface segregation | Many small interfaces beat one fat one | `Printer` forcing `fax()` on a basic printer | `Printable`, `Scannable`, `Faxable` |
| **D**ependency inversion | Depend on abstractions, inject concretes | `OrderService` creates `MySQLRepo()` itself | Pass a `Repo` into the constructor |

**Composition over inheritance**: build behaviour by holding objects ("has-a") rather than extending them ("is-a").

[[svg:compose]]

```python
from typing import Protocol

class Notifier(Protocol):
    def send(self, to: str, msg: str) -> None: ...

class EmailNotifier:
    def send(self, to, msg): print(f"email {to}: {msg}")

class SmsNotifier:
    def send(self, to, msg): print(f"sms {to}: {msg}")

class OrderService:                       # DIP + composition
    def __init__(self, notifier: Notifier):
        self.notifier = notifier
    def place(self, user, item):
        # ... save order ...
        self.notifier.send(user, f"order placed: {item}")

OrderService(SmsNotifier()).place("aviral", "book")   # swap without editing
```

### Why / trade-offs

- Inheritance couples the child to the parent's internals; composition couples only to an interface, so parts can be swapped and tested with fakes.
- Use inheritance when the "is-a" is real and stable (`HTTPError(Exception)`); composition for capabilities that vary (notifiers, storage, pricing rules).
- Over-applying SOLID creates 15 tiny classes for a 50-line problem. In interviews, state the trade-off: "I'd keep this as one class until a second payment type appears."

### Interview Q&A

??? Give a real Liskov violation.
`Square(Rectangle)`: code that sets `width=5, height=10` and expects area 50 gets 100. The subclass breaks the parent's contract.
???
??? How does dependency injection help testing?
You pass a fake repo or notifier into the constructor, so the unit test runs without a database or network.
???
??? Why prefer composition?
Lower coupling, runtime swapping, no fragile base class, no deep hierarchies to reason about.
???
??? Which design patterns are composition in disguise?
Strategy, Decorator, Observer, Adapter: all hold an object behind an interface.
???

### Traps

- Reciting the five letters but designing a God class anyway in the machine-coding round.
- Using inheritance just to reuse two helper methods; that is what a helper module or a held object is for.
- Confusing dependency *inversion* (a principle) with dependency *injection* (a technique that implements it).
"""),

("s5", "Python gotchas interviewers love", ["cC1-5"], r"""
Most Python "trick" questions come from one idea: variables are **names bound to objects**, and some objects are mutable. Predict each output before running it.

[[svg:alias]]

### Concepts

- **Names, not boxes**: `b = a` binds a second name to the same object. Python is "call by sharing": a function can mutate a passed list but cannot rebind the caller's name.
- **Mutable vs immutable**: `list`, `dict`, `set` and most custom objects are mutable; `int`, `str`, `tuple`, `frozenset` are not.
- **`is` vs `==`**: `is` = same object; `==` = equal value (`__eq__`). Use `is` only for `None`, `True`/`False`, sentinels.
- **Copying**: `copy.copy` duplicates the outer container only; `copy.deepcopy` recurses.
- **Scope (LEGB)**: Local → Enclosing → Global → Built-in. Assigning to a name anywhere in a function makes it local for the whole function (`nonlocal` / `global` change that).
- **Late-binding closures**: a closure looks up variables when it runs, not when it is created.

```python
# 1. Mutable default argument
def add(x, bucket=[]):
    bucket.append(x); return bucket
add(1); print(add(2))          # [1, 2]  (default made once, at def time)
# fix: def add(x, bucket=None): bucket = [] if bucket is None else bucket

# 2. Shared rows
grid = [[0] * 3] * 3
grid[0][0] = 1; print(grid)    # [[1,0,0],[1,0,0],[1,0,0]]

# 3. Late binding
fns = [lambda: i for i in range(3)]
print([f() for f in fns])      # [2, 2, 2]     fix: lambda i=i: i

# 4. UnboundLocalError
count = 0
def inc():
    count += 1                 # assignment makes `count` local

# 5. Integer caching (CPython detail)
a = 256; b = 256; print(a is b)   # True  (-5..256 are cached)
a = 257; b = 257; print(a is b)   # may be False; never rely on it

# 6. Tuple holding a list
t = ([1],); t[0] += [2]        # raises TypeError AND t is now ([1, 2],)
```

### Why / trade-offs

- Default arguments are evaluated once because `def` runs once; this is also why defaults can be used as a cache on purpose.
- `is` is O(1) and cannot be overridden, which is why `x is None` is the idiom (a custom `__eq__` could lie).
- Late binding is what makes closures cheap and lets decorators read updated config; the cost is the loop surprise above.

### Interview Q&A

??? Is Python pass-by-value or pass-by-reference?
Neither exactly: call by sharing. The function gets a reference to the same object; mutating it is visible outside, rebinding the parameter is not.
???
??? Why is `[[0]*3]*3` wrong?
`*` repeats the reference to the same inner list three times.
???
??? Shallow vs deep copy for a list of dicts?
Shallow gives a new list holding the same dicts; editing a dict shows in both. Deep copy duplicates the dicts too.
???
??? Are dicts ordered?
Yes, insertion order is guaranteed since Python 3.7.
???

### Traps

- Modifying a list while iterating over it (skips elements). Iterate over a copy or build a new list.
- `except:` with no type swallows `KeyboardInterrupt`; use `except Exception:`.
- Using `a is b` to compare strings or numbers.
"""),

("s6", "Generators, decorators, context managers", ["cC1-6"], r"""
Three tools that show you write Pythonic code: **generators** for lazy data, **decorators** for cross-cutting behaviour, **context managers** for guaranteed cleanup.

[[svg:gen]]

### Concepts

- **Iterator protocol**: an iterator has `__iter__` (returns itself) and `__next__` (raises `StopIteration` when done). An iterable just has `__iter__`.
- **Generator**: a function with `yield`. Calling it returns a generator object; each `next()` runs until the next `yield` and pauses with local state saved. Memory stays O(1) however long the sequence.
- **Generator expression**: `(x*x for x in data)`, the lazy cousin of a list comprehension. `yield from sub` delegates.
- **Decorator**: `@d` above `def f` means `f = d(f)`. Always use `functools.wraps`.
- **Decorator with arguments**: three levels: `retry(times=3)` returns the real decorator.
- **Context manager**: `__enter__`/`__exit__`. `__exit__` runs even if the block raises; returning `True` suppresses the exception. `contextlib.contextmanager` builds one from a generator.

[[svg:deco]]

```python
import time, functools
from contextlib import contextmanager

def read_big(path):                 # generator: 10 GB file, constant memory
    with open(path) as f:
        for line in f:
            if "ERROR" in line:
                yield line.rstrip()

def retry(times=3):                 # decorator with arguments
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception:
                    if attempt == times: raise
        return wrapper
    return deco

@contextmanager
def timer(label):                   # context manager from a generator
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label}: {time.perf_counter() - start:.3f}s")

with timer("sum"):
    sum(x * x for x in range(10**6))
```

### Why / trade-offs

- Generators trade random access and reuse (exhausted after one pass) for memory: ideal for streams, pipelines, large files.
- Decorators keep logging, auth, caching and retries out of business logic; the cost is an extra call layer and harder stack traces.
- `with` turns "remember to close" into a guarantee: files, locks, DB transactions.

### Interview Q&A

??? Generator vs list: when to use which?
Generator when you pass over data once or it is too big for memory; list when you need indexing, `len`, or multiple passes.
???
??? What does `functools.wraps` fix?
Without it the decorated function reports the wrapper's `__name__`, `__doc__` and signature, which breaks debugging, docs and some frameworks.
???
??? How does `@lru_cache` work and what's the catch?
It stores results keyed by arguments with LRU eviction. Arguments must be hashable, and on methods it keeps `self` alive (memory leak risk).
???
??? What happens if an exception is raised inside `with`?
`__exit__` receives type, value and traceback; cleanup runs; the exception propagates unless `__exit__` returns `True`.
???

### Traps

- Iterating a generator twice: the second loop silently does nothing.
- Forgetting `return` inside the wrapper, so the decorated function returns `None`.
- In a `@contextmanager` generator, not wrapping `yield` in `try/finally`, so cleanup is skipped on error.
"""),

("s7", "GIL, threading, multiprocessing, asyncio", ["cC1-7"], r"""
The rule to remember: **I/O-bound → threads or asyncio; CPU-bound → processes.** The reason is the Global Interpreter Lock.

[[svg:conc]]

### Concepts

- **GIL**: in standard CPython only one thread runs Python bytecode at a time. It protects reference counting without a lock on every object. Threads release it while waiting on I/O and inside many C extensions (NumPy, hashing, compression).
- **Free-threaded Python**: PEP 703 added an optional no-GIL build (`python3.13t`), experimental in 3.13 and officially supported (not the default) from 3.14. Mention it as "changing", not the norm.
- **Concurrency vs parallelism**: concurrency = many tasks interleaved; parallelism = running at the same instant on several cores.
- **`threading`**: OS threads, shared memory, need `Lock` for shared mutable state. Good for many blocking calls.
- **`multiprocessing` / `ProcessPoolExecutor`**: separate interpreters, each with its own GIL → true parallel CPU work. Data is pickled between processes.
- **`asyncio`**: one thread, one event loop, cooperative tasks. `await` hands control back while waiting. Thousands of connections cheaply; one blocking call freezes everything.

| Workload | Best tool | Why |
| --- | --- | --- |
| 1,000 HTTP calls | `asyncio` or a thread pool | Waiting dominates; GIL released during I/O |
| Resize 10,000 images | `ProcessPoolExecutor` | CPU-bound; needs several cores |
| Web server (FastAPI) | `asyncio` | Many idle connections, low per-task cost |
| Blocking library inside async code | `await asyncio.to_thread(fn)` | Keeps the event loop free |

```python
import asyncio, time
from concurrent.futures import ProcessPoolExecutor

async def fetch(i):
    await asyncio.sleep(1)          # stands in for a network call
    return i

async def main():
    t = time.perf_counter()
    res = await asyncio.gather(*(fetch(i) for i in range(100)))
    print(len(res), f"{time.perf_counter() - t:.1f}s")   # 100 1.0s, not 100s

def cpu(n): return sum(i * i for i in range(n))

if __name__ == "__main__":
    asyncio.run(main())
    with ProcessPoolExecutor() as ex:          # uses all cores
        print(sum(ex.map(cpu, [5_000_000] * 8)))
```

### Why / trade-offs

- Threads share memory (cheap communication, race risk); processes don't (safe, but pickling cost and more RAM).
- asyncio has the lowest overhead per task but "colours" your code: everything on the path must be `async`.
- The GIL does not make your code thread-safe: `count += 1` is several bytecodes and can still race.

### Interview Q&A

??? Why does Python have a GIL?
It makes CPython's reference counting and C extensions simple and fast single-threaded. Removing it needs per-object locking, which the free-threaded build does at some single-thread cost.
???
??? Will 4 threads speed up a CPU-heavy loop 4×?
No, in standard CPython they take turns on the GIL; use processes or move the loop into NumPy/C.
???
??? asyncio vs threads for 10k connections?
asyncio: one thread, tiny per-task memory, no locks. 10k OS threads cost far more memory and context switching.
???
??? Is `list.append` thread-safe?
A single `append` is atomic in CPython, but read-modify-write sequences are not; use a `Lock` or `queue.Queue`.
???

### Traps

- `time.sleep()` or `requests.get()` inside `async def`: blocks the whole loop. Use `await asyncio.sleep()` and an async client.
- Forgetting `if __name__ == "__main__":` with multiprocessing on Windows/macOS → endless process spawning.
- Saying "the GIL makes Python single-threaded": threads exist and help a lot for I/O.
"""),
]

SHORT = {
"s1": ["Class = state + behaviour. Object = one instance. Classes are objects too (instances of type).",
       "classmethod gets cls (alt constructors, subclass-safe). staticmethod gets nothing.",
       "_x = convention, __x = name mangling (_Class__x). No real private.",
       "Lookup: data descriptor → instance __dict__ → class/MRO → __getattr__ → AttributeError.",
       "Trap: items = [] in class body is shared by all instances."],
"s2": ["super() = next class in the MRO of type(self), not 'my parent'.",
       "Diamond D(B,C): MRO D → B → C → A → object. D().hi() = 'DBCA'.",
       "ABC: fails at instantiation. Protocol: structural, checked by mypy.",
       "@dataclass(frozen=True) = immutable + hashable. Mutable default → field(default_factory=list).",
       "Never call Parent.__init__ directly with multiple inheritance."],
"s3": ["__new__ creates, __init__ fills. __new__ for immutables + singletons.",
       "__repr__ for devs (unambiguous), __str__ for users. Write __repr__ first.",
       "Define __eq__ → __hash__ becomes None. Equal objects need equal hashes.",
       "Return NotImplemented (don't raise) so Python tries __radd__.",
       "for → iter() → __iter__ → next() → StopIteration.",
       "__slots__ = no __dict__, less memory, no new attributes."],
"s4": ["S: one reason to change. O: extend, don't edit. L: subclass works where parent does.",
       "I: small interfaces. D: depend on abstractions, inject the concrete thing.",
       "LSP classic: Square(Rectangle) breaks area expectations.",
       "Composition (has-a) > inheritance (is-a) for things that vary.",
       "DI makes testing easy: pass a fake into __init__."],
"s5": ["Names point at objects. b = a never copies.",
       "Call by sharing: mutation visible outside, rebinding is not.",
       "Mutable default arg is created once at def time → use None.",
       "[[0]*3]*3 = 3 refs to one row. Use a comprehension.",
       "Late binding: [lambda: i for i in range(3)] → all 2. Fix: lambda i=i: i.",
       "is = identity (use for None). == = value."],
"s6": ["Generator pauses at yield, keeps locals, O(1) memory, single pass.",
       "@d on f means f = d(f). Always functools.wraps.",
       "Decorator with args = 3 levels: retry(3) → deco → wrapper.",
       "with → __enter__/__exit__. __exit__ runs even on error; True suppresses it.",
       "@contextmanager: put yield inside try/finally."],
"s7": ["I/O-bound → asyncio or threads. CPU-bound → processes.",
       "GIL: one thread runs bytecode at a time; released during I/O and in C code.",
       "asyncio: one thread, event loop; one blocking call freezes all.",
       "GIL ≠ thread-safe: count += 1 can still race. Use Lock / Queue.",
       "Free-threaded build (PEP 703): optional, supported from 3.14, not default.",
       "multiprocessing needs if __name__ == '__main__'."],
}

QUIZ = [
("`class A: x = []` → `a, b = A(), A(); a.x.append(1); print(b.x)` prints?", ["[]", "[1]", "AttributeError"], 1, "Class attribute list is shared by all instances."),
("For `class D(B, C)` where `B` and `C` both inherit `A`, what is `D.__mro__`?", ["D, B, A, C, object", "D, B, C, A, object", "D, C, B, A, object"], 1, "C3: children before parents, base order kept."),
("A class inherits `ABC` and leaves one `@abstractmethod` unimplemented. When does it fail?", ["At class definition", "At instantiation", "When the method is called"], 1, "TypeError: Can't instantiate abstract class."),
("A class defines `__eq__` but not `__hash__`. What happens on `{obj}`?", ["Works, uses id()", "TypeError: unhashable type", "Works, uses __eq__"], 1, "Defining __eq__ sets __hash__ = None."),
("`Money` has `__add__` (returns NotImplemented for non-Money) but no `__radd__`. `sum([Money(1), Money(2)])`?", ["Money(3)", "TypeError", "3"], 1, "sum starts with 0 + Money, which needs __radd__."),
("Adding a payment type forces you to edit a long if/elif chain in `checkout()`. Which principle is broken?", ["SRP", "OCP", "ISP"], 1, "New behaviour should mean new code, not edited code."),
("`Square(Rectangle)` where setting width also sets height breaks which principle?", ["LSP", "DIP", "OCP"], 0, "The subclass breaks the parent's contract."),
("`def f(x, l=[]): l.append(x); return l` → `f(1); print(f(2))` prints?", ["[2]", "[1, 2]", "[[1], 2]"], 1, "The default list is created once at def time."),
("`print([g() for g in [lambda: i for i in range(3)]])` prints?", ["[0, 1, 2]", "[2, 2, 2]", "NameError"], 1, "Late binding: i is read when called, and it is 2."),
("`t = ([1],); t[0] += [2]` → what happens?", ["t is ([1, 2],), no error", "TypeError, t unchanged", "TypeError, and t is ([1, 2],)"], 2, "list.__iadd__ mutates first, then tuple item assignment fails."),
("`g = (x for x in range(3)); print(list(g), list(g))` prints?", ["[0, 1, 2] [0, 1, 2]", "[0, 1, 2] []", "[] []"], 1, "Generators are exhausted after one pass."),
("A decorator without `functools.wraps` wraps `def report()`. What is `report.__name__`?", ["report", "wrapper (the inner function's name)", "deco"], 1, "The wrapper replaces the original's metadata."),
("Parse 50,000 JSON files with heavy pure-Python processing. Best tool?", ["threading", "asyncio", "ProcessPoolExecutor"], 2, "CPU-bound work; threads share one GIL."),
("Five tasks each run `time.sleep(2)` inside `async def`, started with `asyncio.gather`. Total time?", ["~2 s", "~10 s", "Instant"], 1, "time.sleep blocks the loop, so the tasks run one after another."),
("`Account.from_csv` is a classmethod returning `cls(...)`. `SavingsAccount.from_csv(row)` returns?", ["An Account", "A SavingsAccount", "TypeError"], 1, "cls is the class it was called on."),
]

HANDS = [
("Bank ledger (sections 1, 3)", "Account with @property balance, deposit/withdraw with validation, a from_csv classmethod, __repr__, __eq__/__hash__, and Money arithmetic so sum() works.", "45 min"),
("Shapes with an ABC (section 2)", "Shape(ABC) with area and perimeter; Circle and Rect as frozen dataclasses; sort shapes by area. Print __mro__ for each.", "30 min"),
("Diamond experiment (section 2)", "Build the A/B/C/D diamond with cooperative __init__(self, **kw) that prints its name. Then call A.__init__ directly in B and watch what breaks.", "20 min"),
("Notification service, SOLID refactor (section 4)", "Start from one 60-line OrderService that saves to a dict and sends email/SMS with if/elif. Refactor into Repo, a Notifier Protocol, injected dependencies, and a fake notifier for a pytest unit test.", "60 min"),
("Gotcha file (section 5)", "Write the 6 gotchas from memory, predict each output in a comment, run, and fix each.", "20 min"),
("Log analyser (section 6)", "Generator pipeline read_lines → filter_errors → parse over a generated 1 GB log, plus a @timed decorator and a timer() context manager. Check memory stays flat with tracemalloc.", "45 min"),
("Concurrency benchmark (section 7)", "The same 8 CPU tasks and 100 simulated I/O tasks run sequentially, with threads, processes and asyncio. Put timings in a 4×2 table in the README and explain each number.", "60 min"),
]

READ = [
("Python tutorial: Classes", "https://docs.python.org/3/tutorial/classes.html", "1", "9.3–9.9"),
("The Python 2.3 MRO (C3)", "https://docs.python.org/3/howto/mro.html", "2", "First half, to the worked examples"),
("abc module", "https://docs.python.org/3/library/abc.html", "2", "ABC, abstractmethod"),
("dataclasses", "https://docs.python.org/3/library/dataclasses.html", "2", "field, frozen, slots"),
("Data model reference", "https://docs.python.org/3/reference/datamodel.html", "3", "3.3 Special method names"),
("Descriptor HowTo", "https://docs.python.org/3/howto/descriptor.html", "1, 3", "How property / classmethod work"),
("Real Python: SOLID principles in Python", "https://realpython.com/solid-principles-python/", "4", "Whole article"),
("functools", "https://docs.python.org/3/library/functools.html", "6", "wraps, lru_cache"),
("contextlib", "https://docs.python.org/3/library/contextlib.html", "6", "contextmanager"),
("asyncio", "https://docs.python.org/3/library/asyncio.html", "7", "Coroutines and tasks"),
("concurrent.futures", "https://docs.python.org/3/library/concurrent.futures.html", "7", "Executor examples"),
("PEP 703: Making the GIL optional", "https://peps.python.org/pep-0703/", "7", "Abstract + motivation"),
]

TOPIC = {"quizItem": "cC1-8", "id": "C1", "title": "OOP + Python internals", "sec": "C1", "map": "map",
         "handsIntro": "Do these in a <code>c1-oop</code> folder of your practice repo and push it. Write every line yourself; ask Claude to review afterwards.", "extra": "Optional paid book: <i>Fluent Python</i>, 2nd ed. (Ramalho), ch. 1, 6, 9, 17, 19.",
         "intro": "About 12 h in the planner. Read a section, run every code block in a Python 3.12 REPL, answer the interview questions out loud, then do its hands-on task. Pass mark for the quiz: 12/15."}
