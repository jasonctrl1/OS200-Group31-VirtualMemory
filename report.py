"""Shared work: text tables and comparison output.

Owner: SHARED (Member 2 leads)
"""
from typing import Dict, List

from .replacement import ReplacementResult


def comparison_table(results: Dict[str, ReplacementResult]) -> str:
    rows = [("Algorithm", "Faults", "Hits", "Fault rate")]
    for name, r in results.items():
        rows.append((name, str(r.faults), str(r.hits), f"{r.fault_rate:.1%}"))
    best = min(r.faults for r in results.values())
    widths = [max(len(row[i]) for row in rows) for i in range(4)]
    lines = []
    for i, row in enumerate(rows):
        line = "  ".join(c.ljust(widths[j]) for j, c in enumerate(row))
        if i > 0 and int(row[1]) == best:
            line += "   <- fewest faults"
        lines.append(line)
        if i == 0:
            lines.append("  ".join("-" * w for w in widths))
    return "\n".join(lines)


def frame_table(result: ReplacementResult) -> str:
    """Step-by-step frame table: one row per reference."""
    n = len(result.steps[0].frames) if result.steps else 0
    head = f"{'Ref':>4} | " + " ".join(f"F{i+1:<3}" for i in range(n)) + "| Result"
    out = [f"== {result.name} ==", head, "-" * len(head)]
    for s in result.steps:
        cells = " ".join(f"{('-' if p is None else p):<4}" for p in s.frames)
        res = "FAULT" + (f" (evict {s.evicted})" if s.evicted is not None else "") \
            if s.fault else "hit"
        out.append(f"{s.ref:>4} | {cells}| {res}")
    out.append(f"Total faults: {result.faults}")
    return "\n".join(out)


def translation_table(steps) -> str:
    head = f"{'VAddr':>8} {'Page':>5} {'Off':>5} {'TLB':>5} {'Fault':>6} {'Frame':>6} {'PAddr':>8}"
    out = [head, "-" * len(head)]
    for s in steps:
        out.append(f"{s.vaddr:>8} {s.page:>5} {s.offset:>5} "
                   f"{'hit' if s.tlb_hit else 'miss':>5} "
                   f"{'YES' if s.page_fault else 'no':>6} {s.frame:>6} {s.paddr:>8}")
    return "\n".join(out)


def belady_table(table: Dict[str, List[int]]) -> str:
    max_f = len(next(iter(table.values())))
    head = f"{'Frames':<8}" + "".join(f"{n:>5}" for n in range(1, max_f + 1))
    out = [head, "-" * len(head)]
    for name, vals in table.items():
        out.append(f"{name:<8}" + "".join(f"{v:>5}" for v in vals))
    return "\n".join(out)
