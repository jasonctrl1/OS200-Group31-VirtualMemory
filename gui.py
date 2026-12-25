"""Shared work: Tkinter + matplotlib display with live parameter changes.

Owner: SHARED (Member 3 leads)
Change frames / TLB size / page size, press Run, and every tab updates.
"""
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from . import belady, charts, report
from .loader import load_workload
from .paging import PagingSimulator
from .replacement import run_all


class App(tk.Tk):
    def __init__(self, path=None):
        super().__init__()
        self.title("OS200 Virtual Memory Simulator")
        self.geometry("1000x700")
        self.workload = None

        top = ttk.Frame(self)
        top.pack(fill="x", padx=8, pady=6)
        ttk.Button(top, text="Open input file...", command=self.choose).pack(side="left")
        self.file_label = ttk.Label(top, text="(no file)")
        self.file_label.pack(side="left", padx=8)

        params = ttk.Frame(self)
        params.pack(fill="x", padx=8)
        self.frames_var = tk.IntVar(value=3)
        self.tlb_var = tk.IntVar(value=2)
        self.page_var = tk.IntVar(value=256)
        self.max_var = tk.IntVar(value=7)
        for label, var, lo, hi in [("Frames", self.frames_var, 1, 20),
                                   ("TLB size", self.tlb_var, 0, 16),
                                   ("Page size", self.page_var, 16, 4096),
                                   ("Max frames (chart)", self.max_var, 2, 20)]:
            ttk.Label(params, text=label).pack(side="left", padx=(8, 2))
            ttk.Spinbox(params, from_=lo, to=hi, width=6, textvariable=var).pack(side="left")
        ttk.Button(params, text="Run", command=self.run).pack(side="left", padx=12)

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=8, pady=8)
        self.text_tabs = {}
        for name in ("Translation + TLB", "Frame tables", "Comparison", "Belady"):
            frame = ttk.Frame(self.tabs)
            self.tabs.add(frame, text=name)
            self.text_tabs[name] = frame
        self.out_text = {}
        for name in ("Translation + TLB", "Frame tables", "Comparison"):
            t = tk.Text(self.text_tabs[name], font=("Courier", 10), wrap="none")
            t.pack(fill="both", expand=True)
            self.out_text[name] = t
        self.charts = {}
        for name in ("Comparison", "Belady"):
            fig = Figure(figsize=(5, 3))
            canvas = FigureCanvasTkAgg(fig, master=self.text_tabs[name])
            canvas.get_tk_widget().pack(side="bottom", fill="both", expand=True)
            self.charts[name] = (fig, canvas)

        if path:
            self.load(path)

    def choose(self):
        p = filedialog.askopenfilename(filetypes=[("Input", "*.json *.csv")])
        if p:
            self.load(p)

    def load(self, path):
        try:
            self.workload = load_workload(path)
        except Exception as e:
            messagebox.showerror("Cannot load input", str(e))
            return
        w = self.workload
        self.frames_var.set(w.frames)
        self.tlb_var.set(w.tlb_size)
        self.page_var.set(w.page_size)
        self.file_label.config(text=os.path.basename(path))
        self.run()

    def _show(self, tab, content):
        t = self.out_text[tab]
        t.delete("1.0", "end")
        t.insert("1.0", content)

    def run(self):
        if not self.workload:
            messagebox.showinfo("No input", "Open an input file first.")
            return
        try:
            frames, tlb = self.frames_var.get(), self.tlb_var.get()
            page = self.page_var.get()
            w = self.workload
            refs = [a // page for a in w.addresses] if w.addresses else w.reference_string

            if w.addresses:
                res = PagingSimulator(page, frames, tlb).run(w.addresses)
                summary = (f"\nTLB hits {res.tlb_hits}, misses {res.tlb_misses}, "
                           f"hit ratio {res.tlb_hit_ratio:.1%}, page faults {res.page_faults}, "
                           f"EAT {res.effective_access_time():.1f} ns")
                self._show("Translation + TLB", report.translation_table(res.steps) + summary)
            else:
                self._show("Translation + TLB", "This input has no addresses (reference string only).")

            results = run_all(refs, frames)
            self._show("Frame tables", "\n\n".join(report.frame_table(r) for r in results.values()))
            self._show("Comparison", report.comparison_table(results))

            fig, canvas = self.charts["Comparison"]
            fig.clear(); charts.faults_bar(fig, results); canvas.draw()

            table = belady.faults_vs_frames(refs, self.max_var.get())
            fig, canvas = self.charts["Belady"]
            fig.clear(); charts.faults_vs_frames_plot(fig, table); canvas.draw()
        except (tk.TclError, ValueError) as e:
            messagebox.showerror("Bad parameter", str(e))


def launch(path=None):
    App(path).mainloop()
