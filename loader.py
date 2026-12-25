"""Shared work: input loading (JSON or CSV).

Owner: SHARED (Member 1 starts it, all review)

JSON format:
    {"name": "...", "page_size": 256, "frames": 3, "tlb_size": 2,
     "addresses": [..],            # virtual addresses (Module 1)
     "reference_string": [..]}     # page numbers (Modules 2 and 3)

CSV format: a header row with a column called "address" and/or "page".
Frames, page size and TLB size then come from the command line / GUI.
If only addresses are given, the reference string is derived from them.
"""
import csv
import json
import os
from dataclasses import dataclass, field
from typing import List


@dataclass
class Workload:
    name: str
    page_size: int = 256
    frames: int = 3
    tlb_size: int = 2
    addresses: List[int] = field(default_factory=list)
    reference_string: List[int] = field(default_factory=list)


def _to_int(value) -> int:
    """Accept 4660, '4660' or '0x1234'."""
    if isinstance(value, int):
        return value
    return int(str(value).strip(), 0)


def load_workload(path: str) -> Workload:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Input file not found: {path}")
    name = os.path.splitext(os.path.basename(path))[0]
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        w = Workload(
            name=raw.get("name", name),
            page_size=int(raw.get("page_size", 256)),
            frames=int(raw.get("frames", 3)),
            tlb_size=int(raw.get("tlb_size", 2)),
            addresses=[_to_int(a) for a in raw.get("addresses", [])],
            reference_string=[_to_int(p) for p in raw.get("reference_string", [])],
        )
    elif ext == ".csv":
        w = Workload(name=name)
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("address", "").strip():
                    w.addresses.append(_to_int(row["address"]))
                if row.get("page", "").strip():
                    w.reference_string.append(_to_int(row["page"]))
    else:
        raise ValueError("Input must be a .json or .csv file")

    if not w.reference_string and w.addresses:
        w.reference_string = [a // w.page_size for a in w.addresses]
    validate(w)
    return w


def validate(w: Workload) -> None:
    if w.page_size <= 0 or (w.page_size & (w.page_size - 1)) != 0:
        raise ValueError("page_size must be a positive power of two")
    if w.frames < 1:
        raise ValueError("frames must be at least 1")
    if w.tlb_size < 0:
        raise ValueError("tlb_size cannot be negative")
    if any(a < 0 for a in w.addresses) or any(p < 0 for p in w.reference_string):
        raise ValueError("addresses and page numbers must be non-negative")
