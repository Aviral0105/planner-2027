"""C2 · Operating systems."""
import notes_svg as d

A, P = "acc", "plain"

SVG = {
"map": lambda: d.cards("c2map", "C2 in one picture: the OS virtualises CPU and memory, and coordinates threads", [
    ("CPU", ["1 Processes + fork/exec", "2 Kernel mode + syscalls", "3 Scheduling"], A),
    ("Memory", ["4 Virtual memory + paging", "5 Page faults + replacement"], A),
    ("Concurrency", ["6 Threads vs processes", "7 Locks", "8 CVs + semaphores", "9 Deadlock", "10 Event loops"], A)]),
"states": lambda: d.arch("pst", "A process moves between five states; only one runs per core at a time", {
    "new": (90, 110, 120, 44, "New", None, P), "ready": (290, 110, 140, 44, "Ready", None, A), "run": (520, 110, 140, 44, "Running", None, A),
    "done": (690, 110, 110, 44, "Terminated", None, P), "wait": (405, 240, 160, 44, "Waiting (blocked)", None, P)},
    [("new", "ready", "admitted"), ("path", "M360 98H450", "dispatch", 405, 90), ("path", "M450 122H360", "preempted / time slice over", 405, 142),
     ("run", "done", "exit()"), ("run", "wait", "I/O or lock wait"), ("wait", "ready", "I/O done")], 280),
"fork": lambda: d.seq("fork", "fork() copies the process, exec() replaces its program, wait() reaps it", ["Parent", "Kernel", "Child"], [
    (0, 1, "fork()"), (1, 2, "copy of parent (copy-on-write pages)"), (1, 0, "returns child PID", "dash"), (1, 2, "returns 0", "dash"),
    (2, 1, "exec(\"/bin/ls\")"), (1, 1, "load new program into child"), (0, 1, "wait(&status)"), (2, 1, "exit(0)"),
    (1, 0, "child's exit status; zombie removed", "dash")],
    ["A child that exited but was not waited on is a zombie; a child whose parent died is an orphan, adopted by init/systemd."]),
"syscall": lambda: d.seq("sys", "A system call traps into the kernel and comes back", ["User code", "libc", "Kernel"], [
    (0, 1, "read(fd, buf, n)"), (1, 2, "syscall instruction (trap, mode → kernel)"), (2, 2, "save registers, run handler"),
    (2, 2, "copy data into user buffer"), (2, 1, "return-from-trap (mode → user)", "dash"), (1, 0, "bytes read", "dash")],
    ["User mode cannot touch hardware or other processes' memory. The only way in is a trap, through a fixed table of handlers."]),
"ctx": lambda: d.flow("ctx", "A context switch: save one process, restore another", [
    ("Timer interrupt", "hardware fires every\nfew ms", P), ("Enter kernel", "save P1 registers\nto its PCB", P), ("Scheduler", "picks P2 from\nthe ready queue", A),
    ("Restore P2", "load P2 registers,\nswitch page table", P), ("Return to user", "P2 continues where\nit stopped", P), ("Hidden cost", "cold caches + TLB\nflush on process switch", "bad")], cols=3),
"sched": lambda: d.gantt("sch", "Same 3 jobs, three schedulers: SJF has the lowest average wait", [
    ("FCFS", [(0, 5, "P1", A), (5, 8, "P2", P), (8, 9, "P3", "good")]),
    ("SJF", [(0, 1, "P3", "good"), (1, 4, "P2", P), (4, 9, "P1", A)]),
    ("RR (q = 2)", [(0, 2, "P1", A), (2, 4, "P2", P), (4, 5, "P3", "good"), (5, 7, "P1", A), (7, 8, "P2", P), (8, 9, "P1", A)])],
    9, 1, ["Bursts: P1 = 5, P2 = 3, P3 = 1, all arrive at 0. Average wait: FCFS 4.33 · SJF 1.67 · RR 4.33 (but RR responds fastest: first run by t = 4)."]),
"translate": lambda: d.arch("vm", "Every memory access: virtual address → TLB → page table → physical frame", {
    "va": (110, 100, 170, 56, "Virtual address", "VPN | offset", A), "tlb": (330, 100, 150, 56, "TLB", "small cache of\nVPN → frame", P),
    "pa": (620, 100, 200, 56, "Physical address", "frame | same offset", "good"), "pt": (330, 230, 170, 56, "Page table walk", "4 levels on x86-64", P),
    "pf": (620, 230, 200, 56, "Page fault", "OS loads page from disk,\nupdates table, retries", "bad")},
    [("va", "tlb", ""), ("tlb", "pa", "hit (~1 cycle)", "green"), ("path", "M310 130V200", "miss", 288, 170), ("path", "M350 200V130", "fill TLB", 386, 170),
     ("path", "M415 214L520 120", "valid PTE", 488, 178), ("path", "M415 240H520", "not present", 468, 256)], 270),
"threads": lambda: d.arch("thr", "Threads share the process's memory; each has its own stack and registers", {
    "z": (380, 170, 712, 220, "One process", None, "zone"),
    "code": (130, 110, 170, 44, "Code", None, P), "heap": (310, 110, 150, 44, "Heap", None, A), "files": (480, 110, 150, 44, "Open files", None, P), "glob": (640, 110, 140, 44, "Globals", None, P),
    "t1": (190, 220, 200, 56, "Thread 1", "own stack + registers", "good"), "t2": (420, 220, 200, 56, "Thread 2", "own stack + registers", "good"), "t3": (630, 220, 160, 56, "Thread 3", "own stack", "good")},
    [("t1", "heap", "", "dash"), ("t2", "heap", "", "dash"), ("t3", "heap", "", "dash")], 300,
    ["Process switch = new page table (TLB flush). Thread switch = same address space, cheaper. Shared heap = data races unless you lock."]),
"race": lambda: d.gantt("race", "count += 1 is three steps: two threads can lose an update", [
    ("Thread A", [(0, 1, "load 5", P), (2, 3, "add → 6", P), (4, 5, "store 6", A)]),
    ("Thread B", [(1, 2, "load 5", P), (3, 4, "add → 6", P), (5, 6, "store 6", "bad")])],
    6, 1, ["Two increments, final value 6 instead of 7. A mutex around load-add-store makes it one critical section."]),
"pc": lambda: d.arch("pc", "Producer–consumer: two semaphores count space and items, a mutex guards the buffer", {
    "p": (100, 120, 150, 56, "Producers", "wait(empty)\nlock → put → unlock", P), "buf": (380, 120, 190, 56, "Bounded buffer (N)", "protected by mutex", A),
    "c": (660, 120, 150, 56, "Consumers", "wait(full)\nlock → take → unlock", P)},
    [("p", "buf", "signal(full)"), ("buf", "c", "signal(empty)")], 170,
    ["empty starts at N, full starts at 0. Producers block when the buffer is full, consumers when it is empty."]),
"deadlock": lambda: d.arch("dl", "Deadlock = a cycle of waiting: each thread holds what the other needs", {
    "t1": (200, 100, 150, 44, "Thread 1", None, A), "t2": (560, 100, 150, 44, "Thread 2", None, A),
    "la": (200, 230, 150, 44, "Lock A", None, P), "lb": (560, 230, 150, 44, "Lock B", None, P)},
    [("la", "t1", "held by"), ("lb", "t2", "held by"), ("t1", "lb", "T1 waits for B", "dash", (-90, -10)), ("t2", "la", "T2 waits for A", "dash", (90, -10))], 270,
    ["Fix: every thread takes locks in the same global order (A before B), so the cycle can never form."]),
"evloop": lambda: d.flow("ev", "An event loop: one thread, many sockets, never blocks", [
    ("Register sockets", "with epoll / kqueue", P), ("epoll_wait()", "sleep until some\nsocket is ready", A), ("Ready list", "fds that can read\nor write now", P),
    ("Run callbacks", "non-blocking read /\nwrite, short work", P), ("Back to wait", "repeat forever", P), ("Never", "block inside a callback\n(it stalls everyone)", "bad")], cols=3),
}

SECTIONS = [
("s1", "Processes, states, fork/exec/wait", ["cC2-1"], r"""
A **process** is a running program: its own address space (code, heap, stack), registers, open files and a PID. The kernel tracks each one in a **process control block (PCB)**.

[[svg:states]]

### Concepts

- **States**: new → ready → running → (waiting) → terminated. Many processes can be ready; one runs per core.
- **`fork()`** creates a child that is a copy of the parent. Modern kernels use **copy-on-write**: pages are shared until one side writes.
- **`exec()`** replaces the current program with a new one (same PID). `fork` + `exec` is how a shell starts commands.
- **`wait()`** lets the parent collect the child's exit status. Until then, an exited child is a **zombie**. A child whose parent dies is an **orphan** and is adopted by `init`/`systemd`.

[[svg:fork]]

```python
import os, sys

pid = os.fork()
if pid == 0:                         # child
    os.execvp("ls", ["ls", "-l"])    # replaces the child's program
    sys.exit(1)                      # only reached if exec fails
else:                                # parent
    _, status = os.waitpid(pid, 0)   # reap the child: no zombie
    print("child exited with", os.waitstatus_to_exitcode(status))
```

### Why / trade-offs

- Separate `fork` and `exec` let the shell change the child before running the program (redirect stdout, set env vars, change directory).
- Copy-on-write makes `fork` cheap even for a 2 GB process: only touched pages are copied.
- Processes are isolated: one crashing cannot corrupt another. The price is heavier creation and switching than threads.

### Interview Q&A

??? What happens when you run `ls` in a shell?
The shell calls `fork()`; the child sets up redirections then calls `exec("ls")`; the parent calls `wait()` and prints the prompt when the child exits.
???
??? What is a zombie process and how do you get rid of it?
A child that has exited but whose parent has not called `wait()`. Its PCB entry stays. Fix the parent to `wait()` (or handle `SIGCHLD`); killing the parent makes init adopt and reap it.
???
??? What does `fork()` return?
The child's PID in the parent, 0 in the child, and -1 on failure.
???
??? Process vs program?
A program is a file on disk; a process is a program in execution with its own state. One program can run as many processes.
???

### Traps

- Forgetting that both parent and child continue from the line after `fork()`.
- Saying `fork` copies all memory immediately: it is copy-on-write.
- Confusing zombie (dead, not reaped) with orphan (alive, parent gone).
"""),

("s2", "Context switch, user vs kernel mode, system calls", ["cC2-2"], r"""
The CPU runs in **user mode** (restricted) or **kernel mode** (full access). Programs ask the kernel for anything privileged through **system calls**, which trap into kernel mode and back.

[[svg:syscall]]

### Concepts

- **Limited direct execution**: your code runs directly on the CPU for speed; the kernel keeps control through traps and a **timer interrupt**.
- **System call**: a trap instruction switches to kernel mode and jumps to a fixed handler table. Examples: `read`, `write`, `open`, `fork`, `mmap`.
- **Interrupt vs exception vs trap**: interrupts come from hardware (timer, disk); exceptions from faults (divide by zero, page fault); traps are deliberate (syscalls).
- **Context switch**: the kernel saves the running process's registers into its PCB and restores another's.

[[svg:ctx]]

### Why / trade-offs

- Mode separation is what lets the OS protect processes from each other and from hardware misuse.
- A syscall costs roughly 100 ns – 1 µs: cheap, but not free. That is why buffered I/O (writing 4 KB at once) beats one `write` per byte.
- Context switches cost a few microseconds directly, plus cold caches and TLB misses afterwards. Too many threads means more time switching than working.

### Interview Q&A

??? Why can't a user program just write to the disk directly?
Device access needs privileged instructions that only run in kernel mode; the CPU raises an exception if user mode tries. The program must ask via a syscall.
???
??? How does the OS take the CPU back from a program stuck in an infinite loop?
The timer interrupt fires every few milliseconds, switches to kernel mode, and the scheduler can run something else.
???
??? What is saved during a context switch?
General registers, program counter, stack pointer, flags, and (for a process switch) the page-table base register; the kernel stack holds the rest.
???

### Traps

- Thinking a function call into libc is a syscall: `printf` usually buffers and only calls `write` occasionally.
- Mixing up "mode switch" (user ↔ kernel, same process) with "context switch" (different process/thread).
"""),

("s3", "CPU scheduling: FCFS, SJF, RR, MLFQ", ["cC2-3"], r"""
The scheduler picks which ready process runs next. Every policy trades **turnaround** (finish fast), **response time** (start fast) and **fairness**.

[[svg:sched]]

### Concepts

| Policy | Rule | Good at | Bad at |
| --- | --- | --- | --- |
| FCFS | Run in arrival order | Simple, no starvation | Convoy effect: short jobs wait behind a long one |
| SJF / SRTF | Shortest (remaining) job first | Optimal average waiting time | Needs job lengths; long jobs can starve |
| Round Robin | Each job gets a time slice q, then back of the queue | Response time, fairness | Turnaround worse; tiny q = switching overhead |
| Priority | Highest priority first | Important work first | Starvation → fix with **aging** |
| MLFQ | Several queues; new jobs start high, drop when they use a full slice | Learns: interactive jobs stay high, batch jobs sink | Gaming (yield just before slice ends) → fix with periodic priority boost |

- **Turnaround** = completion − arrival. **Waiting** = turnaround − burst. **Response** = first run − arrival.
- **Preemptive** schedulers can interrupt a running job (RR, SRTF); non-preemptive ones cannot (FCFS, SJF).
- Linux's default (CFS, and EEVDF since 6.6) gives each task a fair share of CPU time weighted by its nice value.

### Why / trade-offs

- No policy wins everything: SJF minimises average wait, RR minimises response time. Interactive systems care about response; batch systems about turnaround.
- RR's quantum must be much larger than the context-switch cost (e.g. 10 ms vs a few µs), or the CPU spends its time switching.

### Interview Q&A

??? Compute average waiting time for P1 = 5, P2 = 3, P3 = 1 (all arrive at 0) under FCFS and SJF.
FCFS: waits 0, 5, 8 → 4.33. SJF runs P3, P2, P1: waits 4, 1, 0 → 1.67.
???
??? What is the convoy effect?
In FCFS, many short jobs queue behind one long CPU-bound job, so average waiting time balloons.
???
??? How does MLFQ avoid starvation?
Every so often it boosts all jobs back to the top queue, so long jobs get CPU time again.
???
??? What is aging?
Gradually raising the priority of a job the longer it waits, so low-priority jobs eventually run.
???

### Traps

- Forgetting that waiting time excludes the job's own run time.
- Assuming RR always improves turnaround: with equal-length jobs it makes turnaround worse.
"""),

("s4", "Virtual memory, paging, TLB, multi-level page tables", ["cC2-4", "cC2-5"], r"""
Every process sees its own **virtual address space** starting at 0. Hardware translates each virtual address to a physical one using **page tables**, and caches recent translations in the **TLB**.

[[svg:translate]]

### Concepts

- **Pages and frames**: memory is cut into fixed-size pages (usually 4 KB). A virtual page maps to a physical frame.
- **Address split**: with 4 KB pages, the low 12 bits are the **offset** (unchanged), the rest is the **virtual page number (VPN)**.
- **Page table entry (PTE)**: frame number + bits: present/valid, read/write, user/kernel, dirty, accessed.
- **TLB**: a tiny, fast cache of VPN → frame. Hit rates above 99% are normal thanks to locality. On a process switch the TLB is flushed or tagged with an address-space ID.
- **Multi-level page tables**: a flat table for a 48-bit space would be huge (2^36 entries). A tree of small tables (4 levels on x86-64) only allocates the parts that are used.
- **Huge pages** (2 MB / 1 GB) cut TLB misses for big-memory programs like databases.

```text
Virtual address 0x00403ABC with 4 KB pages
offset = 0xABC  (low 12 bits)
VPN    = 0x00403
page table: VPN 0x00403 -> frame 0x1F2
physical  = 0x1F2ABC
```

### Why / trade-offs

- Isolation: one process cannot even name another's memory.
- Convenience: every program links at the same addresses; memory can be larger than RAM (backed by disk).
- Cost: every access needs translation. The TLB makes it nearly free when it hits; a miss means walking up to 4 levels of tables.
- Smaller pages waste less memory (internal fragmentation) but need more PTEs and TLB entries.

### Interview Q&A

??? Why paging instead of segmentation?
Fixed-size pages avoid external fragmentation (any free frame fits any page) and make allocation simple.
???
??? What happens on a TLB miss?
Hardware (on x86) walks the page table to find the PTE, loads it into the TLB, and retries the access. If the PTE is not present, it raises a page fault.
???
??? Why multi-level page tables?
They save memory: unused regions of the address space need no second-level tables at all.
???
??? What is internal fragmentation in paging?
The unused part of the last page of an allocation; on average half a page per region.
???

### Traps

- Saying virtual memory means "using disk as RAM": swapping is one use, but the core idea is translation and isolation.
- Forgetting the offset is copied unchanged into the physical address.
"""),

("s5", "Page faults, swapping, page replacement", ["cC2-6"], r"""
A **page fault** happens when a process touches a page that is not in RAM. The OS finds a free frame (or evicts one), loads the page, updates the table and restarts the instruction.

### Concepts

- **Minor fault**: page is in memory but not mapped yet (e.g. first touch, copy-on-write). **Major fault**: must be read from disk; about 1000× slower.
- **Demand paging**: pages are loaded only when first used.
- **Replacement policies**: when RAM is full, which page goes?
  - **OPT (Belady)**: evict the page used furthest in the future. Optimal, impossible in practice; used as a benchmark.
  - **FIFO**: evict the oldest. Simple, suffers **Belady's anomaly** (more frames can give more faults).
  - **LRU**: evict the least recently used. Close to OPT thanks to locality; exact LRU is expensive.
  - **Clock (second chance)**: approximates LRU using the accessed bit; what real kernels do.
- **Thrashing**: the working set does not fit in RAM, so the system spends its time paging. Fix: run fewer processes or add memory.

Reference string `7 0 1 2 0 3 0 4` with 3 frames:

| Access | 7 | 0 | 1 | 2 | 0 | 3 | 0 | 4 | Faults |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FIFO | F | F | F | F (out 7) | hit | F (out 0) | F (out 1) | F (out 2) | 7 |
| LRU | F | F | F | F (out 7) | hit | F (out 1) | hit | F (out 2) | 6 |

```python
from collections import OrderedDict

def lru_faults(refs, frames):
    mem, faults = OrderedDict(), 0
    for p in refs:
        if p in mem:
            mem.move_to_end(p)          # mark as most recently used
        else:
            faults += 1
            if len(mem) == frames:
                mem.popitem(last=False)  # evict least recently used
            mem[p] = True
    return faults

print(lru_faults([7, 0, 1, 2, 0, 3, 0, 4], 3))   # 6
```

### Why / trade-offs

- LRU works because programs show **temporal locality**: what was used recently will be used again soon.
- Dirty pages must be written back before eviction, so kernels prefer evicting clean pages.

### Interview Q&A

??? What is Belady's anomaly?
With FIFO, adding frames can increase page faults for some reference strings. LRU and OPT never show it (they are stack algorithms).
???
??? What is thrashing and how do you detect it?
Constant paging because active pages don't fit in RAM: CPU utilisation drops while disk I/O and page-fault rate spike.
???
??? How do kernels approximate LRU cheaply?
The clock algorithm: frames in a circle, each with an accessed bit; the hand clears set bits and evicts the first page whose bit is already clear.
???

### Traps

- Counting the first loads as hits: initial loads are faults too (compulsory misses).
- Implementing LRU with a list and O(n) search in interviews; use a hash map + doubly linked list (or `OrderedDict`).
"""),

("s6", "Threads vs processes", ["cC2-7"], r"""
A **thread** is a separate flow of execution inside a process. Threads share code, heap, globals and open files; each has its own **stack, registers and program counter**.

[[svg:threads]]

### Concepts

| | Process | Thread |
| --- | --- | --- |
| Memory | Own address space | Shares the process's |
| Create cost | High (new page tables) | Low |
| Switch cost | Higher (TLB flush) | Lower |
| Communication | IPC: pipes, sockets, shared memory | Just shared variables (needs locks) |
| Crash impact | Isolated | One bad thread can kill the process |

- **Kernel threads** are scheduled by the OS (Linux: each thread is a task). **User-level threads / green threads / coroutines** are scheduled by a runtime inside one process.
- **Race condition**: the result depends on the timing of threads touching shared data.

[[svg:race]]

### Why / trade-offs

- Threads make sharing easy and cheap, which is exactly what makes them dangerous.
- Browsers use a process per tab for isolation; web servers use thread pools or event loops for cheap concurrency.

### Interview Q&A

??? When would you choose processes over threads?
When you need isolation (a crash must not take others down), security boundaries, or true CPU parallelism in Python (GIL).
???
??? What does a thread NOT share with other threads in the same process?
Its stack, registers, program counter and thread-local storage.
???
??? Why is `count += 1` not thread-safe?
It is load, add, store. Two threads can both load the old value and one update is lost.
???

### Traps

- Saying threads have separate heaps.
- Forgetting that Python's GIL limits CPU parallelism for threads but not I/O concurrency (see C1 section 7).
"""),

("s7", "Locks, mutexes, spinlocks", ["cC2-8"], r"""
A **lock** turns a critical section into something only one thread executes at a time. Correct locks give **mutual exclusion**, **progress** and **bounded waiting**.

### Concepts

- **Mutex**: a thread that can't get the lock **sleeps**; the kernel wakes it later. Good when the critical section is long or contended.
- **Spinlock**: a thread that can't get the lock **loops** checking it. Good only for very short sections on multi-core (no sleep/wake cost); wastes CPU otherwise.
- **Hardware support**: atomic instructions such as **test-and-set** and **compare-and-swap (CAS)** build locks.
- **Read–write lock**: many readers or one writer.
- **Lock granularity**: one big lock is simple but serialises everything; fine-grained locks scale but risk deadlock.
- **Lock-free** structures use CAS loops instead of locks.

```python
import threading

count = 0
lock = threading.Lock()

def work():
    global count
    for _ in range(100_000):
        with lock:              # acquire ... release, even on exceptions
            count += 1

ts = [threading.Thread(target=work) for _ in range(4)]
[t.start() for t in ts]; [t.join() for t in ts]
print(count)                    # always 400000
```

```c
// spinlock built from test-and-set (pseudo-C)
void lock(int *flag)   { while (test_and_set(flag, 1) == 1) ; }  // spin
void unlock(int *flag) { *flag = 0; }
```

### Why / trade-offs

- Spinning beats sleeping only when the wait is shorter than two context switches.
- Holding a lock while doing I/O is a classic performance bug: everyone waits on the disk.

### Interview Q&A

??? Mutex vs spinlock?
A mutex sleeps while waiting (good for long waits); a spinlock busy-waits (good for very short waits on multi-core, bad on single core).
???
??? What is compare-and-swap?
An atomic instruction: if memory equals the expected value, write the new value and report success; otherwise fail. Lock-free code loops on it.
???
??? What is priority inversion?
A high-priority thread waits on a lock held by a low-priority thread, which is pre-empted by a medium one. Fix: priority inheritance.
???

### Traps

- Forgetting to release a lock on an error path; use `with lock:` or try/finally.
- Using a spinlock on a single-core machine: the holder can't run while you spin.
"""),

("s8", "Condition variables, semaphores, producer–consumer", ["cC2-9"], r"""
Locks stop threads from colliding; **condition variables** and **semaphores** let threads **wait for something to happen**.

[[svg:pc]]

### Concepts

- **Condition variable**: `wait()` releases the lock and sleeps atomically; `notify()` wakes a waiter, which re-acquires the lock. Always wait **in a while loop** that re-checks the condition (spurious wake-ups, other threads may take the item first).
- **Semaphore**: an integer with `wait()` (P: decrement, block if it would go below 0) and `signal()` (V: increment, wake a waiter). A semaphore initialised to 1 acts as a lock; to N, it limits N concurrent users.
- **Producer–consumer (bounded buffer)**: semaphores `empty = N`, `full = 0`, plus a mutex for the buffer.
- **Readers–writers**, **dining philosophers**: classic problems built from the same tools.

```python
import threading, collections

class BoundedQueue:
    def __init__(self, n):
        self.buf, self.n = collections.deque(), n
        self.lock = threading.Lock()
        self.not_full = threading.Condition(self.lock)
        self.not_empty = threading.Condition(self.lock)

    def put(self, x):
        with self.lock:
            while len(self.buf) == self.n:     # while, not if
                self.not_full.wait()
            self.buf.append(x)
            self.not_empty.notify()

    def get(self):
        with self.lock:
            while not self.buf:
                self.not_empty.wait()
            x = self.buf.popleft()
            self.not_full.notify()
            return x
```

### Why / trade-offs

- Busy-waiting on a flag burns CPU; a condition variable sleeps until it is worth checking again.
- In real Python code, use `queue.Queue`: it is exactly this, already correct.

### Interview Q&A

??? Why must `wait()` be inside a while loop?
Another thread may grab the item between the signal and your wake-up, and spurious wake-ups are allowed. Re-check the condition.
???
??? Binary semaphore vs mutex?
A mutex has an owner (only the locker unlocks); a semaphore has no owner, so any thread can signal it. Semaphores are for signalling, mutexes for exclusion.
???
??? Solve producer–consumer with semaphores.
`empty = N`, `full = 0`, `mutex = 1`. Producer: wait(empty), wait(mutex), put, signal(mutex), signal(full). Consumer: wait(full), wait(mutex), take, signal(mutex), signal(empty).
???

### Traps

- Swapping the order `wait(mutex)` then `wait(empty)` in the producer: it can sleep while holding the mutex → deadlock.
- Using `notify()` when several kinds of waiters share one condition; use two conditions or `notify_all()`.
"""),

("s9", "Deadlock: 4 conditions, prevention, avoidance", ["cC2-10"], r"""
**Deadlock**: a set of threads each waiting for a resource held by another in the set, so none can proceed.

[[svg:deadlock]]

### Concepts

All four **Coffman conditions** must hold:

1. **Mutual exclusion**: a resource is held by one thread at a time.
2. **Hold and wait**: a thread holds one resource while waiting for another.
3. **No preemption**: resources can't be taken away.
4. **Circular wait**: a cycle in the wait-for graph.

Break any one to prevent deadlock:

| Strategy | Breaks | Example |
| --- | --- | --- |
| Lock ordering | Circular wait | Always lock accounts by ascending ID |
| Acquire all at once | Hold and wait | Take both locks or neither |
| `trylock` + back off | No preemption | Release what you hold if the second lock fails |
| Lock-free design | Mutual exclusion | CAS-based queue |

- **Avoidance**: Banker's algorithm only grants a request if the system stays in a **safe state**. Rarely used in practice.
- **Detection + recovery**: build the wait-for graph, find a cycle, kill or roll back a victim. Databases do this.
- **Livelock**: threads keep reacting to each other and make no progress (both back off and retry in sync).

```python
import threading

def transfer(a, b, amt):
    first, second = (a, b) if a.id < b.id else (b, a)   # global lock order
    with first.lock, second.lock:
        a.balance -= amt
        b.balance += amt
```

### Why / trade-offs

- Lock ordering is the cheapest fix and the one interviewers expect.
- Databases accept deadlocks and detect them, because preventing them would limit concurrency too much.

### Interview Q&A

??? Name the four deadlock conditions.
Mutual exclusion, hold and wait, no preemption, circular wait.
???
??? Two threads transfer money between accounts A and B in opposite directions and hang. Fix?
Lock the two accounts in a fixed order (e.g. by account ID), so both threads lock A first.
???
??? Deadlock vs starvation vs livelock?
Deadlock: nobody runs. Starvation: some thread never gets a turn while others progress. Livelock: threads keep running but make no progress.
???

### Traps

- Saying "use a timeout" as the only answer; explain which condition you are breaking.
- Forgetting that a single thread can deadlock itself by re-locking a non-reentrant lock.
"""),

("s10", "Event-based concurrency: how async I/O works", ["cC2-11"], r"""
Instead of a thread per connection, an **event loop** asks the kernel "which of these sockets are ready?" and handles each ready one with a short, non-blocking callback. This is how Node.js, nginx, Redis and Python's asyncio scale to thousands of connections on one thread.

[[svg:evloop]]

### Concepts

- **Blocking I/O**: `read()` sleeps until data arrives; one thread per connection.
- **Non-blocking I/O**: `read()` returns immediately with `EAGAIN` if no data.
- **I/O multiplexing**: `select`, `poll`, **`epoll`** (Linux), `kqueue` (macOS/BSD) watch many file descriptors at once. `epoll` is O(ready) rather than O(all).
- **Async I/O**: `io_uring` (Linux) submits operations and gets completions later, even for files.
- **Coroutines**: `async`/`await` are syntax over an event loop: `await` = "register interest, give control back, resume me when ready".

```python
import selectors, socket

sel = selectors.DefaultSelector()          # epoll on Linux
srv = socket.socket(); srv.bind(("", 8080)); srv.listen(); srv.setblocking(False)
sel.register(srv, selectors.EVENT_READ, data=None)

while True:
    for key, _ in sel.select():            # sleeps until something is ready
        if key.data is None:               # new connection
            conn, _ = srv.accept(); conn.setblocking(False)
            sel.register(conn, selectors.EVENT_READ, data="client")
        else:
            data = key.fileobj.recv(1024)
            if data: key.fileobj.send(data)            # echo
            else: sel.unregister(key.fileobj); key.fileobj.close()
```

### Why / trade-offs

- Event loops have tiny per-connection cost (no stack per thread) and no locks, since only one callback runs at a time.
- One slow callback or blocking call freezes every connection; CPU work must go to a worker pool.
- Code is harder to read without `async`/`await`; stack traces are less obvious.

### Interview Q&A

??? How does nginx handle 10,000 connections with a few workers?
Each worker runs an event loop over epoll with non-blocking sockets, handling whichever connections are ready.
???
??? select vs epoll?
`select` scans every fd each call and has a size limit; `epoll` keeps the interest set in the kernel and returns only ready fds, so it scales to many connections.
???
??? What happens if you do CPU-heavy work inside an event loop callback?
All other connections stall until it finishes. Offload to a thread or process pool.
???

### Traps

- Thinking async makes code run in parallel: it is concurrency on one thread.
- Calling a blocking library (e.g. `requests`) inside an async handler.
"""),
]

SHORT = {
"s1": ["Process = program in execution: address space + registers + files + PID (tracked in a PCB).",
       "fork() returns child PID to parent, 0 to child. Copy-on-write.",
       "exec() replaces the program, keeps the PID. Shell = fork + exec + wait.",
       "Zombie = exited, not reaped. Orphan = parent died, adopted by init."],
"s2": ["User mode can't touch hardware. Syscall = trap into kernel and back.",
       "Timer interrupt is how the OS takes the CPU back.",
       "Context switch saves/restores registers + PC (+ page table for processes).",
       "Mode switch ≠ context switch."],
"s3": ["Waiting = turnaround − burst. Turnaround = finish − arrival.",
       "SJF = best average wait, needs lengths, can starve. RR = best response.",
       "FCFS convoy effect: short jobs stuck behind a long one.",
       "MLFQ: start high, drop on full slice, periodic boost stops starvation. Aging fixes priority starvation."],
"s4": ["Virtual address = VPN | offset. Offset copied unchanged.",
       "TLB caches VPN → frame; >99% hits thanks to locality.",
       "Multi-level page tables save memory: unused regions need no tables.",
       "Paging kills external fragmentation; internal fragmentation ≈ half a page."],
"s5": ["Page fault → load page → update PTE → restart instruction. Major = disk.",
       "OPT = benchmark. FIFO = Belady's anomaly. LRU ≈ OPT. Clock = real-world LRU.",
       "Thrashing: working set > RAM; CPU drops, page faults spike.",
       "LRU in code = hash map + doubly linked list (OrderedDict)."],
"s6": ["Threads share code, heap, globals, files. Own stack, registers, PC.",
       "Thread switch is cheaper (same address space).",
       "count += 1 = load, add, store → race.",
       "Processes for isolation and Python CPU parallelism."],
"s7": ["Mutex sleeps, spinlock spins. Spin only for very short sections on multi-core.",
       "Locks are built on atomic test-and-set / CAS.",
       "Never hold a lock during I/O.",
       "Priority inversion → priority inheritance."],
"s8": ["CV wait() releases the lock and sleeps atomically. Always in a while loop.",
       "Semaphore: P = wait (decrement/block), V = signal (increment/wake).",
       "Producer–consumer: empty = N, full = 0, mutex = 1. Wait on empty/full BEFORE mutex.",
       "Mutex has an owner; semaphore doesn't."],
"s9": ["Deadlock needs all 4: mutual exclusion, hold & wait, no preemption, circular wait.",
       "Easiest fix: global lock ordering.",
       "Databases detect deadlocks (wait-for graph) and abort a victim.",
       "Livelock: busy but no progress."],
"s10": ["Event loop: epoll_wait → run ready callbacks → repeat. One thread.",
        "epoll returns only ready fds (scales); select scans all.",
        "async/await = syntax over an event loop. Concurrency, not parallelism.",
        "Never block or do heavy CPU work inside a callback."],
}

QUIZ = [
("What does `fork()` return in the child process?", ["The parent's PID", "0", "The child's PID"], 1, "Child gets 0; the parent gets the child's PID."),
("A child exited but the parent never called `wait()`. The child is a…", ["Orphan", "Zombie", "Daemon"], 1, "Exited but not reaped = zombie."),
("How does the OS regain the CPU from a process in an infinite loop?", ["The process must call yield()", "Timer interrupt", "The TLB expires"], 1, "The timer interrupt switches to kernel mode periodically."),
("Jobs P1 = 6, P2 = 2, P3 = 1 arrive at 0. Average waiting time under SJF?", ["1.33", "3", "4.33"], 0, "Order P3, P2, P1: waits 0, 1, 3 → 4/3 ≈ 1.33."),
("Which scheduler suffers the convoy effect?", ["FCFS", "Round Robin", "MLFQ"], 0, "Short jobs queue behind a long one."),
("With 4 KB pages, how many bits of a virtual address are the offset?", ["10", "12", "16"], 1, "4 KB = 2^12 bytes."),
("On a TLB miss with a valid PTE, what happens?", ["Page fault", "Page-table walk, fill TLB, retry", "Process is killed"], 1, "A miss is not a fault; the walk finds the PTE."),
("Which policy can show Belady's anomaly?", ["LRU", "OPT", "FIFO"], 2, "FIFO is not a stack algorithm."),
("Reference string 1 2 3 1 4 1 with 3 frames under LRU. How many faults?", ["4", "5", "6"], 0, "Faults on 1, 2, 3, 4 (4 evicts 2); the 1s hit."),
("Threads in one process share all of these EXCEPT…", ["Heap", "Open files", "Stack"], 2, "Each thread has its own stack."),
("Best lock for a critical section of a few instructions on a multi-core CPU?", ["Spinlock", "Mutex that sleeps", "Semaphore set to 10"], 0, "Spinning is cheaper than two context switches for tiny waits."),
("Why is `wait()` on a condition variable called inside a while loop?", ["For speed", "Re-check after spurious wake-ups or stolen items", "Python requires it"], 1, "The condition may no longer hold when you wake up."),
("Producer does `wait(mutex)` then `wait(empty)`. What can happen?", ["Nothing, it's fine", "Deadlock when the buffer is full", "Items are lost"], 1, "It sleeps holding the mutex; consumers can't take items."),
("Lock ordering prevents deadlock by breaking which condition?", ["Mutual exclusion", "No preemption", "Circular wait"], 2, "A fixed order makes a cycle impossible."),
("Why can one thread with epoll serve 10,000 idle connections?", ["epoll runs them in parallel", "It only handles sockets that are ready, never blocking", "The GIL is released"], 1, "Non-blocking sockets + readiness notification."),
]

HANDS = [
("Mini shell", "Write a Python shell loop: read a command, fork, exec it in the child, wait in the parent. Add `>` output redirection in the child before exec.", "60 min"),
("Scheduler simulator", "Given (name, arrival, burst) jobs, print the Gantt order, average waiting and turnaround for FCFS, SJF, SRTF and RR(q). Check it against the diagram in section 3.", "75 min"),
("Page replacement simulator", "FIFO, LRU and OPT fault counts for a reference string; find a string where FIFO shows Belady's anomaly (3 vs 4 frames).", "45 min"),
("Race + fix", "4 threads increment a counter 1M times without and with a lock; print both results and time them.", "20 min"),
("Bounded buffer", "Build BoundedQueue with Condition (section 8) and again with Semaphores; run 3 producers and 3 consumers; assert no item is lost.", "45 min"),
("Deadlock lab", "Reproduce the A/B transfer deadlock with two threads, then fix it with lock ordering and with trylock + back-off.", "30 min"),
("Echo server two ways", "Thread-per-connection echo server vs selectors event-loop server; load both with 500 concurrent clients and compare memory.", "60 min"),
]

READ = [
("OSTEP (free book), home page", "https://pages.cs.wisc.edu/~remzi/OSTEP/", "all", "The main reading for this topic"),
("OSTEP: Process API", "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-api.pdf", "1", "fork / exec / wait"),
("OSTEP: Limited direct execution", "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf", "2", "Whole chapter"),
("OSTEP: Scheduling intro + MLFQ", "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf", "3", "Plus the MLFQ chapter after it"),
("OSTEP: Paging + TLBs", "https://pages.cs.wisc.edu/~remzi/OSTEP/vm-paging.pdf", "4", "Then vm-tlbs and vm-smalltables"),
("OSTEP: Swapping policies", "https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf", "5", "Whole chapter"),
("OSTEP: Locks", "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-locks.pdf", "7", "Whole chapter"),
("OSTEP: Condition variables + semaphores", "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-cv.pdf", "8", "Then threads-sema"),
("OSTEP: Concurrency bugs", "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf", "9", "Deadlock part"),
("OSTEP: Event-based concurrency", "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-events.pdf", "10", "Whole chapter"),
("Python selectors module", "https://docs.python.org/3/library/selectors.html", "10", "Example section"),
]

TOPIC = {"id": "C2", "title": "Operating systems", "sec": "C2", "map": "map", "quizItem": "cC2-12",
         "intro": "About 15 h. The OS does three jobs: share the CPU, virtualise memory, and coordinate concurrent threads. Read a section, trace the diagram by hand, answer the questions out loud. Pass mark: 12/15.",
         "handsIntro": "Do these in an <code>c2-os</code> folder (Python is fine; fork needs Linux/macOS or WSL). Push it and explain each result in the README.",
         "extra": "OSTEP is free and is the single best OS book for interviews. Galvin is optional for college exams."}
