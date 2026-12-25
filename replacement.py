"""MODULE 2: Page replacement: FIFO, LRU, Optimal, Clock.

Owner: Member 2 (TODO: put your name and index number here)

Every algorithm takes a reference string and a number of frames and returns
a ReplacementResult with a step-by-step frame table.
"""
import random
from collections import deque
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional


@dataclass
class Step:
    ref: int
    frames: List[Optional[int]]   # snapshot after this reference
    fault: bool
    evicted: Optional[int]


@dataclass
class ReplacementResult:
    name: str
    steps: List[Step]

    @property
    def faults(self) -> int:
        return sum(s.fault for s in self.steps)

    @property
    def hits(self) -> int:
        return len(self.steps) - self.faults

    @property
    def fault_rate(self) -> float:
        return self.faults / len(self.steps) if self.steps else 0.0


def fifo(refs: List[int], n: int) -> ReplacementResult:
    mem: List[int] = []
    queue = deque()
    steps = []
    for r in refs:
        fault, evicted = False, None
        if r not in mem:
            fault = True
            if len(mem) == n:
                evicted = queue.popleft()
                mem[mem.index(evicted)] = r
            else:
                mem.append(r)
            queue.append(r)
        steps.append(Step(r, mem + [None] * (n - len(mem)), fault, evicted))
    return ReplacementResult("FIFO", steps)


def lru(refs: List[int], n: int) -> ReplacementResult:
    mem: List[int] = []
    last_used: Dict[int, int] = {}
    steps = []
    for t, r in enumerate(refs):
        fault, evicted = False, None
        if r not in mem:
            fault = True
            if len(mem) == n:
                evicted = min(mem, key=lambda p: last_used[p])
                mem[mem.index(evicted)] = r
            else:
                mem.append(r)
        last_used[r] = t
        steps.append(Step(r, mem + [None] * (n - len(mem)), fault, evicted))
    return ReplacementResult("LRU", steps)


def optimal(refs: List[int], n: int) -> ReplacementResult:
    mem: List[int] = []
    steps = []
    for t, r in enumerate(refs):
        fault, evicted = False, None
        if r not in mem:
            fault = True
            if len(mem) == n:
                future = refs[t + 1:]

                def next_use(p):
                    return future.index(p) if p in future else float("inf")

                evicted = max(mem, key=next_use)   # never used again -> inf
                mem[mem.index(evicted)] = r
            else:
                mem.append(r)
        steps.append(Step(r, mem + [None] * (n - len(mem)), fault, evicted))
    return ReplacementResult("Optimal", steps)


def clock(refs: List[int], n: int) -> ReplacementResult:
    """Second-chance / Clock. Slots are fixed; the hand sweeps them."""
    slots: List[Optional[int]] = [None] * n
    ref_bit = [0] * n
    hand = 0
    steps = []
    for r in refs:
        fault, evicted = False, None
        if r in slots:
            ref_bit[slots.index(r)] = 1
        else:
            fault = True
            while True:
                if slots[hand] is None or ref_bit[hand] == 0:
                    evicted = slots[hand]
                    slots[hand] = r
                    ref_bit[hand] = 1
                    hand = (hand + 1) % n
                    break
                ref_bit[hand] = 0          # second chance
                hand = (hand + 1) % n
        steps.append(Step(r, list(slots), fault, evicted))
    return ReplacementResult("Clock", steps)


def lfu(refs: List[int], n: int) -> ReplacementResult:
    """Least Frequently Used. The count restarts when a page is loaded;
    ties are broken by oldest load time (FIFO)."""
    mem: List[int] = []
    count: Dict[int, int] = {}
    loaded_at: Dict[int, int] = {}
    steps = []
    for t, r in enumerate(refs):
        fault, evicted = False, None
        if r in mem:
            count[r] += 1
        else:
            fault = True
            if len(mem) == n:
                evicted = min(mem, key=lambda p: (count[p], loaded_at[p]))
                mem[mem.index(evicted)] = r
            else:
                mem.append(r)
            count[r] = 1
            loaded_at[r] = t
        steps.append(Step(r, mem + [None] * (n - len(mem)), fault, evicted))
    return ReplacementResult("LFU", steps)


def random_replace(refs: List[int], n: int, seed: int = 42) -> ReplacementResult:
    """Evict a random page. The seed is fixed so results are repeatable."""
    rng = random.Random(seed)
    mem: List[int] = []
    steps = []
    for r in refs:
        fault, evicted = False, None
        if r not in mem:
            fault = True
            if len(mem) == n:
                evicted = rng.choice(mem)
                mem[mem.index(evicted)] = r
            else:
                mem.append(r)
        steps.append(Step(r, mem + [None] * (n - len(mem)), fault, evicted))
    return ReplacementResult("Random", steps)


ALGORITHMS: Dict[str, Callable[[List[int], int], ReplacementResult]] = {
    "FIFO": fifo, "LRU": lru, "Optimal": optimal, "Clock": clock,
    "LFU": lfu, "Random": random_replace,
}


def run_all(refs: List[int], n: int) -> Dict[str, ReplacementResult]:
    return {name: fn(refs, n) for name, fn in ALGORITHMS.items()}
