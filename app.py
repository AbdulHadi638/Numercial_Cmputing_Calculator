"""
app.py - main window of the Numerical Calculator (Tkinter).

Run this file (F5 in Spyder, or  python app.py).  Choose a method on the left,
type the inputs, press Run.  The window shows the result, the iteration table
and a graph.

Architecture
    app.py              this window: builds the form, calls the method, shows output
    method_registry.py  which methods exist and which inputs each one needs
    methods/*.py        one file per numerical method (the actual algorithms)
    plots.py            draws the graph for a result
    comparisons.py      runs several methods on the same problem
"""

import csv
import importlib
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use("TkAgg")
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

import plots
from method_info import INFO
from method_registry import METHODS, TOPICS
from methods.common import parse_expression

MONO = ("Courier New", 10)
HELP_TEXT = """HOW TO TYPE INPUTS

Functions      x^3 - 2x - 5      exp(-x^2)      ln(x) + x      3sin(x)cos(x)
               ^ or ** for powers; 2x means 2*x
               available: sin cos tan asin acos atan sinh cosh tanh
                          exp sqrt abs ln log log10 log2 pi e
Numbers        2.5     1e-4     pi/2     sqrt(2)
Vectors/data   1 2 3 4      or      1, 2, 3, 4
Matrices       one row per line (or rows separated by ;)
                   2  1 -1
                  -3 -1  2
ODEs           y' = f(t, y): use t and y, e.g.  y - t^2 + 1
               systems: equations separated by ;  with y1, y2, ...
               e.g.  y2; -y1   and start values  1 0
Several vars   gradient descent uses x and y:  (x - 1)^2 + 2(y + 2)^2

Fields marked (optional) may be left empty.
Interpolation: give the y values, or leave them empty and give f(x).
"""


def to_number(text, label):
    """Convert typed text such as '1e-4' or 'pi/2' to a float."""
    try:
        return float(parse_expression(text, ()))
    except Exception:
        raise ValueError(f"'{label}': '{text}' is not a number.") from None


def to_int(text, label):
    try:
        value = float(parse_expression(text, ()))
        if value != int(value):
            raise ValueError
        return int(value)
    except Exception:
        raise ValueError(f"'{label}': '{text}' is not a whole number.") from None


def format_cell(v):
    if v is None:
        return ""
    if isinstance(v, (bool, np.bool_)):
        return "yes" if v else "no"
    if isinstance(v, (float, np.floating)):
        return "" if np.isnan(v) else f"{v:.10g}"
    if isinstance(v, complex):
        return f"{v:.8g}"
    return str(v)


class CalculatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Numerical Calculator - CS2008 / EE5054 Numerical Computing")
        width = min(1280, self.winfo_screenwidth() - 60)      # fit small laptop screens
        height = min(800, self.winfo_screenheight() - 110)
        self.geometry(f"{width}x{height}+20+20")
        self.minsize(960, 600)
        self.quiet = False            # True in automatic tests: no pop-up dialogs
        self.spec = None              # method currently selected
        self.widgets = {}             # argument name -> (kind, widget/variable)
        self.result = None
        self.last_error = ""
        ttk.Style(self).theme_use("clam")
        self._build_menu()
        self._build_layout()
        self.select(METHODS[0])

    # ------------------------------------------------------------ layout
    def _build_menu(self):
        bar = tk.Menu(self)
        m = tk.Menu(bar, tearoff=0)
        m.add_command(label="Save result as text...", command=self.save_text)
        m.add_command(label="Export table as CSV...", command=self.save_csv)
        m.add_command(label="Save plot as PNG...", command=self.save_plot)
        m.add_separator()
        m.add_command(label="Exit", command=self.destroy)
        bar.add_cascade(label="File", menu=m)
        h = tk.Menu(bar, tearoff=0)
        h.add_command(label="How to type inputs", command=self.show_help)
        h.add_command(label="About", command=lambda: self._info(
            "About", "Numerical Calculator\nCS2008 / EE5054 Numerical Computing project\n\n"
                     f"{len(METHODS)} methods, one Python file per method (folder methods/)."))
        bar.add_cascade(label="Help", menu=h)
        self.config(menu=bar)

    def _build_layout(self):
        self.status = tk.Label(self, anchor="w", padx=8, pady=3, bg="#e8e8e8")
        self.status.pack(fill="x", side="bottom")          # packed first: always visible
        outer = ttk.PanedWindow(self, orient="horizontal")
        outer.pack(fill="both", expand=True, padx=6, pady=(6, 0))

        # --- left: list of methods grouped by topic
        left = ttk.Frame(outer, width=300)
        ttk.Label(left, text="Methods", font=("", 11, "bold")).pack(anchor="w", pady=(0, 4))
        self.tree = ttk.Treeview(left, show="tree", selectmode="browse")
        self.tree.column("#0", width=290, minwidth=290)
        scroll = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="left", fill="y")
        self.items = {}
        for topic in TOPICS:
            parent = self.tree.insert("", "end", text=topic, open=True)
            for spec in (s for s in METHODS if s["topic"] == topic):
                self.items[self.tree.insert(parent, "end", text=spec["name"])] = spec
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.selection_set(next(iter(self.items)))        # highlight the first method
        outer.add(left, weight=0)

        # --- right: inputs on top, outputs below
        right = ttk.Frame(outer)
        outer.add(right, weight=1)
        self.heading = ttk.Label(right, font=("", 14, "bold"))
        self.heading.pack(anchor="w")
        self.summary = ttk.Label(right, foreground="#444444", wraplength=900, justify="left")
        self.summary.pack(anchor="w", pady=(0, 4))

        self.form = ttk.LabelFrame(right, text="Inputs")
        self.form.pack(fill="x")
        buttons = ttk.Frame(right)
        buttons.pack(fill="x", pady=6)
        ttk.Button(buttons, text="Run  (Ctrl+Enter)", command=self.run).pack(side="left")
        ttk.Button(buttons, text="Load example", command=self.load_example).pack(side="left", padx=6)
        ttk.Button(buttons, text="Clear inputs", command=self.clear_inputs).pack(side="left")
        ttk.Button(buttons, text="How to type inputs", command=self.show_help).pack(side="right")
        self.bind("<Control-Return>", lambda e: self.run())

        self.tabs = ttk.Notebook(right)
        self.tabs.pack(fill="both", expand=True)
        # Result tab
        f = ttk.Frame(self.tabs)
        self.text = tk.Text(f, font=MONO, wrap="none", height=10)
        ys = ttk.Scrollbar(f, orient="vertical", command=self.text.yview)
        xs = ttk.Scrollbar(f, orient="horizontal", command=self.text.xview)
        self.text.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        ys.pack(side="right", fill="y")
        xs.pack(side="bottom", fill="x")
        self.text.pack(fill="both", expand=True)
        self.tabs.add(f, text="Result")
        # Table tab
        f = ttk.Frame(self.tabs)
        self.table = ttk.Treeview(f, show="headings")
        ys = ttk.Scrollbar(f, orient="vertical", command=self.table.yview)
        xs = ttk.Scrollbar(f, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        ys.pack(side="right", fill="y")
        xs.pack(side="bottom", fill="x")
        self.table.pack(fill="both", expand=True)
        self.tabs.add(f, text="Table")
        # Plot tab
        f = ttk.Frame(self.tabs)
        self.figure = Figure(figsize=(7, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=f)
        toolbar = NavigationToolbar2Tk(self.canvas, f, pack_toolbar=False)
        toolbar.pack(side="bottom", fill="x")              # zoom / pan / save buttons
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.tabs.add(f, text="Plot")
        # Method tab: plain-language explanation from method_info.py
        f = ttk.Frame(self.tabs)
        self.about = tk.Text(f, wrap="word", padx=16, pady=10, font=("", 11),
                             relief="flat", cursor="arrow")
        ys = ttk.Scrollbar(f, orient="vertical", command=self.about.yview)
        self.about.configure(yscrollcommand=ys.set)
        ys.pack(side="right", fill="y")
        self.about.pack(fill="both", expand=True)
        self.about.tag_configure("title", font=("", 15, "bold"), spacing3=4)
        self.about.tag_configure("head", font=("", 11, "bold"), foreground="#1f4e79",
                                 spacing1=12, spacing3=3)
        self.about.tag_configure("body", lmargin1=12, lmargin2=12, spacing3=2)
        self.about.tag_configure("step", lmargin1=12, lmargin2=30, spacing3=2)
        self.about.tag_configure("formula", font=("Consolas", 11), background="#f2f4f7",
                                 lmargin1=12, lmargin2=12, rmargin=12,
                                 spacing1=2, spacing3=2)
        self.about.tag_configure("file", foreground="gray", font=("", 9))
        self.tabs.add(f, text="Method (formulas)")

    # ------------------------------------------------------------ selecting a method
    def _on_select(self, _event=None):
        chosen = self.tree.selection()
        if chosen and chosen[0] in self.items and self.items[chosen[0]] is not self.spec:
            self.select(self.items[chosen[0]])

    def select(self, spec):
        """Show the input form of the chosen method."""
        self.spec = spec
        for item, other in self.items.items():              # keep the list highlight in step
            if other is spec and self.tree.selection() != (item,):
                self.tree.selection_set(item)
                self.tree.see(item)
        self.module = importlib.import_module(
            spec["module"] if spec["module"] == "comparisons" else "methods." + spec["module"])
        doc = (self.module.__doc__ or "").strip()
        self.heading.config(text=spec["name"])
        first = doc.split("\n\n")[0].split(" - ", 1)[-1].replace("\n", " ")
        self.summary.config(text=first)
        self._show_info(spec)

        for child in self.form.winfo_children():
            child.destroy()
        self.widgets = {}
        col = row = 0
        for key, label, kind, default, *rest in spec["fields"]:
            base = kind.replace("opt_", "")
            if base == "mat":                                  # multi-line box
                if col:
                    row, col = row + 1, 0
                ttk.Label(self.form, text=label).grid(row=row, column=0, sticky="ne", padx=6, pady=3)
                w = tk.Text(self.form, height=5, width=46, font=MONO)
                w.grid(row=row, column=1, columnspan=3, sticky="w", pady=3)
                row += 1
            elif base == "bool":
                w = tk.BooleanVar(value=bool(default))
                ttk.Checkbutton(self.form, text=label, variable=w).grid(
                    row=row, column=2 * col + 1, sticky="w", pady=3)
                col += 1
            else:
                ttk.Label(self.form, text=label).grid(row=row, column=2 * col, sticky="e",
                                                      padx=6, pady=3)
                if base == "choice":
                    w = ttk.Combobox(self.form, values=rest[0], state="readonly", width=30)
                else:
                    w = ttk.Entry(self.form, width=34, font=MONO)
                    w.bind("<Return>", lambda e: self.run())
                w.grid(row=row, column=2 * col + 1, sticky="w", pady=3)
                col += 1
            if col == 2:
                row, col = row + 1, 0
            self.widgets[key] = (kind, label, w)
        self.load_example()
        self._clear_output()
        self._status(f"{spec['name']}: type the inputs and press Run.")

    def _show_info(self, spec):
        """Fill the Method tab: what it does, formula, steps, notes."""
        info, t = INFO[spec["name"]], self.about
        t.config(state="normal")
        t.delete("1.0", "end")
        t.insert("end", spec["name"] + "\n", "title")
        t.insert("end", "What it does\n", "head")
        t.insert("end", info["what"] + "\n", "body")
        t.insert("end", "Formula\n", "head")
        t.insert("end", info["formula"] + "\n", "formula")
        t.insert("end", "How it works\n", "head")
        for i, step in enumerate(info["steps"], 1):
            t.insert("end", f"{i}.  {step}\n", "step")
        t.insert("end", "Good to know\n", "head")
        t.insert("end", info["notes"] + "\n", "body")
        t.insert("end", f"\nCode: {self.module.__name__.replace('.', '/')}.py, "
                        f"function {spec['func']}()", "file")
        t.config(state="disabled")

    def load_example(self):
        for key, label, kind, default, *rest in self.spec["fields"]:
            self._put(key, default)

    def clear_inputs(self):
        for key, label, kind, default, *rest in self.spec["fields"]:
            if kind.replace("opt_", "") not in ("bool", "choice"):
                self._put(key, "")

    def _put(self, key, value):
        kind, label, w = self.widgets[key]
        if isinstance(w, tk.BooleanVar):
            w.set(bool(value))
        elif isinstance(w, tk.Text):
            w.delete("1.0", "end")
            w.insert("1.0", value)
        elif isinstance(w, ttk.Combobox):
            w.set(value)
        else:
            w.delete(0, "end")
            w.insert(0, value)

    def set_input(self, key, value):
        """Used by the automatic tests."""
        self._put(key, value)

    # ------------------------------------------------------------ reading the form
    def read_inputs(self):
        """Return the keyword arguments for the method; raise ValueError if invalid."""
        args = {}
        for key, (kind, label, w) in self.widgets.items():
            optional = kind.startswith("opt_")
            base = kind.replace("opt_", "")
            if isinstance(w, tk.BooleanVar):
                args[key] = bool(w.get())
                continue
            raw = w.get("1.0", "end") if isinstance(w, tk.Text) else w.get()
            raw = raw.strip()
            if raw == "":
                if optional:
                    args[key] = None
                    continue
                raise ValueError(f"'{label}' is empty. Please fill it in.")
            if base == "num":
                args[key] = to_number(raw, label)
            elif base == "int":
                args[key] = to_int(raw, label)
            else:                      # expr, vec, mat, str, choice: the method parses it
                args[key] = raw
        return args

    # ------------------------------------------------------------ running
    def run(self):
        self.last_error = ""
        try:
            args = self.read_inputs()
            result = getattr(self.module, self.spec["func"])(**args)
        except ValueError as err:                       # invalid input or method failure
            return self._fail(str(err))
        except (ZeroDivisionError, OverflowError, FloatingPointError, ArithmeticError) as err:
            return self._fail(f"Arithmetic problem: {err}. Check the inputs.")
        except Exception as err:                        # anything unexpected
            return self._fail(f"{type(err).__name__}: {err}")
        self.result, self.args = result, args
        self._show(result, args)
        return result

    def _fail(self, message):
        self.result = None
        self.last_error = message
        self._clear_output()
        self._set_text(self.text, "ERROR\n\n" + message)
        self.tabs.select(0)
        self._status("Error: " + message.split("\n")[0], "#f6c6c6")
        if not self.quiet:
            messagebox.showerror("Cannot run the method", message, parent=self)
        return None

    def _show(self, result, args):
        self._set_text(self.text, str(result))
        # table
        self.table.delete(*self.table.get_children())
        cols = []
        for row in result.table:
            for name in row:
                if name not in cols:
                    cols.append(name)
        self.table["columns"] = cols
        rows = [[format_cell(row.get(c)) for c in cols] for row in result.table]
        for j, c in enumerate(cols):
            longest = max([len(c)] + [len(r[j]) for r in rows])
            is_text = any(isinstance(row.get(c), str) for row in result.table)
            self.table.heading(c, text=c)
            self.table.column(c, width=min(420, 9 * longest + 24),
                              anchor="w" if is_text else "e", stretch=False)
        for r in rows:
            self.table.insert("", "end", values=r)
        # plot
        try:
            self.has_plot = plots.draw(self.figure, self.spec["plot"], result, args)
        except Exception as err:
            self.has_plot = False
            self.plot_error = str(err)
        if not self.has_plot:
            self.figure.clear()
            self.figure.text(0.5, 0.5, "This method has no graph.\nSee the Result and Table tabs.",
                             ha="center", va="center", color="gray")
        self.canvas.draw()
        self.tabs.select(0)
        if result.converged:
            self._status(f"Done: {result.method}.", "#cdeccd")
        else:
            self._status(f"Warning: {result.method} - {result.message or 'did not converge'}",
                         "#f8e3b0")

    # ------------------------------------------------------------ small helpers
    def _clear_output(self):
        self.result = None
        self._set_text(self.text, "")
        self.table.delete(*self.table.get_children())
        self.table["columns"] = []
        self.figure.clear()
        self.canvas.draw()

    @staticmethod
    def _set_text(widget, content):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)

    def _status(self, message, colour="#e8e8e8"):
        self.status.config(text=message, bg=colour)

    def _info(self, title, message):
        if not self.quiet:
            messagebox.showinfo(title, message, parent=self)

    def show_help(self):
        win = tk.Toplevel(self)
        win.title("How to type inputs")
        t = tk.Text(win, font=MONO, width=78, height=24)
        t.insert("1.0", HELP_TEXT)
        t.config(state="disabled")
        t.pack(padx=8, pady=8)

    # ------------------------------------------------------------ saving
    def _need_result(self):
        if self.result is None:
            self._info("Nothing to save", "Run a method first.")
            return False
        return True

    def save_text(self, path=None):
        if not self._need_result():
            return
        path = path or filedialog.asksaveasfilename(defaultextension=".txt",
                                                    filetypes=[("Text", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(str(self.result) + "\n")
            self._status(f"Saved {path}")

    def save_csv(self, path=None):
        if not self._need_result():
            return
        if not self.result.table:
            return self._info("No table", "This result has no table.")
        path = path or filedialog.asksaveasfilename(defaultextension=".csv",
                                                    filetypes=[("CSV", "*.csv")])
        if path:
            cols = list(self.table["columns"])
            with open(path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh)
                writer.writerow(cols)
                for row in self.result.table:
                    writer.writerow([format_cell(row.get(c)) for c in cols])
            self._status(f"Saved {path}")

    def save_plot(self, path=None):
        if not self._need_result():
            return
        path = path or filedialog.asksaveasfilename(defaultextension=".png",
                                                    filetypes=[("PNG image", "*.png")])
        if path:
            self.figure.savefig(path, dpi=150)
            self._status(f"Saved {path}")


def main():
    app = CalculatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
