"""MODULE 1: Paging address translation with a TLB.

Owner: Member 1 (Jacob Neizer Taylor, index no. TODO)

A virtual address is split into (page number, offset) using the page size.
The TLB is checked first; on a TLB miss the page table is consulted; if the
page is not in memory there is a page fault and the page is loaded into a
free frame (or the least recently used page is evicted).
"""
from collections import OrderedDict
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class TranslationStep:
    vaddr: int
    page: int
    offset: int
    tlb_hit: bool
    page_fault: bool
    frame: int
    paddr: int
    evicted_page: Optional[int]


@dataclass
class PagingResult:
    steps: List[TranslationStep]
    tlb_hits: int
    tlb_misses: int
    page_faults: int

    @property
    def tlb_hit_ratio(self) -> float:
        total = self.tlb_hits + self.tlb_misses
        return self.tlb_hits / total if total else 0.0

    def effective_access_time(self, tlb_ns: float = 10, mem_ns: float = 100) -> float:
        """EAT in ns, ignoring page-fault service time.
        hit:  tlb + mem      miss: tlb + 2*mem (page table + data)."""
        h = self.tlb_hit_ratio
        return h * (tlb_ns + mem_ns) + (1 - h) * (tlb_ns + 2 * mem_ns)


def split_address(vaddr: int, page_size: int):
    """Return (page_number, offset)."""
    return vaddr // page_size, vaddr % page_size


class PagingSimulator:
    def __init__(self, page_size: int, frames: int, tlb_size: int,
                 tlb_policy: str = "LRU"):
        if tlb_policy not in ("LRU", "FIFO"):
            raise ValueError("tlb_policy must be 'LRU' or 'FIFO'")
        self.tlb_policy = tlb_policy
        self.page_size = page_size
        self.num_frames = frames
        self.tlb_size = tlb_size
        self.page_table: Dict[int, int] = {}          # page -> frame
        self.tlb: "OrderedDict[int, int]" = OrderedDict()  # LRU order, oldest first
        self.memory_lru: "OrderedDict[int, None]" = OrderedDict()  # pages in RAM, LRU
        self.free_frames = list(range(frames))

    def _tlb_insert(self, page: int, frame: int) -> None:
        if self.tlb_size == 0:
            return
        if page in self.tlb:
            if self.tlb_policy == "LRU":
                self.tlb.move_to_end(page)
        elif len(self.tlb) >= self.tlb_size:
            self.tlb.popitem(last=False)
        self.tlb[page] = frame

    def translate(self, vaddr: int) -> TranslationStep:
        page, offset = split_address(vaddr, self.page_size)
        tlb_hit = page in self.tlb
        fault = False
        evicted = None

        if tlb_hit:
            frame = self.tlb[page]
            if self.tlb_policy == "LRU":
                self.tlb.move_to_end(page)
        elif page in self.page_table:
            frame = self.page_table[page]
        else:
            fault = True
            if self.free_frames:
                frame = self.free_frames.pop(0)
            else:
                evicted, _ = self.memory_lru.popitem(last=False)
                frame = self.page_table.pop(evicted)
                self.tlb.pop(evicted, None)      # keep TLB consistent
            self.page_table[page] = frame

        if page in self.memory_lru:
            self.memory_lru.move_to_end(page)
        else:
            self.memory_lru[page] = None
        if not tlb_hit:
            self._tlb_insert(page, frame)

        return TranslationStep(vaddr, page, offset, tlb_hit, fault, frame,
                               frame * self.page_size + offset, evicted)

    def run(self, addresses: List[int]) -> PagingResult:
        steps = [self.translate(a) for a in addresses]
        hits = sum(s.tlb_hit for s in steps)
        return PagingResult(steps, hits, len(steps) - hits,
                            sum(s.page_fault for s in steps))


def tlb_sweep(addresses: List[int], page_size: int, frames: int,
              sizes: List[int], tlb_policy: str = "LRU") -> Dict[int, float]:
    """TLB hit ratio for each TLB size in `sizes`."""
    return {s: PagingSimulator(page_size, frames, s, tlb_policy)
            .run(addresses).tlb_hit_ratio for s in sizes}


def export_csv(steps: List[TranslationStep], path: str) -> None:
    """Write the per-address trace to a CSV file."""
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["vaddr", "page", "offset", "tlb_hit", "page_fault",
                    "frame", "paddr", "evicted_page"])
        for s in steps:
            w.writerow([s.vaddr, s.page, s.offset, int(s.tlb_hit),
                        int(s.page_fault), s.frame, s.paddr,
                        "" if s.evicted_page is None else s.evicted_page])
