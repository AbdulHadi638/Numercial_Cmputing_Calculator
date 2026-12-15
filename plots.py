"""
plots.py - draws the graph for a result on a Matplotlib figure.

No numerical method is implemented here.  Every method returns a Result whose
`extra` dictionary carries plot data under names starting with "_"
(the function, the iterates, the data points, ...); draw() turns that data
into a picture.  It returns False when the method has nothing to plot.
"""

import numpy as np


def _curve(fn, lo, hi, n=500):
    """Sample fn on [lo, hi]; points where it is undefined become gaps."""
    xs = np.linspace(lo, hi, n)
    ys = np.full(n, np.nan)
    with np.errstate(all="ignore"):
        try:
            vals = np.asarray(fn(xs), dtype=float)
            ys = vals if vals.shape == xs.shape else np.full(n, float(vals))
        except Exception:
            for i, v in enumerate(xs):
                try:
                    ys[i] = float(fn(v))
                except Exception:
                    pass
    ys[~np.isfinite(ys)] = np.nan
    return xs, ys


def _span(values, pad=0.25, minimum=0.5):
    lo, hi = float(np.min(values)), float(np.max(values))
    width = max(hi - lo, minimum * 1e-3)
    return lo - pad * width, hi + pad * width


def _numeric_column(table, name):
    ks, vals = [], []
    for i, row in enumerate(table):
        v = row.get(name)
        if isinstance(v, (int, float, np.floating)) and np.isfinite(v):
            ks.append(row.get("k", i))
            vals.append(float(v))
    return ks, vals


def draw(fig, kind, result, values):
    """Draw the plot of the given kind; return True if something was drawn."""
    fig.clear()
    ex = result.extra
    ax = fig.add_subplot(111)
    ax.grid(alpha=0.3)

    if kind == "root" and "_f" in ex:
        its = np.array(ex.get("_iterates", []), dtype=float)
        its = its[np.isfinite(its)]
        pts = list(its) + list(ex.get("_interval", []))
        lo, hi = _span(pts if pts else [result.value - 1, result.value + 1])
        xs, ys = _curve(ex["_f"], lo, hi)
        ax.plot(xs, ys, label="f(x)")
        ax.axhline(0, color="k", lw=0.8)
        ax.plot(its, np.zeros_like(its), "o", color="tab:orange", ms=4, label="iterates")
        for i, v in enumerate(its[:6]):
            ax.annotate(str(i), (v, 0), textcoords="offset points", xytext=(0, 6),
                        ha="center", fontsize=7)
        if isinstance(result.value, (int, float, np.floating)):
            ax.plot(result.value, 0, "*", color="tab:red", ms=14,
                    label=f"result = {result.value:.6g}")
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind == "cobweb" and "_f" in ex:
        its = np.array(ex["_iterates"], dtype=float)
        lo, hi = _span(its)
        xs, ys = _curve(ex["_f"], lo, hi)
        ax.plot(xs, ys, label="y = g(x)")
        ax.plot(xs, xs, "k--", lw=1, label="y = x")
        px, py = [its[0]], [its[0]]
        for u, v in zip(its[:-1], its[1:]):
            px += [u, v]
            py += [v, v]
        ax.plot(px, py, color="tab:red", lw=1, label="iterations")
        ax.plot(result.value, result.value, "*", color="tab:green", ms=14,
                label=f"fixed point = {result.value:.6g}")
        ax.set_xlabel("x")
        ax.set_title("Fixed-point iteration (cobweb diagram)")

    elif kind == "mvt" and "_f" in ex:                    # Rolle / mean value theorem
        a, b = ex["_ab"]
        xs, ys = _curve(ex["_f"], a - 0.05 * (b - a), b + 0.05 * (b - a))
        ax.plot(xs, ys, label="f(x)")
        fa, fb = float(ex["_f"](a)), float(ex["_f"](b))
        ax.plot([a, b], [fa, fb], "k--", lw=1, label="secant through (a, f(a)), (b, f(b))")
        m, w = ex["_slope"], 0.25 * (b - a)
        for i, c in enumerate(ex.get("_cs", [])):
            fc = float(ex["_f"](c))
            ax.plot([c - w, c + w], [fc - m * w, fc + m * w], color="tab:red", lw=1.5,
                    label="tangent at c (parallel)" if i == 0 else None)
            ax.plot(c, fc, "o", color="tab:red")
            ax.annotate(f"c = {c:.5g}", (c, fc), textcoords="offset points", xytext=(5, 8))
        ax.axvline(a, color="gray", ls=":")
        ax.axvline(b, color="gray", ls=":")
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind == "inverse" and "_xy" in ex:               # inverse interpolation
        x, y, yt = ex["_x"], ex["_y"], ex["_yt"]
        lo, hi = _span(list(y) + [yt], pad=0.08)
        yy = np.linspace(lo, hi, 400)
        ax.plot(ex["_xy"](yy), yy, label="interpolating x(y)")
        ax.plot(x, y, "o", color="k", label="data")
        ax.axhline(yt, color="gray", ls=":")
        ax.plot(result.value, yt, "*", color="tab:red", ms=14,
                label=f"x = {result.value:.6g} at y = {yt:g}")
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title(result.method)

    elif kind == "weighted" and "_wf" in ex:              # Gauss-Hermite / Laguerre
        lo, hi = ex["_range"]
        xs = np.linspace(lo, hi, 600)
        with np.errstate(all="ignore"):
            ys = np.array([float(ex["_wf"](t)) for t in xs])
        ax.plot(xs, ys, label=ex.get("_wlabel", "w(x) f(x)"))
        ax.fill_between(xs, 0, ys, alpha=0.25, label=f"integral ~ {result.value:.8g}")
        nodes = np.asarray(ex["_nodes"], float)
        nodes = nodes[(nodes >= lo) & (nodes <= hi)]
        ax.plot(nodes, [float(ex["_wf"](t)) for t in nodes], "o", color="tab:red",
                label="Gauss nodes")
        ax.axhline(0, color="k", lw=0.8)
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind == "bracket" and "_f" in ex:
        a, b = ex["_ab"]
        xs, ys = _curve(ex["_f"], a - 0.05 * (b - a), b + 0.05 * (b - a))
        ax.plot(xs, ys, label="f(x)")
        level = float(values.get("k", 0.0)) if "k" in values else 0.0
        ax.axhline(level, color="k", lw=0.8, label=f"y = {level:g}")
        ax.axvline(a, color="gray", ls=":")
        ax.axvline(b, color="gray", ls=":")
        if isinstance(result.value, list):                 # incremental search
            for lo, hi in result.value:
                ax.axvspan(lo, hi, color="tab:orange", alpha=0.3)
        elif isinstance(result.value, float):
            ax.plot(result.value, level, "*", color="tab:red", ms=14,
                    label=f"c = {result.value:.6g}")
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind == "taylor" and "_poly" in ex:
        a, x = ex["_a"], ex["_x"]
        lo, hi = _span([a, x], pad=0.4)
        xs, ys = _curve(ex["_f"], lo, hi)
        ax.plot(xs, ys, label="f(x)")
        xs, ps = _curve(ex["_poly"], lo, hi)
        ax.plot(xs, ps, "--", label="Taylor polynomial")
        ax.plot(a, float(ex["_f"](a)), "ko", label="centre a")
        ax.plot(x, result.value, "*", color="tab:red", ms=14, label=f"P(x) = {result.value:.6g}")
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind in ("interp", "spline", "fit") and "_x" in ex:
        x, y = np.asarray(ex["_x"], float), np.asarray(ex["_y"], float)
        fn = ex.get("_poly") or ex.get("_S") or ex.get("_model")
        xe = float(values["x_eval"]) if "x_eval" in values else None
        pts = list(x) + ([xe] if xe is not None else [])
        lo, hi = (min(pts), max(pts)) if kind == "spline" else _span(pts, pad=0.08)
        if kind == "spline":
            lo, hi = float(x.min()), float(x.max())
        xs, ys = _curve(fn, lo, hi)
        ax.plot(xs, ys, label={"interp": "interpolating polynomial", "spline": "cubic spline",
                               "fit": "fitted curve"}[kind])
        ax.plot(x, y, "o", color="k", label="data")
        if xe is not None and isinstance(result.value, (float, np.floating)):
            ax.plot(xe, result.value, "*", color="tab:red", ms=14,
                    label=f"value at {xe:g} = {result.value:.6g}")
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind == "cheb" and "_t" in ex:
        ax.plot(ex["_t"], ex["_f"], "k", lw=2, label="f(x)")
        ax.plot(ex["_t"], ex["_p_equal"], "--", label="equally spaced nodes")
        ax.plot(ex["_t"], ex["_p_cheb"], label="Chebyshev nodes")
        lo, hi = np.min(ex["_f"]), np.max(ex["_f"])
        ax.set_ylim(lo - (hi - lo), hi + (hi - lo))
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind == "integral" and "_f" in ex:
        a, b = ex["_ab"]
        xs, ys = _curve(ex["_f"], a, b)
        ax.plot(xs, ys, label="f(x)")
        ax.fill_between(xs, 0, ys, alpha=0.25, label=f"integral = {result.value:.8g}")
        ax.axhline(0, color="k", lw=0.8)
        if "_nodes" in ex:
            nodes = np.asarray(ex["_nodes"], float)
            fv = [float(ex["_f"](v)) for v in nodes]
            ax.vlines(nodes, 0, fv, color="tab:orange", lw=0.8)
            ax.plot(nodes, fv, "o", color="tab:orange", ms=4, label="nodes")
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind == "hstudy":
        hs = [r["h"] for r in result.table]
        errs = [r.get("|error|") for r in result.table]
        if all(isinstance(e, (float, np.floating)) and e > 0 for e in errs):
            ax.loglog(hs, errs, "o-", label="|error|")
            order = ex.get("theoretical order", 1)
            ax.loglog(hs, [errs[0] * (h / hs[0]) ** order for h in hs], "--",
                      label=f"slope {order} (theory)")
            ax.set_ylabel("error")
        else:
            ax.semilogx(hs, [r["approximation"] for r in result.table], "o-",
                        label="approximation")
        ax.set_xlabel("step h")
        ax.set_title(result.method)

    elif kind == "ode" and "_t" in ex:
        t, y = ex["_t"], np.atleast_2d(ex["_y"])
        for j in range(y.shape[1]):
            ax.plot(t, y[:, j], "o-", ms=3,
                    label="numerical y" if y.shape[1] == 1 else f"y{j + 1}")
        exact = [r.get("exact y(t_k)") for r in result.table]
        if all(e is not None for e in exact):
            ax.plot(t, exact, "k--", label="exact")
        ax.set_xlabel("t")
        ax.set_title(result.method)

    elif kind == "opt1d" and "_f" in ex:
        a, b = ex["_ab"]
        xs, ys = _curve(ex["_f"], a, b)
        ax.plot(xs, ys, label="f(x)")
        ax.plot(result.value, float(ex["_f"](result.value)), "*", color="tab:red", ms=14,
                label=f"x* = {result.value:.6g}")
        ax.set_xlabel("x")
        ax.set_title(result.method)

    elif kind == "compare" and ex.get("_series"):
        for name, errs in ex["_series"].items():
            errs = [e if e > 0 else np.nan for e in errs]
            ax.semilogy(range(len(errs)), errs, "o-", ms=3, label=name)
        ax.set_xlabel("iteration")
        ax.set_ylabel("|x_k - root|")
        ax.set_title("Error of each method per iteration")

    elif kind == "bars" and "_bars" in ex:
        names, errs = ex["_bars"]
        ax.bar(names, errs, color="tab:blue")
        ax.set_yscale("log")
        ax.set_ylabel("|I - approximation|")
        ax.set_title(result.method)
        ax.tick_params(axis="x", labelsize=8)

    elif isinstance(kind, tuple) and kind[0] == "column":
        ks, vals = _numeric_column(result.table, kind[1])
        if not vals:
            return False
        if kind[2] == "log":
            ax.semilogy(ks, [v if v > 0 else np.nan for v in vals], "o-")
        else:
            ax.plot(ks, vals, "o-")
        ax.set_xlabel("iteration k")
        ax.set_ylabel(kind[1])
        ax.set_title(result.method)
    else:
        return False

    handles, labels = ax.get_legend_handles_labels()
    if labels:
        ax.legend(fontsize=8)
    fig.tight_layout()
    return True
