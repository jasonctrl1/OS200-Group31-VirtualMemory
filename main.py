"""OS200 Virtual Memory Simulator: command-line entry point.

Examples:
    python main.py data/classic.json
    python main.py data/belady.json --frames 4 --save-charts
    python main.py data/classic.json --gui
"""
import argparse
import os
import sys

from vmsim import belady, report
from vmsim.loader import load_workload
from vmsim.paging import PagingSimulator
from vmsim.replacement import run_all


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Virtual memory simulator")
    ap.add_argument("input", help="JSON or CSV input file")
    ap.add_argument("--frames", type=int, help="override number of frames")
    ap.add_argument("--tlb", type=int, help="override TLB size")
    ap.add_argument("--page-size", type=int, help="override page size (power of 2)")
    ap.add_argument("--max-frames", type=int, default=7, help="range for faults-vs-frames")
    ap.add_argument("--tlb-policy", choices=["LRU", "FIFO"], default="LRU",
                    help="TLB replacement policy")
    ap.add_argument("--export-csv", metavar="FILE", help="save the translation trace as CSV")
    ap.add_argument("--tlb-sweep", action="store_true", help="hit ratio vs TLB size")
    ap.add_argument("--search-belady", type=int, metavar="N",
                    help="search N random strings for Belady's anomaly (FIFO, Clock, LFU, LRU)")
    ap.add_argument("--save-charts", action="store_true", help="save PNG charts to output/")
    ap.add_argument("--gui", action="store_true", help="open the Tkinter display")
    args = ap.parse_args(argv)

    try:
        w = load_workload(args.input)
        if args.frames: w.frames = args.frames
        if args.tlb is not None: w.tlb_size = args.tlb
        if args.page_size:
            w.page_size = args.page_size
            if w.addresses:
                w.reference_string = [a // w.page_size for a in w.addresses]
    except (OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if args.gui:
        from vmsim.gui import launch
        launch(args.input)
        return 0

    print(f"Input: {w.name} | page size {w.page_size} | frames {w.frames} | TLB {w.tlb_size}\n")

    if w.addresses:
        print("MODULE 1: Address translation with TLB")
        res = PagingSimulator(w.page_size, w.frames, w.tlb_size,
                                args.tlb_policy).run(w.addresses)
        print(report.translation_table(res.steps))
        print(f"\nTLB hits {res.tlb_hits} | misses {res.tlb_misses} | "
              f"hit ratio {res.tlb_hit_ratio:.1%} | page faults {res.page_faults} | "
              f"EAT {res.effective_access_time():.1f} ns\n")
        if args.export_csv:
            from vmsim.paging import export_csv
            export_csv(res.steps, args.export_csv)
            print(f"Trace saved to {args.export_csv}\n")
        if args.tlb_sweep:
            from vmsim.paging import tlb_sweep
            sweep = tlb_sweep(w.addresses, w.page_size, w.frames,
                              list(range(0, 9)), args.tlb_policy)
            print("TLB size -> hit ratio")
            for size, ratio in sweep.items():
                print(f"  {size:>2} -> {ratio:.1%}")
            print()

    if not w.reference_string:
        print("No reference string or addresses to simulate.")
        return 0

    print("MODULE 2: Page replacement")
    results = run_all(w.reference_string, w.frames)
    for r in results.values():
        print(report.frame_table(r), "\n")
    print("COMPARISON")
    print(report.comparison_table(results), "\n")

    print("MODULE 3: Faults vs frames")
    table = belady.faults_vs_frames(w.reference_string, args.max_frames)
    print(report.belady_table(table))
    for name, found in belady.anomaly_report(w.reference_string, args.max_frames).items():
        for fa, ca, fb, cb in found:
            print(f"  Belady's anomaly in {name}: {fa} frames -> {ca} faults, "
                  f"{fb} frames -> {cb} faults")

    if args.search_belady:
        print(f"\nRandom search ({args.search_belady} strings, length 40, 10 pages):")
        for algo in ("FIFO", "Clock", "LFU", "LRU"):
            hits = belady.search_anomalies(algo, args.search_belady)
            print(f"  {algo:<6} anomalies found in {len(hits)} strings")
            if hits:
                refs, bad = hits[0]
                print(f"         e.g. {refs} -> {bad[0]}")

    if args.save_charts:
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib.figure import Figure
        from vmsim import charts
        os.makedirs("output", exist_ok=True)
        jobs = [("comparison", lambda f: charts.faults_bar(f, results)),
                ("faults_vs_frames", lambda f: charts.faults_vs_frames_plot(f, table))]
        for name, r in results.items():
            jobs.append((f"frames_{name.lower()}", lambda f, r=r: charts.frame_grid(f, r)))
        for fname, draw in jobs:
            fig = Figure(figsize=(9, 4))
            draw(fig)
            fig.savefig(f"output/{w.name}_{fname}.png", dpi=120, bbox_inches="tight")
        print(f"\nCharts saved in output/ ({len(jobs)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
