"""MODULE 3: Belady's anomaly and page faults vs number of frames.

Owner: Member 3 (Jason Kwaku Sarfo, index no. TODO)
"""
import random
from typing import Dict, List, Tuple

from .replacement import ALGORITHMS


def faults_vs_frames(refs: List[int], max_frames: int) -> Dict[str, List[int]]:
    """For each algorithm return [faults at 1 frame, 2 frames, ... max_frames]."""
    return {name: [fn(refs, n).faults for n in range(1, max_frames + 1)]
            for name, fn in ALGORITHMS.items()}


def find_anomalies(faults: List[int]) -> List[Tuple[int, int, int, int]]:
    """Return (frames_a, faults_a, frames_b, faults_b) wherever MORE frames
    gave MORE faults. faults[i] is the count for i+1 frames."""
    return [(i + 1, faults[i], i + 2, faults[i + 1])
            for i in range(len(faults) - 1) if faults[i + 1] > faults[i]]


def anomaly_report(refs: List[int], max_frames: int) -> Dict[str, list]:
    table = faults_vs_frames(refs, max_frames)
    return {name: find_anomalies(vals) for name, vals in table.items()}


def random_reference_string(length: int, pages: int, seed: int) -> List[int]:
    """Repeatable random reference string over pages 1..pages."""
    rng = random.Random(seed)
    return [rng.randint(1, pages) for _ in range(length)]


def search_anomalies(algorithm: str, trials: int = 2000, length: int = 40,
                     pages: int = 10, max_frames: int = 10, seed: int = 1):
    """Try `trials` random strings; return those where `algorithm` shows
    Belady's anomaly, as (string, [(fa, ca, fb, cb), ...])."""
    fn = ALGORITHMS[algorithm]
    found = []
    for i in range(trials):
        refs = random_reference_string(length, pages, seed + i)
        vals = [fn(refs, n).faults for n in range(1, max_frames + 1)]
        bad = find_anomalies(vals)
        if bad:
            found.append((refs, bad))
    return found
