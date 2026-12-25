"""Unit tests: each checks an answer worked by hand in class.
Run with:  python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vmsim import belady, loader, paging, replacement  # noqa: E402

CLASSIC = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
BELADY = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]


class TestModule1Paging(unittest.TestCase):          # Member 1
    def test_split_address(self):
        # 4660 = 18 * 256 + 52
        self.assertEqual(paging.split_address(4660, 256), (18, 52))

    def test_tlb_hit_and_fault_counts(self):
        sim = paging.PagingSimulator(page_size=256, frames=2, tlb_size=2)
        res = sim.run([0, 10, 300, 20])   # pages 0, 0, 1, 0
        self.assertEqual(res.page_faults, 2)
        self.assertEqual(res.tlb_hits, 2)
        self.assertEqual(res.tlb_misses, 2)

    def test_physical_address(self):
        sim = paging.PagingSimulator(256, 4, 2)
        s = sim.translate(300)            # page 1 -> first free frame 0
        self.assertEqual((s.frame, s.paddr), (0, 44))

    def test_eviction_clears_tlb(self):
        sim = paging.PagingSimulator(256, 1, 4)
        sim.translate(0)                  # page 0
        sim.translate(256)                # page 1 evicts page 0
        self.assertNotIn(0, sim.tlb)


class TestModule2Replacement(unittest.TestCase):     # Member 2
    def test_fifo_classic(self):
        self.assertEqual(replacement.fifo(CLASSIC, 3).faults, 15)

    def test_lru_classic(self):
        self.assertEqual(replacement.lru(CLASSIC, 3).faults, 12)

    def test_optimal_classic(self):
        self.assertEqual(replacement.optimal(CLASSIC, 3).faults, 9)

    def test_clock_second_chance(self):
        r = replacement.clock([1, 2, 1, 3], 2)
        self.assertEqual(r.faults, 3)
        self.assertEqual(r.steps[-1].frames, [3, 2])
        self.assertEqual(r.steps[-1].evicted, 1)


class TestModule3Belady(unittest.TestCase):          # Member 3
    def test_fifo_belady_anomaly(self):
        self.assertEqual(replacement.fifo(BELADY, 3).faults, 9)
        self.assertEqual(replacement.fifo(BELADY, 4).faults, 10)
        self.assertEqual(belady.find_anomalies(
            belady.faults_vs_frames(BELADY, 5)["FIFO"]), [(3, 9, 4, 10)])

    def test_lru_and_optimal_never_anomalous(self):
        rep = belady.anomaly_report(BELADY, 6)
        self.assertEqual(rep["LRU"], [])
        self.assertEqual(rep["Optimal"], [])


class TestSharedLoader(unittest.TestCase):
    def test_json_and_csv_load(self):
        base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
        w = loader.load_workload(os.path.join(base, "classic.json"))
        self.assertEqual(w.reference_string, CLASSIC)
        c = loader.load_workload(os.path.join(base, "workload.csv"))
        self.assertEqual(c.addresses[0], 4660)

    def test_bad_page_size_rejected(self):
        with self.assertRaises(ValueError):
            loader.validate(loader.Workload(name="x", page_size=100))


if __name__ == "__main__":
    unittest.main()


class TestExtensions(unittest.TestCase):
    def test_lfu_hand_worked(self):                  # Member 2
        r = replacement.lfu([1, 1, 2, 3], 2)
        self.assertEqual(r.faults, 3)
        self.assertEqual(r.steps[-1].frames, [1, 3])   # page 2 (count 1) evicted

    def test_random_is_repeatable(self):             # Member 2
        a = replacement.random_replace(CLASSIC, 3, seed=7).faults
        b = replacement.random_replace(CLASSIC, 3, seed=7).faults
        self.assertEqual(a, b)
        self.assertGreaterEqual(a, replacement.optimal(CLASSIC, 3).faults)

    def test_fifo_tlb_policy_differs(self):          # Member 1
        # pages 0,1,0,2 with a 2-entry TLB: LRU keeps 0, FIFO drops it
        addrs = [0, 256, 0, 512, 0]
        lru_hits = paging.PagingSimulator(256, 4, 2, "LRU").run(addrs).tlb_hits
        fifo_hits = paging.PagingSimulator(256, 4, 2, "FIFO").run(addrs).tlb_hits
        self.assertEqual((lru_hits, fifo_hits), (2, 1))

    def test_tlb_sweep_monotonic_for_repeats(self):  # Member 1
        sweep = paging.tlb_sweep([0, 256, 0, 256, 0, 256], 256, 4, [0, 1, 2])
        self.assertEqual(sweep[0], 0.0)
        self.assertGreater(sweep[2], sweep[1])

    def test_random_search_is_repeatable(self):      # Member 3
        a = belady.random_reference_string(10, 5, seed=3)
        self.assertEqual(a, belady.random_reference_string(10, 5, seed=3))

    def test_search_finds_fifo_but_not_lru(self):    # Member 3
        self.assertGreater(len(belady.search_anomalies("FIFO")), 0)
        self.assertEqual(len(belady.search_anomalies("LRU")), 0)
