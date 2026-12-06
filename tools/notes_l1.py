"""L1 · LLD foundations."""
import notes_svg as d

A, P = "acc", "plain"

SVG = {
"map": lambda: d.flow("l1map", "L1 in one picture: model the classes, then keep them easy to change", [
    ("1 Relationships + UML", "is-a, has-a, uses,\nhow to draw them", A), ("2 Principles", "SOLID, DRY, KISS,\nYAGNI, DI", A), ("3 Interview method", "requirements → classes\n→ code → extend", A)], cols=3),
"rels": lambda: d.cards("rels", "Six class relationships in three families, weakest to strongest", [
    ("Uses / knows", ["Dependency ⇢ dashed arrow", "  uses briefly (param, local)", "  Order ⇢ Mailer", "Association — solid line", "  knows via a field", "  Teacher — Student"], P),
    ("Has-a", ["Aggregation ◇ hollow diamond", "  parts live on their own", "  Team ◇— Player", "Composition ◆ filled diamond", "  parts die with the whole", "  House ◆— Room"], A),
    ("Is-a", ["Inheritance → hollow ▷ (solid)", "  subclass of a class", "  Car →▷ Vehicle", "Realization ⇢ hollow ▷ (dashed)", "  implements an interface", "  Card ⇢▷ PaymentMethod"], "good")]),
"lib": lambda: d.arch("lib", "Library system class diagram: ownership, links and one interface", {
    "lib": (130, 100, 190, 72, "Library", "books: list[BookItem]\nmembers: list[Member]", A),
    "book": (400, 100, 180, 56, "Book", "isbn, title, author", P), "item": (400, 230, 180, 72, "BookItem", "barcode, status\ncheckout(), return()", P),
    "mem": (130, 230, 190, 56, "Member", "id, name, loans", P), "loan": (660, 230, 140, 56, "Loan", "item, member, due", P),
    "notif": (660, 100, 160, 56, "«interface»", "Notifier.send()", "good")},
    [("lib", "item", "◆ owns (composition)"), ("lib", "mem", "◇ has (aggregation)", "", (-62, 0)), ("item", "book", "copy of", "", (34, 0)),
     ("loan", "item", "refers to"), ("path", "M610 258H560V340H130V258", "Member has many Loans", 330, 334), ("loan", "notif", "uses (overdue alert)", "dash", (-62, 0))], 360),
"method": lambda: d.flow("lldm", "How to run any LLD question (45–60 min)", [
    ("1 Clarify (5 min)", "actors, use cases,\nscope, scale", P), ("2 Entities (5 min)", "nouns → classes,\nverbs → methods", P), ("3 Relationships", "has-a / is-a,\nwhere state lives", P),
    ("4 Class diagram", "interfaces for what\nvaries (patterns)", A), ("5 Code (25 min)", "core flow first,\nrunnable, typed", A), ("6 Extend + test", "new requirement,\nconcurrency, edge cases", "good")], cols=3),
}

SECTIONS = [
("s1", "Class relationships + UML class diagrams", ["cL1-1"], r"""
LLD interviews start with a **class diagram**: boxes for classes (name, fields, methods) and lines for how they relate. Getting the relationship type right shows you understand ownership and lifetimes.

[[svg:rels]]

### Concepts

- **Class box**: three compartments: name, attributes (`- private`, `+ public`, `# protected`), methods.
- **Multiplicity** on lines: `1`, `0..1`, `*`, `1..*` (a Library has `*` Members).
- **Composition vs aggregation**: if deleting the whole should delete the parts, it is composition (Order ◆— OrderItem); if parts outlive it, aggregation (Department ◇— Employee).
- **Interface / abstract class**: `«interface»` above the name; implemented with a dashed line and hollow triangle.
- **Sequence diagrams** show one use case over time (who calls whom): useful when explaining a flow like "checkout".

[[svg:lib]]

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, timedelta

class Notifier(ABC):                     # realization target
    @abstractmethod
    def send(self, member: "Member", msg: str) -> None: ...

@dataclass
class Book:
    isbn: str; title: str; author: str

@dataclass
class BookItem:                          # composed into Library
    barcode: str; book: Book; available: bool = True

@dataclass
class Member:                            # aggregated: exists outside the library
    id: int; name: str; loans: list["Loan"] = field(default_factory=list)

@dataclass
class Loan:
    item: BookItem; member: Member; due: date

class Library:
    def __init__(self, notifier: Notifier):
        self.items: dict[str, BookItem] = {}
        self.members: dict[int, Member] = {}
        self.notifier = notifier          # dependency injected

    def checkout(self, barcode: str, member_id: int) -> Loan:
        item, m = self.items[barcode], self.members[member_id]
        if not item.available:
            raise ValueError("already loaned")
        item.available = False
        loan = Loan(item, m, date.today() + timedelta(days=14))
        m.loans.append(loan)
        return loan
```

### Why / trade-offs

- A diagram first lets the interviewer correct your model before you spend 25 minutes coding it.
- Don't draw every getter: show the classes, key fields, key methods and relationships. Detail is for code.

### Interview Q&A

??? Aggregation vs composition, with an example?
Composition: the part can't exist without the whole and is created/destroyed with it (Order and its line items). Aggregation: the part has its own life (a Team and its Players).
???
??? Association vs dependency?
Association is a lasting link stored in a field (Teacher has students). Dependency is a temporary use (a method takes a Printer parameter).
???
??? When do you use an interface in a class diagram?
Where behaviour varies or will be swapped: payment methods, notification channels, pricing strategies, storage backends.
???

### Traps

- Using inheritance for "has-a" (a Car is not an Engine).
- Drawing 20 classes before agreeing on requirements.
"""),

("s2", "SOLID, DRY / KISS / YAGNI, dependency injection", ["cL1-2"], r"""
You met SOLID in C1. In LLD rounds the interviewer watches whether your **code** follows it, especially Open/Closed (new feature = new class) and Dependency Inversion (inject interfaces).

### Concepts

- **SOLID** recap: single responsibility, open/closed, Liskov, interface segregation, dependency inversion (see C1 section 4 for the full table).
- **DRY** (don't repeat yourself): one source of truth for each piece of knowledge. Duplicated *logic* is the problem, not similar-looking lines.
- **KISS** (keep it simple): the simplest design that meets the requirements.
- **YAGNI** (you aren't gonna need it): don't build for imagined future requirements; leave a seam (an interface) instead.
- **Dependency injection**: objects receive their collaborators (constructor injection is the default) instead of creating them. Enables swapping and testing.
- **Law of Demeter**: talk to your direct collaborators, not their internals (`order.customer.address.city` is a smell).
- **Tell, don't ask**: tell an object to do something instead of pulling its data and deciding for it.
- **Cohesion high, coupling low**: each class does one related set of things and knows little about others.

```python
# Before: OrderService decides pricing for every type with if/else (breaks OCP)
class OrderService:
    def total(self, items, customer_type):
        t = sum(i.price for i in items)
        if customer_type == "gold": return t * 0.8
        elif customer_type == "silver": return t * 0.9
        return t

# After: pricing varies → interface; OrderService is closed for modification
from typing import Protocol

class Pricing(Protocol):
    def apply(self, total: float) -> float: ...

class Regular:  def apply(self, t): return t
class Gold:     def apply(self, t): return t * 0.8
class Festive:  def apply(self, t): return max(t - 200, 0)   # new rule = new class

class OrderService:
    def __init__(self, pricing: Pricing):     # constructor injection
        self.pricing = pricing
    def total(self, items) -> float:
        return self.pricing.apply(sum(i.price for i in items))
```

### Why / trade-offs

- These principles exist to make change cheap. Applying them to code that will never change costs readability.
- YAGNI and OCP pull in opposite directions; the compromise is to add an interface only where the requirements *already* show variation (two payment types → interface; one → plain class).

### Interview Q&A

??? Give an example of DRY being misapplied.
Merging two functions that look alike but change for different reasons (tax calculation for India and the US) couples them; later changes to one break the other.
???
??? Constructor injection vs a DI container?
Constructor injection is just passing dependencies in; a container (like FastAPI's `Depends` or Spring) wires them automatically. In interviews, plain constructor injection is enough.
???
??? What is the Law of Demeter?
A method should only call methods on itself, its fields, its parameters and objects it creates, not reach through chains of other objects.
???

### Traps

- Interfaces for everything "just in case" (violates YAGNI).
- Hidden `new`/constructor calls deep inside classes, which make testing impossible.
"""),

("s3", "How to approach an LLD interview", ["cL1-2"], r"""
Every machine-coding or LLD round rewards the same process. Practise it until it is automatic, then apply it to every L3 problem.

[[svg:method]]

### The checklist

1. **Clarify**: who uses it, the top 3–5 use cases, what's out of scope, single machine or concurrent, in-memory or persisted.
2. **Entities**: underline nouns (classes) and verbs (methods). Keep enums for fixed states (`SpotType`, `OrderStatus`).
3. **Relationships + where state lives**: which class owns which list; which class enforces which rule.
4. **Find what varies** → interface + pattern (Strategy for pricing, Observer for notifications, State for lifecycle, Factory for creation).
5. **Code the core flow first**, end to end, runnable with a small `main()`. Type hints, small methods, clear names.
6. **Extend**: the interviewer adds a requirement; show that it is a new class, not edits everywhere. Then discuss thread safety and tests.

```text
Time budget for 60 minutes
05  clarify requirements, write them down
10  entities + class diagram
30  code the main flow and run it
10  extension + concurrency + edge cases
05  walk through and summarise trade-offs
```

### What interviewers score

| Signal | Shows as |
| --- | --- |
| Modelling | Right classes, sensible responsibilities, enums for states |
| Extensibility | New requirement = new class; interfaces where behaviour varies |
| Code quality | Runs, readable names, no God class, errors handled |
| Concurrency awareness | Knows what shared state needs locking |
| Communication | Thinks aloud, states trade-offs, asks before assuming |

### Interview Q&A

??? The interviewer says "design a parking lot". What is your first question?
What are the use cases and scale: vehicle and spot types, entry/exit gates, payment, multiple floors, single machine or concurrent gates?
???
??? You're running out of time mid-code. What do you do?
Finish one end-to-end flow that runs, stub the rest with clear method names, and explain how you'd complete them.
???

### Traps

- Starting to code before the interviewer agrees with the entities.
- Over-engineering with patterns the problem doesn't need.
"""),
]

SHORT = {
"s1": ["Dependency ⇢ (temporary use) < association — (field) < aggregation ◇ < composition ◆.", "Composition: parts die with the whole. Aggregation: parts live on.", "Inheritance →▷ is-a. Realization ⇢▷ implements interface.", "Draw key classes, fields, methods, multiplicities. Not getters."],
"s2": ["DRY = one source of truth for knowledge, not 'no similar lines'.", "KISS + YAGNI: simplest design; add an interface only where variation already exists.", "Constructor injection: pass collaborators in.", "Law of Demeter: no a.b.c.d chains. Tell, don't ask."],
"s3": ["Clarify → entities → relationships → what varies → code core flow → extend.", "Enums for fixed states.", "Get a runnable main() early.", "Extension = new class, not edits everywhere."],
}

QUIZ = [
("A House and its Rooms (rooms don't exist without the house) is…", ["Aggregation", "Composition", "Dependency"], 1, "Parts live and die with the whole."),
("A Team and its Players (players can change teams) is…", ["Aggregation", "Composition", "Inheritance"], 0, "Parts have their own lifecycle."),
("A method takes a `Printer` parameter and uses it once. Relationship?", ["Association", "Dependency", "Composition"], 1, "Temporary use = dependency."),
("UML arrow for 'class implements interface'?", ["Solid line, hollow triangle", "Dashed line, hollow triangle", "Filled diamond"], 1, "Realization is dashed."),
("Adding a new discount type means editing an if/elif in OrderService. Which principle is violated?", ["Liskov", "Open/closed", "Interface segregation"], 1, "New behaviour should be a new class."),
("`order.customer.address.city.upper()` mostly violates…", ["DRY", "Law of Demeter", "KISS"], 1, "Reaching through a chain of objects."),
("Building a plugin system for one known payment provider violates…", ["YAGNI", "DRY", "SRP"], 0, "Don't build for imagined requirements."),
("Best first step in an LLD interview?", ["Write the main class", "Clarify use cases and scope", "Pick design patterns"], 1, "Requirements first."),
("Where should a fixed set of states like AVAILABLE / OCCUPIED live?", ["Strings everywhere", "An Enum", "A database only"], 1, "Enums prevent typos and document states."),
("Why inject a Notifier through the constructor?", ["It's faster", "To swap implementations and test with fakes", "Python requires it"], 1, "Dependency inversion."),
]

HANDS = [
("Draw three class diagrams", "Library, ATM, and online food ordering: classes, key fields/methods, relationships with multiplicities (draw.io or paper).", "60 min"),
("Code the library", "Complete the Library code in section 1: checkout, return, fines for overdue loans via a FineStrategy, and a ConsoleNotifier.", "45 min"),
("Refactor for OCP", "Take the pricing 'before' code and refactor it; add a new Festive rule without touching OrderService. Write 3 pytest tests with a fake.", "30 min"),
]

READ = [
("Refactoring Guru: Design principles and patterns", "https://refactoring.guru/design-patterns", "1–2", "Intro pages"),
("UML class diagrams (Visual Paradigm guide)", "https://www.visual-paradigm.com/guide/uml-unified-modeling-language/uml-class-diagram-tutorial/", "1", "Relationship section"),
("Awesome low-level design (GitHub)", "https://github.com/ashishps1/awesome-low-level-design", "3", "Problem list + approach"),
]

TOPIC = {"id": "L1", "title": "LLD foundations", "sec": "L1", "map": "map", "quizItem": None,
         "intro": "About 5 h. LLD = turning a fuzzy problem into clean classes and runnable code. Learn to draw relationships correctly and to follow a fixed interview process; L2 gives you the patterns, L3 the practice. Pass mark: 8/10.",
         "handsIntro": "Start an <code>lld</code> repo now; L2 and L3 will add to it. One folder per problem, with a diagram image and runnable code.",
         "extra": "<i>Head First Design Patterns</i> (2nd ed.) is the friendliest book if you want one."}
