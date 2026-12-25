
# OS200-Group31-VirtualMemory

Virtual memory simulator for OS200, Group 31.

## Install
```
python3 -m venv .venv
source .venv/bin/activate
pip install matplotlib pytest
```

## Run
```
python3 src/belady.py
python3 src/chart.py
```

## Test
```
python3 -m pytest
```

## Who built what
- Module 1 (paging and TLB): Jacob Neizer Taylor
- Module 2 (page replacement): Isabella Aziati
- Module 3 (Belady's anomaly, faults vs frames): Sarfo Kwaku Jason

# OS200 Group 31: Virtual Memory Simulator

Valley View University, Operating Systems, Fall 2026 (Option 3).

## Who built what

| Module | Topic | File | Owner (name, index no., GitHub) |
| --- | --- | --- | --- |
| 1 | Paging address translation with a TLB | `vmsim/paging.py` | Jacob Neizer Taylor, 225SC02000273 |
| 2 | Page replacement: FIFO, LRU, Optimal, Clock, LFU, Random | `vmsim/replacement.py` | Aziati Isabella Amoakoa 225CS02000152 isabellaaziati9-ui|
| 3 | Belady's anomaly and faults vs frames | `vmsim/belady.py` | Jason Kwaku Sarfo, 225CS02000150|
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

Claude AI was used

