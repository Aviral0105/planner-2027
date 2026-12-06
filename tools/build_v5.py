"""Plan v5 data for the Level Up 2027 planner (30 Nov 2026).
Internal sheet keys: "ml" = CS fundamentals + LLD + HLD sheet (Phase 1), "fs" = full-stack sheet (Phase 2).
ML depth, AI engineering, DevOps and the flagship project are not sorted yet (placeholders only)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import re
from a2z import A2Z

START = "2027-01-04"  # fresh start: nothing before this counts
PLAN_END = "2027-07-09"
INTERN_START = "2027-01-11"
EXAM = ["2026-12-05", "2026-12-15"]
GYM_END = "2027-04-04"  # 13 weeks from START

# daily capacity. dsa = A2Z weight units (Medium = 1), ml/fs = hours
CAP = {
 "dsa": {"prep": 2, "full": 5, "intern": 3.5, "sat": 0, "satExtra": 3},
 "ml":  {"prep": 1.5, "full": 3.5, "intern": 3, "sat": 4},
 "fs":  {"prep": 0, "full": 3.5, "intern": 2.5, "sat": 3},
 "dc":  {"prep": 0, "full": 3.5, "intern": 2.5, "sat": 3},
 "ai":  {"prep": 0, "full": 1, "intern": 1, "sat": 1, "boost": 3},
 "cml": {"prep": 0, "full": 1, "intern": 1, "sat": 1, "boost": 3},
}
W = {"P": 0.25, "B": 0.4, "E": 0.75, "M": 1.0, "H": 1.5}

def clean(t):
    t = re.sub(r"\(DP-\d+\)", "", t); t = re.sub(r"\[.*?\]", "", t); t = re.sub(r"\(.*?\)", "", t)
    return re.sub(r"\s+", " ", t).strip(" -,/")

# ---------- A2Z with an interview cut (~250 core, the rest optional) ----------
problems = []
for step, sname, lectures in A2Z:
    hards = [(li, pi) for li, (ln, diff, ts) in enumerate(lectures, 1) for pi, _ in enumerate(ts, 1) if diff == "H"]
    keepH = {"3": 0.25, "4": 0.25, "6": 0.25, "7": 0.5, "9": 0.25, "10": 0.5, "11": 0.34, "13": 0.3, "15": 0.2, "16": 0.2, "17": 0.34}
    nkeep = round(len(hards) * keepH.get(str(step), 0))
    hard_core = set(hards[:nkeep])
    for li, (lname, diff, titles) in enumerate(lectures, 1):
        for pi, title in enumerate(titles, 1):
            w = W[diff]
            theory = "Theory" in title or title.startswith("Introduction")
            if theory: w = 0.4
            opt = False
            if step == 1 and not re.search(r"Recursion|Hashing", lname, re.I): opt = True
            if step == 18: opt = True
            if diff == "M" and step in (3, 4, 8) and pi % 2 == 0 and not theory: opt = True  # strong topics / bit tricks
            if diff == "M" and step == 6 and pi % 3 == 0: opt = True
            if diff == "E" and step in (3, 6, 9, 13) and pi % 2 == 0 and not theory: opt = True
            if diff == "H" and (li, pi) not in hard_core: opt = True
            p = {"id": f"s{step}l{li}p{pi}", "step": step, "stepName": sname, "lec": li, "lecName": lname,
                 "title": title, "diff": diff, "w": w, "q": clean(title)}
            if opt: p["opt"] = 1
            problems.append(p)

# ---------- direct LeetCode links (from Striver's A2Z sheet) ----------
_lcm = json.load(open(os.path.join(HERE, "lc_map.json")))
for p in problems:
    if p["id"] in _lcm["lc"]: p["lc"] = _lcm["lc"][p["id"]]
_names = {p["step"]: p["stepName"] for p in problems}
for x in _lcm["extra"]:
    st = x["step"]
    li = max(q["lec"] for q in problems if q["step"] == st) + 1 if not any(q["step"] == st and q["lecName"].startswith("More LeetCode") for q in problems) \
        else next(q["lec"] for q in problems if q["step"] == st and q["lecName"].startswith("More LeetCode"))
    n = sum(1 for q in problems if q["step"] == st and q["lec"] == li) + 1
    problems.append({"id": f"s{st}l{li}p{n}", "step": st, "stepName": _names[st], "lec": li, "lecName": "More LeetCode problems from Striver's sheet",
                     "title": x["title"], "diff": "M", "w": W["M"], "q": x["title"], "lc": x["slug"], "opt": 1})

# ---------- resources ----------
def R(n, u): return {"name": n, "url": u}
OSTEP = "https://pages.cs.wisc.edu/~remzi/OSTEP/"
RS = {
 "pydocs": R("Python docs: Classes", "https://docs.python.org/3/tutorial/classes.html"),
 "pydm": R("Python docs: Data model", "https://docs.python.org/3/reference/datamodel.html"),
 "guru": R("Refactoring.Guru", "https://refactoring.guru/design-patterns"),
 "ostep": R("OSTEP (free book)", OSTEP),
 "mode": R("Mode SQL Tutorial", "https://mode.com/sql-tutorial/"),
 "sql50": R("LeetCode SQL 50", "https://leetcode.com/studyplan/top-sql-50/"),
 "luke": R("Use The Index, Luke", "https://use-the-index-luke.com/"),
 "pg": R("PostgreSQL tutorial", "https://www.postgresql.org/docs/current/tutorial.html"),
 "cmu": R("CMU 15-445 (lectures)", "https://15445.courses.cs.cmu.edu/"),
 "hpbn": R("High Performance Browser Networking", "https://hpbn.co/"),
 "kurose": R("Kurose & Ross resources", "https://gaia.cs.umass.edu/kurose_ross/index.php"),
 "lldrepo": R("awesome-low-level-design", "https://gh.hhj520.top/ashishps1/awesome-low-level-design"),
 "sdp": R("System Design Primer", "https://gh.hhj520.top/donnemartin/system-design-primer"),
 "rmap": R("roadmap.sh System Design", "https://roadmap.sh/system-design"),
 "bbg": R("ByteByteGo (YouTube)", "https://www.youtube.com/@ByteByteGo"),
 "hk": R("100xDevs (Harkirat)", "https://100xdevs.com/"),
 "mdn": R("MDN Learn", "https://developer.mozilla.org/en-US/docs/Learn"),
 "jsinfo": R("javascript.info", "https://javascript.info/"),
 "ts": R("TypeScript Handbook", "https://www.typescriptlang.org/docs/handbook/intro.html"),
 "react": R("react.dev", "https://react.dev/learn"),
 "next": R("Next.js Learn", "https://nextjs.org/learn"),
 "tsq": R("TanStack Query docs", "https://tanstack.com/query/latest/docs/framework/react/overview"),
 "zustand": R("Zustand docs", "https://zustand.docs.pmnd.rs/"),
 "rhf": R("React Hook Form", "https://react-hook-form.com/get-started"),
 "zod": R("Zod", "https://zod.dev/"),
 "owasp": R("OWASP Top 10", "https://owasp.org/www-project-top-ten/"),
 "owaspcs": R("OWASP Cheat Sheets", "https://cheatsheetseries.owasp.org/"),
 "psa": R("PortSwigger Web Security Academy", "https://portswigger.net/web-security"),
 "stripe": R("Stripe API reference (design model)", "https://docs.stripe.com/api"),
 "redis": R("Redis docs", "https://redis.io/docs/latest/"),
 "prisma": R("Prisma docs", "https://www.prisma.io/docs"),
 "fso": R("Full Stack Open", "https://fullstackopen.com/en/"),
 "pw": R("Playwright docs", "https://playwright.dev/"),
 "webdev": R("web.dev Learn", "https://web.dev/learn"),
 "progit": R("Pro Git", "https://git-scm.com/book/en/v2"),
 "lgb": R("Learn Git Branching", "https://learngitbranching.js.org/"),
 "s3": R("AWS S3 presigned URLs", "https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html"),
 "rzp": R("Razorpay docs", "https://razorpay.com/docs/"),
 "pgfts": R("Postgres full-text search", "https://www.postgresql.org/docs/current/textsearch.html"),
}
def res(*k): return [RS[x] for x in k]

def sheet(prefix, sections):
    out = []
    for sec, sname, items in sections:
        for i, it in enumerate(items, 1):
            title, w = it[0], it[1]
            detail = it[2] if len(it) > 2 else ""
            rk = it[3] if len(it) > 3 else ()
            out.append({"id": f"{prefix}{sec}-{i}", "sec": sec, "secName": sname, "title": title, "w": w,
                        "kind": it[4] if len(it) > 4 else "learn", "detail": detail, "res": res(*rk)})
    return out

# ---------- Phase 1 sheet: CS fundamentals + LLD + HLD (Claude writes the notes) ----------
CS = [
 ("C1", "OOP + Python internals", [
  ("Classes, objects and the 4 pillars", 1.5, "Encapsulation, abstraction, inheritance, polymorphism with real examples.", ("pydocs",)),
  ("MRO, super(), abstract classes, dataclasses", 1, "Multiple inheritance, abc.ABC, @dataclass.", ("pydocs",)),
  ("Dunder methods (__init__, __eq__, __hash__, __repr__)", 1, "Python data model basics.", ("pydm",)),
  ("SOLID + composition vs inheritance", 1, "Leads straight into LLD.", ("guru",)),
  ("Python gotchas: mutable defaults, copy vs deepcopy, is vs ==", 0.5, "", ()),
  ("Generators, iterators, decorators, context managers", 1, "", ("pydocs",)),
  ("GIL, threading vs multiprocessing vs asyncio", 1, "", ()),
  ("OOP quiz + revision", 0.5, "Claude quiz, 15 questions.", (), "quiz")]),
 ("C2", "Operating systems", [
  ("Processes, states, fork/exec/wait", 1.5, "OSTEP ch. 4–5.", ("ostep",)),
  ("Context switch, user vs kernel mode, system calls", 1, "OSTEP ch. 6.", ("ostep",)),
  ("CPU scheduling: FCFS, SJF, RR, MLFQ", 1.5, "OSTEP ch. 7–8.", ("ostep",)),
  ("Address spaces + virtual memory", 1.5, "OSTEP ch. 13, 15. Hard topic: read the original chapter too.", ("ostep",)),
  ("Paging, TLB, multi-level page tables", 2, "OSTEP ch. 18–20.", ("ostep",)),
  ("Page faults, swapping, page replacement (LRU, FIFO)", 1.5, "OSTEP ch. 21–22.", ("ostep",)),
  ("Threads vs processes", 1, "OSTEP ch. 26–27.", ("ostep",)),
  ("Locks, mutexes, spinlocks", 1, "OSTEP ch. 28.", ("ostep",)),
  ("Condition variables, semaphores, producer–consumer", 1.5, "OSTEP ch. 30–31.", ("ostep",)),
  ("Deadlock: 4 conditions, prevention, avoidance", 1, "OSTEP ch. 32.", ("ostep",)),
  ("Event-based concurrency (how async I/O works)", 0.5, "OSTEP ch. 33.", ("ostep",)),
  ("OS quiz + revision", 1, "Claude quiz.", (), "quiz")]),
 ("C3", "SQL", [
  ("SELECT, WHERE, ORDER BY, LIMIT, DISTINCT, NULLs", 1.5, "Mode: Basic.", ("mode",)),
  ("Aggregates, GROUP BY, HAVING, CASE", 1.5, "Mode: Intermediate.", ("mode",)),
  ("Joins: inner, left, self, cross", 1.5, "Mode: Intermediate.", ("mode",)),
  ("Subqueries + CTEs", 1.5, "Mode: Advanced.", ("mode",)),
  ("Window functions: ROW_NUMBER, RANK, DENSE_RANK, LAG/LEAD", 2, "Mode: Advanced.", ("mode",)),
  ("Indexes + reading EXPLAIN", 1, "Use The Index, Luke ch. 1–2.", ("luke",)),
  ("LeetCode SQL 50: problems 1–25", 3, "", ("sql50",), "practice"),
  ("LeetCode SQL 50: problems 26–50", 3, "", ("sql50",), "practice")]),
 ("C4", "DBMS", [
  ("Keys + relational model", 1, "Database System Concepts ch. 2.", ()),
  ("ER modeling → tables", 1, "Ch. 6.", ()),
  ("Normalization: 1NF → BCNF, functional dependencies", 2, "Ch. 7.", ()),
  ("Storage + indexing: B+ trees, hash, clustered vs non-clustered", 2, "Ch. 13–14.", ("cmu",)),
  ("How queries and joins run", 1, "Ch. 15–16, skim.", ("cmu",)),
  ("Transactions + ACID", 1, "Ch. 17.", ()),
  ("Isolation levels, locking, MVCC", 1.5, "Ch. 18. Hard topic: read the original chapter too.", ("cmu",)),
  ("Recovery: write-ahead log", 0.5, "Ch. 19, skim.", ()),
  ("DBMS quiz + revision", 1, "Claude quiz.", (), "quiz")]),
 ("C5", "Computer networks", [
  ("OSI vs TCP/IP layers", 1, "Kurose ch. 1.", ("kurose",)),
  ("HTTP: methods, status codes, headers, cookies", 1.5, "Kurose ch. 2 + HPBN ch. 9, 11.", ("hpbn",)),
  ("HTTP/1.1 vs HTTP/2 vs HTTP/3", 1, "HPBN ch. 12.", ("hpbn",)),
  ("DNS resolution + caching", 1, "Kurose ch. 2.", ("kurose",)),
  ("TCP vs UDP, handshake, flow + congestion control", 2, "Kurose ch. 3 + HPBN ch. 2–3. Hard topic.", ("hpbn",)),
  ("TLS / HTTPS handshake", 1, "HPBN ch. 4.", ("hpbn",)),
  ("IP addressing, subnetting, NAT, DHCP", 1, "Kurose ch. 4.", ("kurose",)),
  ("WebSockets, polling, server-sent events", 0.5, "HPBN ch. 16–17.", ("hpbn",)),
  ("What happens when you type google.com", 0.5, "Ties everything together.", ()),
  ("Networks quiz + revision", 0.5, "Claude quiz.", (), "quiz")]),
 ("L1", "LLD: foundations", [
  ("Class relationships + UML class diagrams", 2, "Association, aggregation, composition.", ()),
  ("SOLID, DRY/KISS/YAGNI, dependency injection", 3, "", ("guru",))]),
 ("L2", "LLD: design patterns", [
  ("Creational: Singleton (thread-safe), Factory, Builder, Abstract Factory", 4, "", ("guru",)),
  ("Structural: Adapter, Decorator, Facade, Proxy", 4, "", ("guru",)),
  ("Behavioral: Strategy, Observer, State", 3.5, "", ("guru",)),
  ("Behavioral: Command, Chain of Responsibility, Template Method", 2.5, "", ("guru",)),
  ("Concurrency in LLD: thread safety, producer–consumer", 3, "", ()),
  ("How to run a machine-coding round", 2, "Requirements → entities → classes → code → extend.", ())]),
 ("L3", "LLD: machine-coding problems (you code, Claude reviews)", [
  ("Parking lot", 2, "", ("lldrepo",), "practice"), ("LRU cache", 2, "", ("lldrepo",), "practice"),
  ("Logger", 2, "", ("lldrepo",), "practice"), ("Rate limiter (LLD)", 2, "", ("lldrepo",), "practice"),
  ("Snake & ladder / Tic-tac-toe", 2, "", ("lldrepo",), "practice"), ("Splitwise", 2, "", ("lldrepo",), "practice"),
  ("Elevator system", 2, "", ("lldrepo",), "practice"), ("BookMyShow", 2, "", ("lldrepo",), "practice")]),
 ("H1", "HLD: framework + scale", [
  ("Interview framework + back-of-envelope estimation", 4, "Requirements → estimates → API → data model → diagram → deep dives.", ("sdp",)),
  ("Scalability basics: vertical vs horizontal, stateless", 2, "", ("rmap",)),
  ("DNS, CDN, load balancers (L4/L7), proxy vs gateway", 3, "", ("sdp", "bbg")),
  ("Design: URL shortener", 1.5, "Mock round with Claude.", (), "design")]),
 ("H2", "HLD: caching + data", [
  ("Caching strategies, eviction, invalidation, stampede", 4, "", ("sdp",)),
  ("Design: rate limiter + unique ID generator", 2, "Mock round.", (), "design"),
  ("Databases at scale: SQL vs NoSQL, replication, sharding", 5, "", ("sdp", "rmap")),
  ("Design: key-value store", 1.5, "Mock round.", (), "design"),
  ("CAP, PACELC, consistency, quorums, 2PC / saga", 4, "", ("sdp",))]),
 ("H3", "HLD: async + building blocks", [
  ("Queues vs pub/sub, Kafka basics, delivery guarantees", 4, "", ("bbg",)),
  ("Design: notification system", 1.5, "Mock round.", (), "design"),
  ("Consistent hashing, rate-limit algorithms, Bloom filters, distributed locks", 5, "", ("sdp",)),
  ("Design: news feed + chat (WhatsApp)", 3, "Mock rounds.", (), "design"),
  ("APIs + services: REST/gRPC/GraphQL, microservices, auth", 3, "", ("sdp",)),
  ("Reliability: retries, circuit breakers, monitoring", 2, "", ("rmap",)),
  ("Storage + media + search (S3, video pipelines, inverted index)", 2, "", ("bbg",))]),
 ("H4", "HLD: advanced designs (mock rounds)", [
  ("Design: autocomplete", 1.5, "", (), "design"), ("Design: YouTube", 1.5, "", (), "design"),
  ("Design: Google Drive", 1.5, "", (), "design"), ("Design: Uber", 1.5, "", (), "design"),
  ("Design: web crawler", 1.5, "", (), "design"), ("Design: ticket booking (BookMyShow)", 1.5, "", (), "design"),
  ("Design: payment system", 1.5, "", (), "design"), ("Design: leaderboard + distributed cache", 1.5, "", (), "design")]),
]

# ---------- Phase 2 sheet: full-stack = Harkirat (spine) + gap items ----------
FS = [
 ("F1", "Foundations (100xDevs)", [
  ("HTML/CSS", 6, "Semantic HTML, box model, flexbox, grid, responsive.", ("hk", "mdn"), "course"),
  ("JS basics", 6, "Types, scope, closures, this, arrays/objects.", ("hk", "jsinfo"), "course"),
  ("JS architecture", 4, "", ("hk",), "course"),
  ("Async JS", 4, "Event loop, promises, async/await.", ("hk", "jsinfo"), "course"),
  ("Node vs browser JS", 2, "", ("hk",), "course"),
  ("GAP · Git workflow: branches, rebase, PRs", 3, "Pro Git ch. 1–3 + Learn Git Branching.", ("progit", "lgb"), "gap")]),
 ("F2", "Backend (100xDevs + gaps)", [
  ("HTTP + Express", 8, "", ("hk",), "course"),
  ("GAP · API design: pagination, idempotency, versioning, errors", 4, "Claude notes; Stripe API as the model.", ("stripe",), "gap"),
  ("GAP · Auth in depth: hashing, JWT + refresh, OAuth, RBAC", 6, "Claude notes + OWASP cheat sheets.", ("owaspcs",), "gap"),
  ("GAP · Security: OWASP Top 10 + 5 PortSwigger labs", 4, "", ("owasp", "psa"), "gap"),
  ("Databases + Mongo", 5, "", ("hk",), "course"),
  ("Postgres + Prisma/Drizzle", 8, "", ("hk", "prisma"), "course"),
  ("GAP · Database depth: indexes, transactions, N+1", 4, "Builds on your DBMS/SQL notes.", ("prisma", "luke"), "gap"),
  ("GAP · Redis: caching + rate limiting", 5, "Claude notes + Redis docs.", ("redis",), "gap"),
  ("GAP · Search: Postgres full-text → Elasticsearch idea", 2, "", ("pgfts",), "gap")]),
 ("F3", "TypeScript + tooling (100xDevs)", [
  ("TypeScript", 6, "", ("hk", "ts"), "course"),
  ("Turborepo + monorepos", 3, "", ("hk",), "course"),
  ("BunJS", 1.5, "", ("hk",), "course")]),
 ("F4", "Frontend (100xDevs + gaps)", [
  ("React", 12, "", ("hk", "react"), "course"),
  ("GAP · Data fetching + state: TanStack Query, Zustand", 4, "", ("tsq", "zustand"), "gap"),
  ("GAP · Forms + validation: React Hook Form + Zod", 2, "", ("rhf", "zod"), "gap"),
  ("GAP · Testing: Vitest/RTL + Playwright", 6, "Full Stack Open parts 4–5.", ("fso", "pw"), "gap"),
  ("Tailwind", 3, "", ("hk",), "course"),
  ("Next.js", 10, "", ("hk", "next"), "course"),
  ("GAP · Frontend quality: performance + accessibility", 3, "", ("webdev",), "gap"),
  ("GAP · Files, payments, email: S3 presigned URLs, Razorpay webhooks", 5, "", ("s3", "rzp"), "gap")]),
 ("F5", "Real-time + async (100xDevs)", [
  ("WebSockets + WebRTC", 6, "", ("hk",), "course"),
  ("Queues / pub-sub", 5, "", ("hk",), "course")]),
]

RS.update({
 "d2l": R("Dive into Deep Learning", "https://d2l.ai/"),
 "pyt": R("PyTorch: Learn the Basics", "https://docs.pytorch.org/tutorials/beginner/basics/intro.html"),
 "3b1b": R("3Blue1Brown: Neural networks", "https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi"),
 "karp": R("Karpathy: Zero to Hero", "https://karpathy.ai/zero-to-hero.html"),
 "illtr": R("The Illustrated Transformer", "https://jalammar.github.io/illustrated-transformer/"),
 "hfllm": R("Hugging Face LLM Course", "https://huggingface.co/learn/llm-course"),
 "dlai": R("DeepLearning.AI short courses", "https://www.deeplearning.ai/courses/"),
 "anth": R("Anthropic docs", "https://docs.claude.com/"),
 "oai": R("OpenAI docs", "https://platform.openai.com/docs"),
 "pine": R("Pinecone Learning Center", "https://www.pinecone.io/learn/"),
 "pgv": R("pgvector", "https://gh.hhj520.top/pgvector/pgvector"),
 "llidx": R("LlamaIndex docs", "https://docs.llamaindex.ai/"),
 "lgraph": R("LangGraph docs", "https://langchain-ai.github.io/langgraph/"),
 "lacad": R("LangChain Academy", "https://academy.langchain.com/"),
 "mcp": R("Model Context Protocol", "https://modelcontextprotocol.io/"),
 "agents": R("Anthropic: Building effective agents", "https://www.anthropic.com/engineering/building-effective-agents"),
 "hamel": R("Hamel Husain: evals", "https://hamel.dev/"),
 "ragas": R("Ragas docs", "https://docs.ragas.io/"),
 "lfuse": R("Langfuse docs", "https://langfuse.com/docs"),
 "owllm": R("OWASP Top 10 for LLMs", "https://genai.owasp.org/"),
 "peft": R("Hugging Face PEFT", "https://huggingface.co/docs/peft"),
 "trl": R("Hugging Face TRL", "https://huggingface.co/docs/trl"),
 "vllm": R("vLLM docs", "https://docs.vllm.ai/"),
 "tlcl": R("The Linux Command Line (free)", "https://linuxcommand.org/tlcl.php"),
 "nginx": R("Nginx Beginner's Guide", "https://nginx.org/en/docs/beginners_guide.html"),
 "certbot": R("Certbot", "https://certbot.eff.org/"),
 "docker": R("Docker docs", "https://docs.docker.com/get-started/"),
 "gha": R("GitHub Actions docs", "https://docs.github.com/en/actions"),
 "k8s": R("Kubernetes docs", "https://kubernetes.io/docs/concepts/"),
 "helm": R("Helm docs", "https://helm.sh/docs/"),
 "tf": R("Terraform tutorials", "https://developer.hashicorp.com/terraform/tutorials"),
 "prom": R("Prometheus docs", "https://prometheus.io/docs/introduction/overview/"),
 "otel": R("OpenTelemetry docs", "https://opentelemetry.io/docs/"),
 "sre": R("Google SRE Book (free)", "https://sre.google/sre-book/table-of-contents/"),
 "argo": R("Argo CD docs", "https://argo-cd.readthedocs.io/"),
 "nana": R("TechWorld with Nana", "https://www.youtube.com/@TechWorldwithNana"),
 "abhi": R("Abhishek Veeramalla", "https://www.youtube.com/@AbhishekVeeramalla"),
 "awsdocs": R("AWS docs", "https://docs.aws.amazon.com/"),
 "tdojo": R("Tutorials Dojo cheat sheets", "https://tutorialsdojo.com/aws-cheat-sheets/"),
 "maarek": R("Stephane Maarek SAA (Udemy)", "https://www.udemy.com/course/aws-certified-solutions-architect-associate-saa-c03/"),
 "wa": R("AWS Well-Architected", "https://aws.amazon.com/architecture/well-architected/"),
 "sklearn": R("scikit-learn User Guide", "https://scikit-learn.org/stable/user_guide.html"),
 "islp": R("ISLP (free book)", "https://www.statlearning.com/"),
 "sq": R("StatQuest", "https://www.youtube.com/@statquest"),
 "ngml": R("Andrew Ng ML Specialization", "https://www.coursera.org/specializations/machine-learning-introduction"),
 "kaggle": R("Kaggle Learn", "https://www.kaggle.com/learn"),
 "pandas": R("10 minutes to pandas", "https://pandas.pydata.org/docs/user_guide/10min.html"),
 "thinkstats": R("Think Stats (free)", "https://greenteapress.com/wp/think-stats-3e/"),
 "xgb": R("XGBoost: boosted trees", "https://xgboost.readthedocs.io/en/stable/tutorials/model.html"),
 "mlflow": R("MLflow docs", "https://mlflow.org/docs/latest/"),
 "mwml": R("Made With ML", "https://madewithml.com/"),
 "gml": R("Google ML: Recommendation Systems", "https://developers.google.com/machine-learning/recommendation"),
 "sagemaker": R("Amazon SageMaker docs", "https://docs.aws.amazon.com/sagemaker/"),
 "bedrock": R("Amazon Bedrock docs", "https://docs.aws.amazon.com/bedrock/"),
})
DL = "https://www.deeplearning.ai/"
RS.update({
 "dl_prompt": R("DLAI: AI Prompting for Everyone", DL+"courses/ai-prompting-for-everyone/"),
 "dl_agentic": R("DLAI: Agentic AI (Andrew Ng)", DL+"courses/agentic-ai/"),
 "dl_rag": R("DLAI: Retrieval Augmented Generation", DL+"courses/retrieval-augmented-generation-rag/"),
 "dl_transf": R("DLAI: Transformers in Practice", DL+"courses/transformers-in-practice/"),
 "dl_evalag": R("DLAI: Evaluating & Improving Agentic Apps", DL+"courses/evaluating-and-improving-agentic-applications/"),
 "dl_ctx": R("DLAI: Context Engineering", DL+"courses/context-engineering/"),
 "dl_pyd": R("DLAI: Pydantic for LLM Workflows", DL+"short-courses/pydantic-for-llm-workflows/"),
 "dl_mem": R("DLAI: Agent Memory", DL+"short-courses/agent-memory-building-memory-aware-agents/"),
 "dl_dspy": R("DLAI: DSPy", DL+"short-courses/dspy-build-optimize-agentic-apps/"),
 "dl_post": R("DLAI: Post-training of LLMs", DL+"short-courses/post-training-of-llms/"),
 "dl_grpo": R("DLAI: RFT with GRPO", DL+"short-courses/reinforcement-fine-tuning-llms-grpo/"),
 "dl_vllm": R("DLAI: Fast & Efficient Inference with vLLM", DL+"short-courses/fast-and-efficient-llm-inference-with-vllm/"),
 "dl_quant": R("DLAI: Quantization Fundamentals", DL+"short-courses/quantization-fundamentals-with-hugging-face/"),
 "dl_arag": R("DLAI: Agentic RAG with LlamaIndex", DL+"short-courses/building-agentic-rag-with-llamaindex/"),
 "dl_mmrag": R("DLAI: Multimodal Search and RAG", DL+"short-courses/building-multimodal-search-and-rag/"),
 "dl_unstr": R("DLAI: Preprocessing Unstructured Data", DL+"short-courses/preprocessing-unstructured-data-for-llm-applications/"),
 "dl_red": R("DLAI: Red Teaming LLM Apps", DL+"short-courses/red-teaming-llm-applications/"),
 "dl_voice": R("DLAI: Voice for AI Agents", DL+"short-courses/voice-for-ai-agents-and-applications/"),
 "dl_mcp": R("DLAI: MCP with Anthropic", DL+"short-courses/mcp-build-rich-context-ai-apps-with-anthropic/"),
})

AI = [
 ("A0","Minimum ML/DL foundations",[("How models learn: loss, gradient descent, overfitting, splits",4,"",("d2l","3b1b")),("Neural networks + backprop intuition",4,"Karpathy micrograd.",("3b1b","karp")),("PyTorch basics: tensors + a training loop",5,"",("pyt",)),("Metrics: precision, recall, F1",2,"",("d2l",))]),
 ("A1","How LLMs work",[("Tokenization + embeddings",2,"",("hfllm","dl_transf")),("Attention + the transformer",4,"",("illtr","karp")),("Pre-training vs fine-tuning vs RLHF",2,"",("hfllm",)),("Context window, temperature/top-p, KV cache, hallucination",2,"",("hfllm",)),("Stretch: build a tiny GPT (Karpathy)",2,"",("karp",),"stretch")]),
 ("A2","Prompting, structured output, tool calling",[("Prompt patterns: system, few-shot, chain-of-thought, templates",2,"",("anth","dl_prompt")),("Structured output: JSON schema + Pydantic",2,"",("oai","dl_pyd")),("Function / tool calling",2,"",("anth","oai")),("Streaming, retries, rate limits, cost per token",2,"",("anth",))]),
 ("A3","Embeddings + vector DBs",[("Embeddings + cosine similarity",2,"",("pine",)),("Vector DBs (pgvector, Qdrant/Chroma), HNSW",2,"",("pgv","pine")),("Chunking + metadata filtering",2,"",("pine",))]),
 ("A4","RAG, basic → advanced",[("RAG pipeline: ingest → chunk → embed → retrieve → generate",3,"",("dl_rag","llidx")),("Hybrid search (BM25 + vectors) + rerankers",3,"",("llidx",)),("Query rewriting, multi-query, HyDE",2,"",("llidx",)),("Retrieval metrics (recall@k, MRR) + groundedness",2,"",("ragas",)),("Parsing PDFs/tables, agentic RAG, GraphRAG idea",3,"",("dl_unstr","dl_arag")),("Stretch: multimodal RAG",1,"",("dl_mmrag",),"stretch")]),
 ("A5","Agents",[("Agent loop + ReAct",2,"",("agents","dl_agentic")),("LangGraph: state, nodes, edges, checkpoints, human-in-the-loop",5,"LangChain Academy Intro to LangGraph.",("lgraph","lacad")),("MCP: build a server + client",3,"",("mcp","dl_mcp")),("Memory + context engineering",3,"",("dl_ctx","dl_mem")),("Multi-agent patterns, guardrails, loop + cost limits",2,"",("lgraph",)),("Stretch: DSPy",1,"",("dl_dspy",),"stretch")]),
 ("A6","Evals",[("Golden datasets + test cases",2,"",("hamel",)),("LLM-as-judge + calibration",2,"",("hamel",)),("RAG + agent evals",2,"",("dl_evalag","ragas")),("Evals in CI + error analysis from traces",2,"",("hamel",))]),
 ("A7","LLMOps: observability, cost, safety",[("Tracing with Langfuse/LangSmith",2,"",("lfuse",)),("Cost + latency tracking, caching",2,"",("lfuse",)),("Prompt injection, jailbreaks, data leakage (OWASP LLM Top 10)",2,"",("owllm","dl_red")),("Model routing + fallbacks",2,"",("anth",))]),
 ("A8","Fine-tuning + post-training",[("Fine-tune vs RAG vs prompting",2,"",("hfllm",)),("LoRA/QLoRA + dataset prep",4,"",("peft",)),("SFT → DPO → GRPO (ideas)",2,"",("dl_post","dl_grpo")),("Stretch: fine-tune a small model + eval report",2,"",("peft",),"stretch")]),
 ("A9","Inference + serving",[("vLLM: batching, paged attention",2,"",("dl_vllm","vllm")),("Quantization trade-offs",2,"",("dl_quant",)),("Stretch: benchmark your own deployment",2,"",("vllm",),"stretch")]),
 ("A10","Multimodal + voice (stretch)",[("Vision-language models + document understanding",2,"",("dlai",),"stretch"),("Speech → LLM → speech pipelines",2,"",("dl_voice",),"stretch")]),
 ("A11","AI system design",[("Design end-to-end LLM apps (RAG bot, support agent, AI search)",3,"Mock round with Claude.",(),"design"),("Latency vs cost vs quality, caching, fallbacks, scaling",2,"",()),("ML system design basics (ranking / recommendations)",1,"",())]),
]
DC = [
 ("D1","Linux + Bash",[("Filesystem, permissions, users, sudo",2,"",("tlcl","abhi"),"course"),("Processes, signals, systemd/journalctl",2,"",("tlcl",),"course"),("Bash scripting + cron",2,"",("tlcl","hk"),"course"),("ssh, scp, curl, dig, ss, ufw; grep/awk/sed",2,"",("tlcl",),"course")]),
 ("D2","Servers, reverse proxies, HTTPS",[("VMs + running an app with PM2/systemd",2,"",("hk",),"course"),("Nginx reverse proxy + load balancing",2,"",("nginx","hk"),"course"),("TLS, Let's Encrypt, Certbot",2,"",("certbot",),"course")]),
 ("D3","Containers",[("Containers vs VMs, images, layers, runtimes",2,"",("docker","nana"),"course"),("Dockerfile best practices + multi-stage builds",3,"",("docker",),"course"),("Docker Compose, volumes, networks",3,"",("docker",),"course"),("Registries (ECR) + GAP: image scanning (Trivy)",2,"",("docker",),"gap")]),
 ("D4","CI/CD",[("GitHub Actions: workflows, secrets, caching",3,"",("gha","nana"),"course"),("GAP: rolling / blue-green / canary + rollbacks",2,"",("k8s",),"gap"),("Jenkins awareness",1,"",("abhi",),"stretch")]),
 ("B1","AWS: IAM + compute + networking",[("IAM: users, roles, policies, least privilege, KMS",3,"",("maarek","tdojo")),("EC2, Auto Scaling, ALB/NLB",4,"",("maarek","tdojo")),("VPC: subnets, routing, NAT, SGs vs NACLs, endpoints",4,"",("maarek","tdojo"))]),
 ("B2","AWS: storage + databases + edge",[("S3 (classes, lifecycle, presigned URLs), EBS vs EFS",3,"",("maarek","tdojo")),("RDS/Aurora, DynamoDB, ElastiCache",4,"",("maarek","tdojo")),("Route 53, CloudFront, ACM",2,"",("maarek","tdojo"))]),
 ("B3","AWS: serverless, messaging, ops",[("Lambda, API Gateway, Step Functions idea",3,"",("maarek",)),("SQS, SNS, EventBridge, Kinesis idea",3,"",("maarek",)),("ECR, ECS/Fargate, EKS idea",2,"",("maarek",)),("CloudWatch, X-Ray, CloudTrail",2,"",("maarek",)),("Well-Architected, HA, disaster recovery",3,"",("wa",)),("Pricing, Budgets, Cost Explorer",1,"",("awsdocs",))]),
 ("B4","AWS SAA exam prep",[("Tutorials Dojo practice exams + review weak areas",8,"Book the exam when you score 80%+.",("tdojo",),"practice")]),
 ("D5","Kubernetes",[("Architecture: control plane, nodes, etcd",2,"",("k8s","nana"),"course"),("Pods, Deployments, Services, Ingress",4,"",("k8s",),"course"),("ConfigMaps, Secrets, limits, probes, HPA",4,"",("k8s",),"course"),("Helm + k3s on one VM",3,"",("helm",),"course"),("Volumes + StatefulSets",1,"",("k8s",),"course")]),
 ("D6","Terraform (IaC)",[("Providers, resources, variables, outputs",2,"",("tf","nana"),"course"),("State + remote state (S3 + locking)",2,"",("tf",),"course"),("Modules + environments; plan/apply in CI",3,"",("tf",),"course"),("Terraform Associate practice",1,"",("tf",),"practice")]),
 ("D7","Observability",[("Prometheus, PromQL, Grafana",3,"",("prom","nana"),"course"),("GAP: logs (Loki/ELK) + tracing (OpenTelemetry)",2,"",("otel",),"gap"),("GAP: alerting, SLIs/SLOs, error budgets",1,"SRE Book ch. 4 + 6.",("sre",),"gap")]),
 ("D8","GitOps, security, cost",[("Argo CD (GitOps)",2,"",("argo",),"course"),("GAP: secrets management, least-privilege IAM",2,"",("awsdocs",),"gap"),("GAP: cost awareness + budgets",1,"",("awsdocs",),"gap")]),
]
CML = [
 ("M1","Data handling",[("NumPy: arrays, broadcasting, vectorization",2,"",("kaggle",)),("pandas: groupby, merge, pivot, missing data",4,"",("pandas","kaggle")),("Visualization: matplotlib + seaborn",1,"",("kaggle",)),("EDA on a real dataset (Géron ch. 2)",3,"",("kaggle",),"practice")]),
 ("M2","Statistics + probability",[("Distributions + CLT",3,"",("thinkstats","sq")),("Bayes + conditional probability",2,"",("sq",)),("Hypothesis tests, p-values, confidence intervals",3,"",("thinkstats","sq")),("A/B testing: design + pitfalls",3,"",("sq",)),("Correlation vs causation",1,"",("sq",))]),
 ("M3","Supervised learning",[("Linear regression + Ridge/Lasso",3,"Géron ch. 4 · ISLP ch. 3, 6.",("islp","sq")),("Logistic regression",3,"",("islp","ngml")),("KNN + Naive Bayes",2,"",("sklearn","sq")),("SVMs",3,"",("islp","sq")),("Decision trees",3,"",("islp","sq")),("Random forest + bagging",3,"",("sklearn","sq")),("Gradient boosting: XGBoost / LightGBM",5,"",("xgb","sq"))]),
 ("M4","Unsupervised learning",[("K-means + choosing k",3,"",("sklearn","sq")),("Hierarchical + DBSCAN",2,"",("sklearn",)),("PCA",3,"",("islp","sq")),("Anomaly detection",2,"",("sklearn",))]),
 ("M5","Evaluation + tuning",[("Cross-validation + data leakage",2,"",("islp",)),("ROC-AUC, PR curves, thresholds",2,"",("sq",)),("Class imbalance: weights, resampling, SMOTE",2,"",("sklearn",)),("Bias–variance + learning curves",1,"",("islp",)),("Feature engineering + sklearn Pipelines; Optuna",3,"",("kaggle","sklearn"))]),
 ("M6","Specialized topics",[("Recommender systems",4,"",("gml","ngml")),("Time series basics (stretch)",2,"",(),"stretch"),("CNNs for vision",4,"",("d2l",))]),
 ("M7","MLOps + AI on AWS",[("MLflow tracking + registry",3,"",("mlflow",)),("Serve a model: FastAPI + Docker",3,"",("mwml",)),("Drift monitoring",1,"",("mwml",)),("ML system design (ranking, fraud, recs)",3,"Chip Huyen, Designing ML Systems.",(),"design"),("SageMaker + Bedrock (MLA cert)",4,"",("sagemaker","bedrock"))]),
 ("M8","Interview prep",[("ML theory question bank (Claude)",3,"",(),"quiz"),("Kaggle competition submission end to end",3,"",("kaggle",),"practice")]),
]

ml = sheet("c", CS)
fs = sheet("f", FS)
ai = sheet("a", AI)
dc = sheet("d", DC)
cml = sheet("m", CML)

# ---------- gym (from aviral0105.github.io/gym-planner, workout only) ----------
GYM = {
 "link": "https://aviral0105.github.io/gym-planner/",
 "end": GYM_END,
 "how": ["Morning: 5 min bike or cross trainer, then 1–2 light sets of the first exercise. Main lifts first, then forearms, then abs.",
         "Rest: 90 s when the rep range tops out at 10 or less, 60 s for higher reps, 45 s for abs.",
         "Progression: when every set hits the top of the rep range, add the weight step next session.",
         "Evening: the run session below. Warm up and cool down with 5 min of walking. Easy pace (you can talk)."],
 "days": {
  "1": ["Push A", "Chest, shoulders, triceps", [["Barbell Bench Press","3 × 8–10"],["Incline Dumbbell Press","3 × 10–12"],["Machine Shoulder Press","3 × 10–12"],["Dumbbell Lateral Raise","3 × 12–15"],["Cable Triceps Pushdown","3 × 12–15"]], [["Cable Crunch","3 × 12–15"],["Plank","3 × 30–60 s"]]],
  "2": ["Pull A", "Back, rear delts, biceps", [["Lat Pulldown","3 × 8–12"],["Seated Cable Row","3 × 10–12"],["One-Arm Dumbbell Row","3 × 10–12"],["Face Pull","3 × 12–15"],["Dumbbell Biceps Curl","3 × 10–12"]], [["Hanging Knee Raise","3 × 8–15"],["Russian Twist","3 × 20–30"]]],
  "3": ["Legs A", "Quads, hamstrings, calves", [["Leg Press","3 × 10–12"],["Goblet Squat","3 × 10–12"],["Lying Leg Curl","3 × 10–12"],["Leg Extension","3 × 12–15"],["Standing Calf Raise","3 × 12–15"]], [["Lying Leg Raise","3 × 10–15"],["Bicycle Crunch","3 × 20–30"]]],
  "4": ["Push B", "Chest, shoulders, triceps", [["Machine Chest Press","3 × 10–12"],["Pec Deck Fly","3 × 12–15"],["Seated Dumbbell Shoulder Press","3 × 8–10"],["Cable Lateral Raise","3 × 12–15"],["Overhead Cable Triceps Extension","3 × 12–15"]], [["Ab Wheel Rollout (knees)","3 × 6–12"],["Plank","3 × 30–60 s"]]],
  "5": ["Pull B", "Back, rear delts, biceps", [["Barbell Row","3 × 8–10"],["Chest-Supported Machine Row","3 × 10–12"],["Reverse Pec Deck","3 × 12–15"],["Hammer Curl","3 × 10–12"],["Back Extension","3 × 10–15"]], [["Cable Crunch","3 × 12–15"],["Side Plank","3 × 20–40 s"]]],
  "6": ["Legs B", "Glutes, hamstrings, calves", [["Romanian Deadlift","3 × 8–10"],["Walking Lunge (per leg)","3 × 10–12"],["Seated Leg Curl","3 × 10–12"],["Barbell Hip Thrust","3 × 10–12"],["Seated Calf Raise","3 × 12–15"]], [["Hanging Knee Raise","3 × 8–15"],["Bicycle Crunch","3 × 20–30"]]],
  "0": ["Rest day", "No lifting. Easy walk, stretching, sleep.", [], []]},
 "forearms": [["Dumbbell Wrist Curl","3 × 15–20"],["Reverse Wrist Curl","3 × 15–20"]],
 "run": [None, [1,2,7],[2,2,6],[3,2,5],[5,2,4],[8,2,3],[12,2,2]],
}

CAREER = [
 {"id": "v5c1", "track": "career", "title": "Build the job-alert system (new chat in this project)", "start": "2027-01-04", "end": "2027-01-04", "detail": "Ask Claude in a new chat in project L. Alerts for new openings above your pay grade.", "res": [], "deliver": "Daily job alerts working"},
 {"id": "v5c2", "track": "career", "title": "LinkedIn + GitHub cleanup", "start": "2027-01-09", "end": "2027-01-09", "detail": "Headline, About, pinned repos, profile README.", "res": [], "deliver": "Profiles updated"},
 {"id": "v5c3", "track": "career", "title": "SEW week 1: learn the team, ship visibly", "start": "INTERN", "end": "INTERN+4", "detail": "Keep office work strong. Never paste company code into AI tools (NDA).", "res": [], "deliver": "Good first-week impression"},
 {"id": "v5c4", "track": "career", "title": "Target company list + referral contacts", "start": "2027-01-30", "end": "2027-02-13", "detail": "Big tech / Salesforce tier + every company paying ≥ ₹1L/month take-home.", "res": [], "deliver": "Target list in the Applications tracker"},
 {"id": "v5c5", "track": "career", "title": "Saturday applications + referral messages", "start": "2027-02-13", "end": "2027-06-26", "detail": "Every Saturday: tailored applications + referral messages. Log each one.", "res": [], "deliver": "Steady pipeline"},
 {"id": "v5c6", "track": "career", "title": "Weekly mock interview with Claude (DSA / LLD / HLD)", "start": "2027-02-06", "end": "2027-07-03", "detail": "Solve out loud. Fix one habit per week.", "res": [], "deliver": "20+ mocks"},
 {"id": "v5c7", "track": "career", "title": "Offer + resign during the trainee period", "start": "2027-06-01", "end": "2027-06-25", "detail": "Notice is 2 weeks during the internship; the bond is ₹1.5L in the trainee period vs ₹4.25L after 12 July. Have the bond agreement checked; not legal advice.", "res": [], "deliver": "Signed offer, resignation by ~25 June"},
 {"id": "cert1", "track": "cert", "title": "AWS Solutions Architect – Associate (SAA-C03)", "start": "2027-05-01", "end": "2027-05-29", "detail": "$150. AWS blocks B1–B4 of the DevOps & Cloud sheet are the prep; sit the exam end of May. Stephane Maarek course + Tutorials Dojo practice tests.", "res": [R("AWS SAA page", "https://aws.amazon.com/certification/certified-solutions-architect-associate/")], "deliver": "SAA badge"},
 {"id": "cert2", "track": "cert", "title": "HashiCorp Terraform Associate (004)", "start": "2027-05-31", "end": "2027-06-07", "detail": "$70.50. Right after the Terraform block (D6). Free HashiCorp tutorials + one practice set.", "res": [R("Terraform tutorials", "https://developer.hashicorp.com/terraform/tutorials")], "deliver": "Terraform badge"},
 {"id": "cert3", "track": "cert", "title": "AWS Machine Learning Engineer – Associate (MLA-C02)", "start": "2027-05-17", "end": "2027-06-12", "detail": "Associate tier ($150). Right after the ML sheet (ends with SageMaker/Bedrock).", "res": [R("AWS MLA page", "https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/")], "deliver": "MLA badge"},
]

BUY = [
 {"id":"b_xu","name":"System Design Interview Vol. 1 (Alex Xu), book","url":"https://www.amazon.in/s?k=System+Design+Interview+Alex+Xu+Volume+1","price":"Check price","by":"2027-01-15","type":"once","why":"HLD starts late January"},
 {"id":"b_100x","name":"100xDevs bundle (Web Dev + DevOps + DSA + Blockchain)","url":"https://100xdevs.com/","price":"₹5,499 (as of 30 Nov)","by":"2027-02-01","type":"once","why":"Full-stack starts ~9 Feb. Watch the preview first. 3-year validity"},
 {"id":"b_lc","name":"LeetCode Premium (1 month)","url":"https://leetcode.com/subscribe/","price":"Check (monthly)","by":"2027-03-01","type":"monthly","why":"Company-tagged questions once interviews start. Renew only for months with interviews"},
 {"id":"b_aws","name":"AWS account usage (set a ₹1,000 budget alert)","url":"https://aws.amazon.com/free/","price":"Pay as you go (monthly)","by":"2027-04-15","type":"monthly","why":"DevOps + deploying the flagship. Turn things off when idle"},
 {"id":"b_maarek","name":"Stephane Maarek: AWS SAA-C03 course (Udemy)","url":"https://www.udemy.com/course/aws-certified-solutions-architect-associate-saa-c03/","price":"Udemy sale price","by":"2027-04-25","type":"once","why":"AWS blocks start ~1 May. Buy during a sale"},
 {"id":"b_chip","name":"AI Engineering (Chip Huyen), book","url":"https://www.amazon.in/s?k=AI+Engineering+Chip+Huyen","price":"Check price","by":"2027-02-05","type":"once","why":"AI sheet starts ~10 Feb"},
 {"id":"b_td","name":"Tutorials Dojo SAA-C03 practice exams","url":"https://portal.tutorialsdojo.com/","price":"Check price","by":"2027-05-10","type":"once","why":"Practice tests ~3 weeks before the exam"},
 {"id":"b_saa","name":"AWS SAA-C03 exam booking","url":"https://aws.amazon.com/certification/certified-solutions-architect-associate/","price":"$150","by":"2027-05-15","type":"once","why":"Exam ~29 May"},
 {"id":"b_geron","name":"Hands-On Machine Learning (Géron), book","url":"https://www.amazon.in/s?k=Hands-On+Machine+Learning+Geron","price":"Check price","by":"2027-04-15","type":"once","why":"ML sheet starts ~20 Apr"},
 {"id":"b_tf","name":"HashiCorp Terraform Associate (004) exam","url":"https://developer.hashicorp.com/certifications/infrastructure-automation","price":"$70.50","by":"2027-05-25","type":"once","why":"Exam ~7 Jun"},
 {"id":"b_mla","name":"AWS ML Engineer Associate (MLA-C02) exam booking","url":"https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/","price":"$150 (associate tier)","by":"2027-05-28","type":"once","why":"Exam ~12 Jun"},
 {"id":"b_dmls","name":"Optional: Designing Machine Learning Systems (Chip Huyen)","url":"https://www.amazon.in/s?k=Designing+Machine+Learning+Systems+Chip+Huyen","price":"Check price","by":"2027-05-01","type":"optional","why":"ML system design depth"},
]

PROJECTS = [
 {"id":"p1","n":1,"icon":"🏗️","title":"Project 1 · Scalable full-stack product (+ DevOps)","lane":"Evening lane, built alongside the Full-stack and DevOps & Cloud tabs",
  "why":"Shows full-stack, backend depth, system design and DevOps in one real product people use. Topic to be decided together.",
  "start":["fs","F2","start"],"end":["dc","","end"],
  "ms":[["MVP: data model, REST API, Next.js UI","fs","F2","start"],["Auth + roles + payments (webhooks)","fs","F2","mid"],["Postgres depth, Redis cache, rate limiting, search","fs","F2","end"],["Typed frontend: TanStack Query, forms, tests","fs","F4","start"],["Real-time + background queues","fs","F5","start"],["Docker + CI/CD pipeline","dc","D3","start"],["Deploy on AWS (VPC, RDS, S3, CloudFront)","dc","B1","start"],["Kubernetes + Terraform","dc","D5","start"],["Observability + k6 load test + design doc","dc","D7","start"],["Launch to real users","dc","","end"]]},
 {"id":"p2","n":2,"icon":"🤖","title":"Project 2 · AI + ML product","lane":"Office-reading lane, built alongside the AI and ML tabs",
  "why":"Shows AI engineering (RAG, agents, evals) plus a model you trained yourself. Topic to be decided together.",
  "start":["ai","A4","start"],"end":["cml","","end"],
  "ms":[["RAG core: ingest, hybrid search, reranking","ai","A4","start"],["Agent + MCP tools + memory","ai","A5","start"],["Evals suite + tracing + cost tracking","ai","A6","start"],["Safety, routing, fallbacks","ai","A7","start"],["Train your own model (classical ML / DL)","cml","M3","start"],["MLflow + serve the model with FastAPI + Docker","cml","M7","start"],["Demo video + write-up + launch","cml","","end"]]},
]

ROUTINES = {
 "prep": {"name": "Exam-prep day (light plan)", "blocks": [
   ["07:30–08:30", "Gym (today's workout)"], ["Morning", "Exam prep"], ["14:00–16:00", "DSA: today's A2Z problems"],
   ["16:00–17:30", "CS & design: today's item"], ["17:30–18:00", "Daily question · push · log"], ["Evening", "Run / walk (gym plan)"]]},
 "exam": {"name": "End-sem exams: plan paused", "blocks": [
   ["Morning", "Gym (today's workout)"], ["All day", "Exams 7–12 Dec. No planner items; nothing piles up."], ["Evening", "Run / walk if you have energy"]]},
 "full": {"name": "Full study day (9 to 6)", "blocks": [
   ["07:30–08:30", "Gym (today's workout)"], ["09:00–12:30", "DSA: today's A2Z problems"], ["12:30–13:30", "Lunch"],
   ["13:30–17:00", "Sheet: today's items (Claude notes + practice)"], ["17:00–17:30", "Revision queue"],
   ["17:30–18:00", "Daily question · push · log"], ["Evening", "Run (gym plan) · rest of the evening is yours"]]},
 "intern": {"name": "Internship day", "blocks": [
   ["06:45–08:00", "Gym (today's workout)"], ["09:30–18:30", "SEW office · DSA problems in quiet slots (2.5–3 h) · 1 h reading (Claude notes)"],
   ["19:00–19:40", "Evening run / walk"], ["20:15–22:45", "Sheet: today's items (videos + hands-on)"], ["22:45–23:00", "Daily question · push · log"]]},
 "sat": {"name": "Saturday (revision + deep work)", "blocks": [
   ["07:30–08:30", "Gym: Legs B"], ["10:00–13:00", "Revision: due queue + starred + timed set / mock"], ["13:00–14:00", "Lunch"],
   ["14:00–18:00", "Sheet: today's items (deep work)"], ["Evening", "Run (shorter on leg day)"]]},
 "satExtra": {"name": "Saturday + extra A2Z", "blocks": [
   ["07:30–08:30", "Gym: Legs B"], ["10:00–13:00", "Revision + extra A2Z"], ["13:00–14:00", "Lunch"],
   ["14:00–18:00", "Sheet: today's items"], ["18:15–20:15", "A2Z: extra problems"]]},
 "sun": {"name": "Sunday: rest", "blocks": [["All day", "Rest day. Easy 30 min walk. Time for the people you love."]]},
 "off": {"name": "Day off", "blocks": [["All day", "You took this day off. Everything planned for it moved forward."]]},
}

LATER = [
 {"k": "ai", "title": "AI engineering", "when": "Phase 2 (sorted next)", "note": "Sorted on 1 Dec: 12 sections, ~115 h (see the Learning Resources Map doc). Not scheduled on this website yet."},
 {"k": "devops", "title": "DevOps + cloud", "when": "Phase 2", "note": "Sorted on 1 Dec: DevOps (~70 h, 100xDevs DevOps + gaps) and AWS (~45 h). In the doc; not scheduled here yet."},
 {"k": "ml", "title": "ML depth", "when": "Phase 3", "note": "Classical ML sorted on 1 Dec (~90 h, Géron + ISLP + StatQuest). In the doc; not scheduled here yet."},
 {"k": "proj", "title": "Projects 1 + 2", "when": "See the Projects tab", "note": "Dates are set; topics get decided together on each project's discussion day."},
]

MONTH_GATES_OLD = {
 "2026-12": "Recursion + arrays strong · OOP, OS, SQL done · exams handled",
 "2027-01": "DBMS + Networks + LLD done · DSA every office day",
 "2027-02": "HLD done → Phase 1 complete · applications start",
 "2027-03": "Full-stack backend half done · SAA study under way",
 "2027-04": "Full-stack done · SAA exam",
 "2027-05": "Interviews in progress · Terraform done",
 "2027-06": "Offer in hand · resign by ~25 June · MLA exam",
 "2027-07": "Internship ends 9 July",
}

MONTH_GATES = {
 "2027-01": "Fresh start 4 Jan · arrays + recursion · OOP, OS, SQL under way · DSA every office day",
 "2027-02": "DBMS + Networks + LLD · HLD starts · applications start",
 "2027-03": "Backend half of full-stack · AI: RAG + agents · A2Z core done",
 "2027-04": "Full-stack + AI done · DevOps starts · ML starts",
 "2027-05": "AWS blocks + SAA exam · ML done · interviews",
 "2027-06": "DevOps done · Terraform + MLA exams · offer in hand, resign by ~25 June",
 "2027-07": "Internship ends 9 July",
}
if __name__ == "__main__":
    data = {"start": START, "planEnd": PLAN_END, "internStart": INTERN_START, "exam": EXAM, "cap": CAP,
            "problems": problems, "ml": ml, "fs": fs, "ai": ai, "dc": dc, "cml": cml,
            "sheets": [
              {"k": "ml", "doc": "progress/v5cs", "tab": "CS & design", "icon": "🧠", "title": "CS fundamentals + system design", "after": None, "lead": "Phase 1. OOP → OS → SQL → DBMS → Networks → LLD → HLD. Claude writes the notes for every item; the links are go-deeper sources. Each topic ends with a quiz."},
              {"k": "fs", "doc": "progress/v5fs", "tab": "Full-stack", "icon": "🧱", "title": "Full-stack", "after": "ml", "lead": "Phase 2 evening lane. Harkirat's 100xDevs course is the spine (Course items); GAP items cover what it doesn't. Loop: learn → rebuild without help → add to the flagship → Claude review."},
              {"k": "ai", "doc": "progress/v5ai", "tab": "AI", "icon": "🤖", "title": "AI engineering", "after": "ml", "lead": "Phase 2 office-reading lane: 1 h a day, then +3 h a day once A2Z core is finished. Docs + DeepLearning.AI videos. Stretch items are optional: Skip them if short on time."},
              {"k": "dc", "doc": "progress/v5dc", "tab": "DevOps & Cloud", "icon": "☁️", "title": "DevOps + Cloud (AWS)", "after": "fs", "lead": "Evening lane after full-stack. 100xDevs DevOps cohort is the spine; AWS blocks (B1–B4) double as SAA exam prep. Deploy the flagship with everything you learn."},
              {"k": "cml", "doc": "progress/v5cml", "tab": "ML", "icon": "📈", "title": "Classical ML", "after": "ai", "lead": "Office-reading lane after AI. Géron + ISLP + scikit-learn docs, StatQuest + Andrew Ng videos. Ends with SageMaker/Bedrock for the MLA cert."}], "chains": [], "career": CAREER, "routines": ROUTINES,
            "gym": dict(GYM, **json.load(open(os.path.join(HERE, "gymlib.json")))), "later": LATER, "buy": BUY, "projects": PROJECTS, "monthGates": MONTH_GATES,
            "resources": {"leethub": R("LeetHub v2", "https://gh.hhj520.top/arunbhardwaj/LeetHub-2.0")}}
    json.dump(data, open(os.path.join(ROOT, "data.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    core = [p for p in problems if not p.get("opt")]
    print("A2Z core", len(core), "units", round(sum(p["w"] for p in core)), "| optional", len(problems) - len(core))
    print("CS sheet", len(ml), "items", round(sum(x["w"] for x in ml)), "h | FS sheet", len(fs), "items", round(sum(x["w"] for x in fs)), "h")
