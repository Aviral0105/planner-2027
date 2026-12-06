"""C3 · SQL."""
import notes_svg as d

A, P = "acc", "plain"

SCHEMA = r"""
```sql
-- Sample schema used in every example and practice problem
CREATE TABLE departments (id INT PRIMARY KEY, name TEXT);
CREATE TABLE employees (
  id INT PRIMARY KEY, name TEXT, dept_id INT REFERENCES departments(id),
  manager_id INT REFERENCES employees(id), salary INT, hired DATE);
CREATE TABLE orders (id INT PRIMARY KEY, emp_id INT REFERENCES employees(id),
  amount INT, created DATE);
```

| employees.id | name | dept_id | manager_id | salary | hired |
| --- | --- | --- | --- | --- | --- |
| 1 | Asha | 10 | NULL | 200 | 2021-01-04 |
| 2 | Ravi | 10 | 1 | 120 | 2022-03-11 |
| 3 | Meera | 20 | 1 | 150 | 2022-07-19 |
| 4 | Kabir | 20 | 3 | 150 | 2023-02-01 |
| 5 | Zoya | NULL | 1 | 90 | 2024-05-20 |

departments: (10, Engineering), (20, Sales), (30, Legal). orders: (1, 2, 500, 2024-01-03), (2, 2, 300, 2024-02-10), (3, 3, 700, 2024-02-11), (4, 4, 200, 2024-03-01).
"""

SVG = {
"map": lambda: d.cards("c3map", "C3 in one picture: read rows, shape them, then rank and tune", [
    ("Read", ["1 SELECT, WHERE, NULLs", "3 Joins"], A), ("Shape", ["2 GROUP BY, HAVING, CASE", "4 Subqueries + CTEs"], A),
    ("Rank", ["5 Window functions"], A), ("Tune + drill", ["6 Indexes + EXPLAIN", "7 SQL 50 + practice"], A)]),
"order": lambda: d.flow("qo", "SQL runs in this order, not the order you write it", [
    ("1 FROM / JOIN", "build the row set", A), ("2 WHERE", "filter rows", P), ("3 GROUP BY", "make groups", P), ("4 HAVING", "filter groups", P),
    ("5 SELECT", "compute columns,\nwindow functions", A), ("6 DISTINCT", "drop duplicates", P), ("7 ORDER BY", "sort (aliases OK here)", P), ("8 LIMIT / OFFSET", "keep the first n", P)], cols=4,
    notes=["That is why WHERE can't use a SELECT alias or an aggregate (it runs before them), but ORDER BY can."]),
"schema": lambda: d.arch("er", "The sample schema: employees belong to departments, report to managers, place orders", {
    "dep": (110, 110, 150, 56, "departments", "id, name", P), "emp": (400, 110, 230, 72, "employees", "id, name, dept_id,\nmanager_id, salary, hired", A),
    "ord": (655, 110, 150, 56, "orders", "id, emp_id, amount,\ncreated", P)},
    [("emp", "dep", "dept_id"), ("ord", "emp", "emp_id"), ("path", "M470 148V176H330V148", "manager_id → id (self)", 400, 190)], 210),
"joins": lambda: d.cards("joins", "Join types on employees ⟶ departments (5 employees, 3 departments)", [
    ("INNER JOIN", ["Only matching pairs", "Asha, Ravi → Eng", "Meera, Kabir → Sales", "Zoya dropped (NULL dept)", "Legal dropped", "= 4 rows"], A),
    ("LEFT JOIN", ["All employees", "+ dept or NULL", "Zoya → NULL", "Legal dropped", "", "= 5 rows"], A),
    ("RIGHT / FULL", ["RIGHT: all departments", "Legal → NULL employee", "FULL: both sides", "Zoya and Legal kept", "", "FULL = 6 rows"], P),
    ("SELF / CROSS", ["SELF: employees e JOIN", "employees m ON", "e.manager_id = m.id", "CROSS: every pair", "5 × 3 = 15 rows", ""], P)]),
"group": lambda: d.arch("grp", "GROUP BY collapses rows into one per group; window functions keep every row", {
    "rows": (120, 140, 180, 120, "5 employee rows", "Eng 200, Eng 120\nSales 150, Sales 150\nNULL 90", P),
    "g": (420, 90, 220, 72, "GROUP BY dept_id", "Eng 320 · Sales 300\nNULL 90  (3 rows)", A),
    "w": (420, 210, 220, 72, "SUM() OVER (PARTITION BY dept)", "every row + its\ndept total  (5 rows)", "good")},
    [("rows", "g", ""), ("rows", "w", "")], 270),
"window": lambda: d.cards("win", "RANK vs DENSE_RANK vs ROW_NUMBER on salaries 200, 150, 150, 120", [
    ("ROW_NUMBER", ["200 → 1", "150 → 2", "150 → 3", "120 → 4", "always unique"], A),
    ("RANK", ["200 → 1", "150 → 2", "150 → 2", "120 → 4", "gaps after ties"], A),
    ("DENSE_RANK", ["200 → 1", "150 → 2", "150 → 2", "120 → 3", "no gaps (Nth highest)"], "good")]),
"index": lambda: d.arch("idx", "An index is a sorted B+ tree: find a key in ~3–4 page reads instead of scanning", {
    "root": (380, 80, 200, 44, "root: [ 100 | 200 ]", None, A),
    "l1": (150, 180, 170, 44, "[ 40 | 70 ]", None, P), "l2": (380, 180, 170, 44, "[ 120 | 150 ]", None, P), "l3": (610, 180, 170, 44, "[ 230 | 260 ]", None, P),
    "leaf": (380, 280, 300, 44, "leaf: 150 → row pointers", None, "good")},
    [("root", "l1", "< 100"), ("root", "l2", "100–199"), ("root", "l3", "≥ 200"), ("l2", "leaf", "salary = 150")], 320,
    ["Leaves are linked left to right, so range queries (BETWEEN, ORDER BY) walk them in order."]),
}

SECTIONS = [
("s1", "SELECT, WHERE, ORDER BY, LIMIT, DISTINCT, NULLs", ["cC3-1"], r"""
SQL describes **what** rows you want; the database decides **how** to get them. The first thing to learn is the order a query actually runs in.

[[svg:order]]

[[svg:schema]]
""" + SCHEMA + r"""
### Concepts

- `SELECT cols FROM t WHERE cond ORDER BY col DESC LIMIT n OFFSET k`.
- `DISTINCT` removes duplicate result rows (all selected columns together).
- Operators: `=, <>, <, BETWEEN a AND b` (inclusive), `IN (...)`, `LIKE 'A%'` (`%` any run, `_` one char), `IS NULL`.
- **NULL means unknown.** Any comparison with NULL gives UNKNOWN, which WHERE treats as false. So `salary = NULL` matches nothing; use `IS NULL`.
- `COALESCE(x, 0)` returns the first non-NULL value. `NULLIF(a, b)` returns NULL when a = b (handy to avoid divide by zero).

```sql
-- Top 2 earners hired after 2021, highest first
SELECT name, salary
FROM employees
WHERE hired > '2021-12-31'
ORDER BY salary DESC, name
LIMIT 2;                      -- Meera 150, Kabir 150

-- Employees with no department
SELECT name FROM employees WHERE dept_id IS NULL;   -- Zoya

-- NOT IN trap: if the subquery returns a NULL, this returns no rows at all
SELECT name FROM employees WHERE id NOT IN (SELECT manager_id FROM employees);
```

### Why / trade-offs

- Three-valued logic (true / false / unknown) is why `NOT IN` with a NULL in the list returns nothing: `x <> NULL` is unknown for every row. Use `NOT EXISTS` instead.
- `LIMIT/OFFSET` pagination gets slow for deep pages (the database still reads the skipped rows); keyset pagination (`WHERE id > last_seen ORDER BY id LIMIT 20`) stays fast.

### Interview Q&A

??? Why does `WHERE salary = NULL` return nothing?
Comparisons with NULL are UNKNOWN, and WHERE keeps only TRUE rows. Use `IS NULL`.
???
??? Can you use a SELECT alias in WHERE?
No: WHERE runs before SELECT. You can use it in ORDER BY (and in most databases GROUP BY).
???
??? What does `COUNT(*)` vs `COUNT(col)` return?
`COUNT(*)` counts rows; `COUNT(col)` counts non-NULL values of col.
???

### Traps

- `NOT IN (subquery)` when the subquery can return NULL.
- `BETWEEN` on timestamps: `'2024-01-31'` means midnight, so most of that day is excluded. Use `< '2024-02-01'`.
- Forgetting a tie-breaker in `ORDER BY` before `LIMIT`, so results change between runs.
"""),

("s2", "Aggregates, GROUP BY, HAVING, CASE", ["cC3-2"], r"""
Aggregates (`COUNT, SUM, AVG, MIN, MAX`) collapse many rows into one value. `GROUP BY` makes one output row per group; `HAVING` filters those groups.

[[svg:group]]

### Concepts

- Every selected column must be either in `GROUP BY` or inside an aggregate.
- `WHERE` filters rows **before** grouping; `HAVING` filters groups **after**.
- Aggregates ignore NULLs (except `COUNT(*)`). `AVG` of (100, NULL) is 100, not 50.
- `CASE WHEN cond THEN x ELSE y END` is SQL's if/else. Inside an aggregate it builds **conditional counts** (pivoting).
- `COUNT(DISTINCT col)` counts unique values.

```sql
-- Departments with more than one employee, and their average salary
SELECT dept_id, COUNT(*) AS n, AVG(salary) AS avg_sal
FROM employees
WHERE dept_id IS NOT NULL
GROUP BY dept_id
HAVING COUNT(*) > 1;               -- 10: 2, 160 · 20: 2, 150

-- Pivot: how many people earn above / below 130 in each department
SELECT dept_id,
       SUM(CASE WHEN salary >= 130 THEN 1 ELSE 0 END) AS high,
       SUM(CASE WHEN salary <  130 THEN 1 ELSE 0 END) AS low
FROM employees
GROUP BY dept_id;
```

### Why / trade-offs

- Filter in `WHERE` whenever you can: fewer rows reach the (expensive) grouping step.
- Conditional aggregation answers "count X and Y per group" in one pass instead of two queries.

### Interview Q&A

??? WHERE vs HAVING?
WHERE filters individual rows before grouping and can't use aggregates; HAVING filters groups after aggregation.
???
??? Why is `SELECT dept_id, name, COUNT(*) FROM employees GROUP BY dept_id` an error?
`name` is neither grouped nor aggregated, so there is no single value per group (MySQL's loose mode picks an arbitrary one, which is a bug).
???
??? Average salary treating missing salaries as 0?
`AVG(COALESCE(salary, 0))`, because plain AVG skips NULLs.
???

### Traps

- Putting an aggregate condition in WHERE (`WHERE COUNT(*) > 1`).
- `COUNT(col)` silently skipping NULLs when you meant to count rows.
"""),

("s3", "Joins: inner, left, self, cross", ["cC3-3"], r"""
A join combines rows from two tables on a condition. The type decides what happens to rows **without a match**.

[[svg:joins]]

### Concepts

- **INNER**: only pairs that match.
- **LEFT (OUTER)**: every row of the left table; right columns are NULL when there's no match.
- **RIGHT**: mirror of LEFT (rarely used; swap the tables instead). **FULL OUTER**: unmatched rows from both sides.
- **SELF JOIN**: a table joined to itself with aliases (employee ↔ manager).
- **CROSS JOIN**: every combination (m × n rows).
- **Anti-join** ("rows in A with no match in B"): `LEFT JOIN ... WHERE b.id IS NULL` or `NOT EXISTS`.
- **Semi-join** ("rows in A that have a match"): `EXISTS` / `IN`, which never duplicates A's rows.

```sql
-- Each employee with their manager's name (self join; Asha has no manager)
SELECT e.name, m.name AS manager
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.id;

-- Departments with no employees (anti-join)  → Legal
SELECT d.name
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
WHERE e.id IS NULL;

-- Employees who placed at least one order (semi-join, no duplicates)
SELECT name FROM employees e
WHERE EXISTS (SELECT 1 FROM orders o WHERE o.emp_id = e.id);
```

### Why / trade-offs

- A condition on the right table in `WHERE` turns a LEFT JOIN back into an INNER JOIN (NULLs fail the test). Put it in the `ON` clause instead.
- Joining one-to-many multiplies rows: summing amounts after joining employees → orders → another one-to-many table double counts. Aggregate first, then join.

### Interview Q&A

??? LEFT JOIN with `WHERE o.amount > 100` drops employees with no orders. Why, and how to fix?
For those employees `o.amount` is NULL, so WHERE removes them. Move the condition into `ON e.id = o.emp_id AND o.amount > 100`.
???
??? How do you find rows in A with no match in B?
`LEFT JOIN B ... WHERE B.key IS NULL`, or `WHERE NOT EXISTS (SELECT 1 FROM B WHERE ...)`.
???
??? JOIN vs EXISTS for "has at least one order"?
JOIN returns one row per matching order (duplicates); EXISTS returns each employee once and can stop at the first match.
???

### Traps

- Filtering the right table in WHERE after a LEFT JOIN.
- Forgetting the join condition: an accidental cross join.
- Counting with `COUNT(*)` after a LEFT JOIN: unmatched rows count as 1. Use `COUNT(o.id)`.
"""),

("s4", "Subqueries + CTEs", ["cC3-4"], r"""
A **subquery** is a query inside another. A **CTE** (`WITH name AS (...)`) names a subquery so you can read the query top to bottom. Recursive CTEs walk hierarchies.

### Concepts

- **Scalar subquery**: returns one value (`WHERE salary > (SELECT AVG(salary) FROM employees)`).
- **Table subquery** in FROM (a derived table).
- **Correlated subquery**: refers to the outer row, so it logically runs once per row (`WHERE salary > (SELECT AVG(salary) FROM employees x WHERE x.dept_id = e.dept_id)`).
- **CTE**: `WITH a AS (...), b AS (... FROM a ...) SELECT ... FROM b`.
- **Recursive CTE**: an anchor query `UNION ALL` a step that joins back to the CTE.

```sql
-- Employees earning above their department's average (correlated)
SELECT name, salary FROM employees e
WHERE salary > (SELECT AVG(salary) FROM employees x WHERE x.dept_id = e.dept_id);
-- Asha (200 > 160)

-- Same with a CTE + join: usually clearer and often faster
WITH dept_avg AS (
  SELECT dept_id, AVG(salary) AS avg_sal FROM employees GROUP BY dept_id)
SELECT e.name, e.salary
FROM employees e JOIN dept_avg a ON a.dept_id = e.dept_id
WHERE e.salary > a.avg_sal;

-- Whole reporting chain under Asha (recursive CTE)
WITH RECURSIVE chain AS (
  SELECT id, name, 0 AS depth FROM employees WHERE id = 1
  UNION ALL
  SELECT e.id, e.name, c.depth + 1
  FROM employees e JOIN chain c ON e.manager_id = c.id)
SELECT * FROM chain ORDER BY depth;
```

### Why / trade-offs

- CTEs make multi-step logic readable (one step per CTE). Modern Postgres inlines them, so they are not slower by default.
- Correlated subqueries are easy to write but can be slow on big tables; rewriting as a join or window function is a common interview follow-up.

### Interview Q&A

??? Subquery vs CTE?
Same power for non-recursive cases; a CTE is named, reusable within the query and easier to read. Only CTEs can be recursive.
???
??? What is a correlated subquery?
A subquery that references columns of the outer query, so its result depends on the current outer row.
???
??? How would you get an org chart from a manager_id column?
A recursive CTE: start from the root, then repeatedly join employees whose manager_id is in the previous level.
???

### Traps

- A scalar subquery that returns more than one row → runtime error.
- Recursive CTE without a stopping condition on cyclic data → infinite loop (add a depth limit).
"""),

("s5", "Window functions: ROW_NUMBER, RANK, DENSE_RANK, LAG/LEAD", ["cC3-5"], r"""
A **window function** computes over a set of related rows **without collapsing them**. It is the single most tested advanced SQL topic.

[[svg:window]]

### Concepts

- Syntax: `func() OVER (PARTITION BY a ORDER BY b ROWS BETWEEN ... )`.
- **PARTITION BY** = groups (like GROUP BY but rows stay). **ORDER BY** = order inside each partition.
- Ranking: `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `NTILE(n)`.
- Offsets: `LAG(col, 1)` previous row, `LEAD(col, 1)` next row.
- Aggregates as windows: `SUM(x) OVER (ORDER BY day)` = running total; `AVG(x) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` = 7-day moving average.
- Window functions run in the SELECT step, so to filter on them, wrap in a CTE/subquery.

```sql
-- Highest-paid person per department (ties included)
WITH r AS (
  SELECT name, dept_id, salary,
         DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rk
  FROM employees)
SELECT * FROM r WHERE rk = 1;      -- Asha (10), Meera + Kabir (20), Zoya (NULL)

-- Second-highest distinct salary overall (LeetCode 176 style)
SELECT MAX(salary) FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);        -- 150

-- Running total and change from previous order
SELECT id, created, amount,
       SUM(amount) OVER (ORDER BY created) AS running,
       amount - LAG(amount) OVER (ORDER BY created) AS change
FROM orders;
```

### Why / trade-offs

- Windows replace self-joins and correlated subqueries for "top N per group", "previous row" and running totals: shorter and usually faster.
- `DENSE_RANK` is the right choice for "Nth highest salary" (no gaps); `ROW_NUMBER` when you need exactly one row per group.

### Interview Q&A

??? RANK vs DENSE_RANK vs ROW_NUMBER for 200, 150, 150, 120?
ROW_NUMBER 1 2 3 4; RANK 1 2 2 4; DENSE_RANK 1 2 2 3.
???
??? Why can't you write `WHERE ROW_NUMBER() OVER (...) = 1`?
Window functions run after WHERE. Compute them in a CTE, then filter outside.
???
??? Find users who logged in on 3 consecutive days.
`day - ROW_NUMBER() OVER (PARTITION BY user ORDER BY day)` is constant across a consecutive run; group by user and that value, keep groups with COUNT ≥ 3 (the gaps-and-islands trick).
???

### Traps

- Forgetting PARTITION BY and ranking the whole table.
- Default frame with ORDER BY is RANGE ... CURRENT ROW, so ties get the same running total. Use `ROWS` if you need row-by-row.
"""),

("s6", "Indexes + reading EXPLAIN", ["cC3-6"], r"""
An **index** is a separate sorted structure (usually a B+ tree) that maps column values to rows, so the database can jump to matches instead of reading the whole table.

[[svg:index]]

### Concepts

- **Seq scan**: read every row. Fine for small tables or when most rows match.
- **Index scan**: walk the B+ tree, then fetch rows. **Index-only scan**: the index has every needed column (a **covering index**).
- **Composite index** `(a, b)`: sorted by a, then b. Helps `WHERE a = ?` and `WHERE a = ? AND b > ?`, not `WHERE b = ?` alone (**leftmost-prefix rule**).
- **Selectivity**: an index helps when the filter keeps a small fraction of rows.
- Index killers: wrapping the column in a function (`WHERE LOWER(email) = ...`), leading wildcard (`LIKE '%gmail'`), type mismatch. Fix with an expression index or a different design.
- **Cost of indexes**: every INSERT/UPDATE/DELETE must update them, and they use disk.
- `EXPLAIN` shows the plan; `EXPLAIN ANALYZE` runs it and shows real times and row counts.

```sql
CREATE INDEX idx_orders_emp_created ON orders (emp_id, created);

EXPLAIN ANALYZE
SELECT * FROM orders WHERE emp_id = 2 AND created >= '2024-02-01';
-- Index Scan using idx_orders_emp_created on orders
--   Index Cond: ((emp_id = 2) AND (created >= '2024-02-01'))
--   actual time=0.02..0.03 rows=1 loops=1
```

How to read a plan: start at the most-indented line (it runs first); compare **estimated rows** with **actual rows** (a big gap means stale statistics → `ANALYZE`); look for Seq Scans on big tables and Nested Loops over many rows.

### Why / trade-offs

- Index the columns you filter, join and sort on most; don't index everything (write cost).
- Order composite-index columns by equality filters first, then the range column.

### Interview Q&A

??? Why might a query not use an index that exists?
Low selectivity (most rows match), a function on the column, a leading-wildcard LIKE, a type mismatch, or stale statistics.
???
??? Index on (a, b): which of `WHERE a=1`, `WHERE b=2`, `WHERE a=1 AND b=2` can use it?
The first and third. `WHERE b=2` alone can't use the sorted order (leftmost prefix).
???
??? Clustered vs non-clustered index?
Clustered: the table rows themselves are stored in index order (one per table, e.g. InnoDB primary key). Non-clustered: a separate structure pointing to rows. See C4 section 4.
???

### Traps

- Adding an index for every slow query: writes get slower and the planner may still ignore them.
- Trusting `EXPLAIN` estimates without `ANALYZE` on real data.
"""),

("s7", "LeetCode SQL 50 + practice set", ["cC3-7", "cC3-8"], r"""
Do the LeetCode **SQL 50** study plan in order: about 25 problems per sitting. Most map to one pattern below. Before each, name the pattern; after, compare with the fastest accepted solution.

| Pattern | Tool | Typical problems |
| --- | --- | --- |
| Rows with no match | LEFT JOIN + IS NULL / NOT EXISTS | Customers who never order |
| Per-group stats | GROUP BY + HAVING | Classes with ≥ 5 students |
| Top N per group | DENSE_RANK in a CTE | Department top 3 salaries |
| Nth highest | DENSE_RANK or MAX with subquery | Second highest salary |
| Compare with previous row | LAG / self join on date | Rising temperature |
| Conditional counts / ratios | SUM(CASE ...) / AVG(condition) | Confirmation rate |
| Consecutive runs | ROW_NUMBER gaps-and-islands | Consecutive numbers |
| Dedup / latest row | ROW_NUMBER = 1 | Delete duplicate emails |

### Practice on the sample schema (answer first, then reveal)

??? P1. Names of employees who earn more than their manager.
```sql
SELECT e.name FROM employees e JOIN employees m ON e.manager_id = m.id
WHERE e.salary > m.salary;        -- empty here: Kabir 150 is not > Meera 150
```
???
??? P2. Each department's name and headcount, including departments with 0 people.
```sql
SELECT d.name, COUNT(e.id) AS headcount
FROM departments d LEFT JOIN employees e ON e.dept_id = d.id
GROUP BY d.name;                  -- Engineering 2, Sales 2, Legal 0
```
???
??? P3. Total order amount per employee, highest first, including employees with no orders (show 0).
```sql
SELECT e.name, COALESCE(SUM(o.amount), 0) AS total
FROM employees e LEFT JOIN orders o ON o.emp_id = e.id
GROUP BY e.id, e.name
ORDER BY total DESC;
```
???
??? P4. Second-highest distinct salary, or NULL if none.
```sql
SELECT (SELECT DISTINCT salary FROM employees
        ORDER BY salary DESC LIMIT 1 OFFSET 1) AS second;   -- 150
```
???
??? P5. For each order, the days since the same employee's previous order.
```sql
SELECT id, emp_id, created,
       created - LAG(created) OVER (PARTITION BY emp_id ORDER BY created) AS gap_days
FROM orders;
```
???
??? P6. Percentage of employees who have placed at least one order, rounded to 2 decimals.
```sql
SELECT ROUND(100.0 * COUNT(DISTINCT o.emp_id) / (SELECT COUNT(*) FROM employees), 2)
FROM orders o;                    -- 60.00
```
???
??? P7. Monthly order totals with a running total.
```sql
WITH m AS (
  SELECT DATE_TRUNC('month', created) AS month, SUM(amount) AS total
  FROM orders GROUP BY 1)
SELECT month, total, SUM(total) OVER (ORDER BY month) AS running FROM m;
```
???
??? P8. Delete duplicate rows in a table `emails(id, email)`, keeping the smallest id.
```sql
DELETE FROM emails
WHERE id NOT IN (SELECT MIN(id) FROM emails GROUP BY email);
-- (MySQL needs the subquery wrapped once more in a derived table)
```
???

### Traps

- Reading the expected output carelessly: "report NULL if there is none" usually means wrapping in a scalar subquery.
- Integer division: `COUNT(a) / COUNT(b)` is 0 in Postgres; multiply by `100.0` or cast first.
"""),
]

SHORT = {
"s1": ["Run order: FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT.",
       "NULL = unknown. = NULL never matches. Use IS NULL / COALESCE.",
       "NOT IN with a NULL in the list returns nothing → use NOT EXISTS.",
       "Keyset pagination beats deep OFFSET."],
"s2": ["Selected columns must be grouped or aggregated.",
       "WHERE filters rows before grouping; HAVING filters groups after.",
       "Aggregates skip NULLs (except COUNT(*)).",
       "Pivot = SUM(CASE WHEN ... THEN 1 ELSE 0 END)."],
"s3": ["INNER = matches. LEFT = all left + NULLs. FULL = both. CROSS = m × n.",
       "Anti-join: LEFT JOIN ... WHERE b.id IS NULL (or NOT EXISTS).",
       "Right-table condition in WHERE kills a LEFT JOIN → move it into ON.",
       "One-to-many joins multiply rows: aggregate first."],
"s4": ["Correlated subquery = runs per outer row. Rewrite as join/window if slow.",
       "CTE = named subquery, readable. Only CTEs can recurse.",
       "Recursive CTE: anchor UNION ALL step joined back to the CTE.",
       "Scalar subquery returning >1 row = error."],
"s5": ["Window = compute over related rows, keep every row.",
       "ROW_NUMBER 1234 · RANK 1224 · DENSE_RANK 1223.",
       "Top N per group: DENSE_RANK in a CTE, filter outside.",
       "LAG/LEAD = previous/next row. SUM() OVER (ORDER BY) = running total.",
       "Gaps and islands: date − ROW_NUMBER is constant in a streak."],
"s6": ["Index = sorted B+ tree; ~3–4 page reads to find a key.",
       "Composite (a, b): leftmost prefix. a=? works, b=? alone doesn't.",
       "Index killers: function on column, LIKE '%x', type mismatch, low selectivity.",
       "EXPLAIN ANALYZE: compare estimated vs actual rows."],
"s7": ["Name the pattern before writing the query.",
       "'NULL if none' → scalar subquery wrapper.",
       "Ratios: multiply by 100.0 to avoid integer division.",
       "Latest/dedupe row: ROW_NUMBER() = 1."],
}

QUIZ = [
("Which clause runs first?", ["SELECT", "WHERE", "ORDER BY"], 1, "FROM, then WHERE, long before SELECT."),
("`SELECT * FROM employees WHERE dept_id = NULL` returns…", ["Zoya", "No rows", "An error"], 1, "Comparisons with NULL are unknown."),
("`AVG` over salaries (100, NULL, 200) returns…", ["100", "150", "NULL"], 1, "AVG ignores NULLs: (100 + 200) / 2."),
("Where does a condition on COUNT(*) go?", ["WHERE", "HAVING", "ON"], 1, "Aggregates are filtered after grouping."),
("LEFT JOIN employees → departments: how many rows for 5 employees (one with NULL dept)?", ["4", "5", "6"], 1, "LEFT keeps every employee."),
("LEFT JOIN orders, then `WHERE o.amount > 100`. Employees with no orders are…", ["Kept with NULLs", "Removed", "Duplicated"], 1, "NULL > 100 is unknown, so WHERE drops them."),
("Best way to find departments with no employees?", ["INNER JOIN", "LEFT JOIN + WHERE e.id IS NULL", "CROSS JOIN"], 1, "The anti-join pattern."),
("A subquery that references the outer query's row is…", ["Correlated", "Recursive", "Scalar only"], 0, "It depends on the current outer row."),
("DENSE_RANK on 300, 200, 200, 100 gives…", ["1 2 3 4", "1 2 2 4", "1 2 2 3"], 2, "No gaps after ties."),
("Why can't you filter `WHERE ROW_NUMBER() OVER (...) = 1`?", ["Syntax only", "Window functions run after WHERE", "ROW_NUMBER needs GROUP BY"], 1, "Compute in a CTE, then filter."),
("`SUM(amount) OVER (ORDER BY created)` gives…", ["One total", "A running total", "A per-day total only"], 1, "Each row sums all rows up to it."),
("Index on (emp_id, created). Which query can't use its order?", ["WHERE emp_id = 2", "WHERE emp_id = 2 AND created > X", "WHERE created > X"], 2, "Leftmost-prefix rule."),
("`WHERE LOWER(email) = 'a@b.com'` with a plain index on email…", ["Uses the index", "Usually can't use it", "Errors"], 1, "A function on the column hides it; use an expression index."),
("`COUNT(*)` after a LEFT JOIN for an employee with no orders gives…", ["0", "1", "NULL"], 1, "The unmatched row still counts; use COUNT(o.id)."),
("In Postgres `SELECT 3 / 4` returns…", ["0.75", "0", "1"], 1, "Integer division; use 3.0 / 4."),
]

HANDS = [
("Set up a local Postgres", "Install Postgres (or use a free cloud instance), create the sample schema and rows from section 1, and run every example query.", "40 min"),
("Practice set", "Solve P1–P8 in section 7 without revealing, then compare.", "60 min"),
("LeetCode SQL 50, part 1", "Problems 1–25 of the SQL 50 study plan; tag each with its pattern in a notes file.", "3–4 h"),
("LeetCode SQL 50, part 2", "Problems 26–50; redo any you needed hints for on Saturday.", "3–4 h"),
("Index experiment", "Insert 1M rows into orders with generate_series; time a filter before and after an index, read both EXPLAIN ANALYZE plans, and screenshot them into your notes.", "45 min"),
("Window drills", "Write: top 2 per department, 7-day moving average of orders, gaps-and-islands for consecutive order days.", "45 min"),
]

READ = [
("PostgreSQL tutorial (official)", "https://www.postgresql.org/docs/current/tutorial.html", "1–4", "Chapters 2–3"),
("PostgreSQL: window functions tutorial", "https://www.postgresql.org/docs/current/tutorial-window.html", "5", "Whole page"),
("PostgreSQL: WITH queries (CTEs)", "https://www.postgresql.org/docs/current/queries-with.html", "4", "Recursive section"),
("PostgreSQL: using EXPLAIN", "https://www.postgresql.org/docs/current/using-explain.html", "6", "Whole page"),
("Use The Index, Luke (free book)", "https://use-the-index-luke.com/", "6", "Chapters 1–2"),
("LeetCode SQL 50 study plan", "https://leetcode.com/studyplan/top-sql-50/", "7", "All 50"),
]

TOPIC = {"id": "C3", "title": "SQL", "sec": "C3", "map": "map", "quizItem": None,
         "intro": "About 15 h, half of it practice. Every example uses one small sample schema, so you can run them all in Postgres. Learn the run order first; most SQL bugs come from forgetting it. Pass mark: 12/15.",
         "handsIntro": "Use Postgres (the syntax interviewers expect). Keep a <code>c3-sql</code> folder with one .sql file per problem, tagged with its pattern.",
         "extra": "Use The Index, Luke is free and the best short read on indexes."}
