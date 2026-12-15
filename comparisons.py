"""
comparisons.py - run several methods on the SAME problem and compare them.

No numerical method is implemented here: each function only calls the method
files and collects their results in one table (the project brief asks for one
function solved by several methods so that accuracy and speed can be compared).
"""

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from methods.common import Result, make_function, evaluate, check_interval
from methods.root_bisection import bisection
from methods.root_fixed_point import fixed_point
from methods.root_newton_raphson import newton_raphson
from methods.root_secant import secant
from methods.integ_midpoint import midpoint
from methods.integ_trapezoidal import trapezoidal
from methods.integ_simpson_one_third import simpson_one_third
from methods.integ_simpson_three_eighths import simpson_three_eighths
from methods.integ_gauss_legendre import gauss_legendre


def compare_roots(f, a, b, tol=1e-6, g=None):
    """Bisection, secant, Newton (and fixed point if g is given) on f(x) = 0."""
    fn = make_function(f)
    a, b = check_interval(a, b)
    fa, fb = evaluate(fn, a), evaluate(fn, b)
    if fa * fb > 0:
        raise ValueError("f(a) and f(b) have the same sign; choose an interval "
                         "[a, b] that brackets the root.")
    ref = brentq(lambda v: float(fn(v)), a, b, xtol=1e-15)      # reference root
    mid = (a + b) / 2
    runs = [("Bisection on [a, b]", lambda: bisection(f, a, b, tol, 200), 0),
            ("Secant from a, b", lambda: secant(f, a, b, tol, 100), 2),
            ("Newton-Raphson from (a+b)/2", lambda: newton_raphson(f, mid, tol, 100), 0)]
    if g:
        runs.append(("Fixed point from (a+b)/2", lambda: fixed_point(g, mid, tol, 500), 1))

    table, series = [], {}
    for name, run, start_rows in runs:
        try:
            r = run()
            table.append({"method": name, "root": r.value,
                          "iterations": len(r.table) - start_rows,
                          "|f(root)|": abs(evaluate(fn, r.value)),
                          "error vs reference": abs(r.value - ref),
                          "status": "converged" if r.converged else "not converged"})
            series[name] = [abs(v - ref) for v in r.extra.get("_iterates", [])]
        except ValueError as err:
            table.append({"method": name, "root": None, "iterations": None,
                          "|f(root)|": None, "error vs reference": None,
                          "status": "failed: " + str(err)[:60]})
    return Result("Comparison of root-finding methods", ref, table,
                  message="Result = reference root from SciPy brentq",
                  extra={"tolerance": tol, "_series": series})


def compare_integration(f, a, b, n=6):
    """The composite rules and 3-point Gauss on the same integral."""
    fn = make_function(f)
    a, b = check_interval(a, b)
    if n < 6 or n % 6:
        raise ValueError("Choose n as a multiple of 6 so that every rule "
                         "(1/3 needs even n, 3/8 a multiple of 3) can be used.")
    ref, _ = quad(lambda v: float(fn(v)), a, b, limit=200)
    runs = [("Midpoint", lambda: midpoint(f, a, b, n), n),
            ("Trapezoidal", lambda: trapezoidal(f, a, b, n), n + 1),
            ("Simpson 1/3", lambda: simpson_one_third(f, a, b, n), n + 1),
            ("Simpson 3/8", lambda: simpson_three_eighths(f, a, b, n), n + 1),
            ("Gauss 3-point", lambda: gauss_legendre(f, a, b, 3), 3)]
    table = []
    for name, run, evals in runs:
        r = run()
        table.append({"rule": name, "approximation": r.value,
                      "error |I - approx|": abs(ref - r.value),
                      "function evaluations": evals})
    best = min(table, key=lambda row: row["error |I - approx|"])["rule"]
    return Result(f"Comparison of integration rules (n = {n})", ref, table,
                  message=f"Result = SciPy quad value; most accurate here: {best}",
                  extra={"_bars": ([t["rule"] for t in table],
                                   [t["error |I - approx|"] for t in table])})
