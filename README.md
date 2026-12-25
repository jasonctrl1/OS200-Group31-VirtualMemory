# OS200 Group 31: Virtual Memory Simulator

Valley View University, Operating Systems, Fall 2026 (Option 3).

## Who built what

| Module | Topic | File | Owner (name, index no., GitHub) |
| --- | --- | --- | --- |
| 1 | Paging address translation with a TLB | `vmsim/paging.py` | Jacob Neizer Taylor, TODO index no. |
| 2 | Page replacement: FIFO, LRU, Optimal, Clock, LFU, Random | `vmsim/replacement.py` | TODO |
| 3 | Belady's anomaly and faults vs frames | `vmsim/belady.py` | Jason Kwaku Sarfo, TODO index no. |
| Shared | Loader, tables, charts, GUI, README | `loader.py`, `report.py`, `charts.py`, `gui.py` | see commit history |

## Install

Python 3.10+ and matplotlib. Tkinter ships with most Python installs
(on Ubuntu: `sudo apt install python3-tk`).

    pip install matplotlib

## Run

    python main.py data/classic.json                 # text output for all modules
    python main.py data/belady.json --frames 4       # change parameters
    python main.py data/classic.json --save-charts   # PNG charts into output/
    python main.py data/classic.json --gui           # Tkinter display, live parameters

Extra flags: `--tlb-policy FIFO`, `--tlb-sweep` (hit ratio vs TLB size),
`--export-csv FILE` (translation trace), `--search-belady N` (random search for the anomaly).

Options: `--frames N`, `--tlb N`, `--page-size N`, `--max-frames N`.
In the GUI, change Frames, TLB size or Page size and press Run to rerun everything.

## Input files (`data/`)

| File | Purpose |
| --- | --- |
| `classic.json` | Textbook reference string (3 frames: FIFO 15, LRU 12, Optimal 9) plus addresses |
| `belady.json` | String that triggers Belady's anomaly under FIFO (3 frames: 9, 4 frames: 10) |
| `edge_case.json` | 1 frame, TLB size 0, repeated addresses, page boundaries (127/128, 255/256) |
| `locality.json` | Address trace with repeated pages, so the TLB hit ratio is meaningful |
| `workload.csv` | CSV format example (`address,page` columns) |

## Test

    python -m unittest discover -s tests -v

Each module has tests that check hand-worked answers from class.

## AI usage

TODO: describe how AI tools were used (required by the assignment) and confirm
every member can explain all of the code.
