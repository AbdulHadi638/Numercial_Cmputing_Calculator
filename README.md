# Numerical Calculator

CS2008 / EE5054 Numerical Computing project: an interactive calculator for the numerical methods of the course, written in Python with NumPy, SciPy, SymPy and Matplotlib and a Tkinter window.

![Numerical Calculator window](calc_gui.jpg)

## How to run

1. Install the libraries once: `pip install -r requirements.txt`
2. Open the `numerical_calculator` folder in **VS Code** or another compatible IDE, open `app.py` and run it. The calculator window opens.
   **From a terminal:** `python app.py`
3. Choose a method in the list on the left, type the inputs (each method starts with a worked example filled in), and press **Run** or Ctrl+Enter.
4. The four tabs show the **Result**, the iteration **Table**, the **Plot**, and the **Method (formulas)** read from the method file. The File menu saves the result as text, the table as CSV and the plot as PNG.

Tkinter comes with Python on Windows and macOS. On Linux install it with `sudo apt install python3-tk`.

## Folder layout

```
numerical_calculator/
├── app.py                main application file: the window; calls the method files
├── method_registry.py    the list of methods and the inputs each one needs (no maths)
├── plots.py              draws the graph for a result (no maths)
├── comparisons.py        runs several methods on one problem to compare them
├── methods/              one .py file per numerical method (49 files)
│   ├── common.py         shared helpers only (not a method): expression parser,
│   │                     matrix/vector input, input checks, Result object
│   ├── err_*.py          computer arithmetic, error analysis, Taylor series
│   ├── root_*.py         Bolzano, IVT, Rolle, mean value theorem and root-finding
│   ├── interp_*.py       interpolation and polynomial approximation
│   ├── fit_*.py          least-squares curve fitting
│   ├── integ_*.py        numerical integration
│   ├── diff_*.py         numerical differentiation (central difference)
│   ├── ode_*.py          ODE solver (Runge–Kutta 2)
│   ├── linalg_*.py       linear systems, factorisations, iterative methods
│   ├── approx_*.py       best approximation (Gram–Schmidt, QR, SVD)
│   ├── opt_*.py          optimisation (gradient descent)
│   └── eig_*.py          eigenvalue/eigenvector approximation
├── calc_gui.png          screenshot of the calculator window (shown at the top of this README)
├── tests/test_methods.py checks every method (52 tests)
├── tests/test_app.py     opens the window and runs every method (76 tests)
└── requirements.txt
```

How a calculation flows: `app.py` builds the input form from `method_registry.py`, reads and checks what was typed, calls the function in the chosen `methods/` file, and shows the returned `Result` (text, table, and a graph drawn by `plots.py`).

## Running one method file on its own

1. Open any method file in VS Code or another compatible IDE, e.g. `methods/root_bisection.py`, and run it. The demo at the bottom (`if __name__ == "__main__":`) runs and prints the iteration table and result.
2. To try your own problem, open a Python console (or a Jupyter/interactive window) in the project folder and type:
   ```python
   from methods.root_bisection import bisection
   r = bisection("x^3 - 2x - 5", 2, 3, tol=1e-4)
   print(r)            # full table + result
   r.value             # just the root
   r.dataframe()       # iteration table as a pandas DataFrame
   ```
3. To run every test: `python -m pytest -v tests` from the project folder.

## Input formats

| Input | How to type it | Examples |
|---|---|---|
| Function f(x) | ordinary maths; `^` or `**` for powers; implicit multiplication is fine | `x^3 - 2x - 5`, `exp(-x^2)`, `ln(x) + x`, `3sin(x)cos(x)` |
| Functions available | `sin cos tan sec csc cot asin acos atan sinh cosh tanh exp sqrt abs ln log log10 log2 pi e` | `log` = natural log |
| ODE, one equation | variables `t`, `y` | `y - t^2 + 1` |
| ODE system | equations separated by `;`, variables `t, y1, y2, …` | `y2; -y1` with `y0 = [1, 0]` |
| Several variables (optimisation) | variables `x, y` by default | `(x - 1)^2 + 2(y + 2)^2` |
| Matrix | rows separated by `;` or newlines | `4 1 0; 1 3 1; 0 1 2` or `[[4,1],[1,3]]` |
| Vector / data | spaces or commas | `1 2 3` or `1, 2, 3` |

Every function returns a `Result` with `.value` (the answer), `.table` (one row per iteration/step), `.converged`, `.message` and `.extra` (error estimates, the SciPy/NumPy reference value, matrices). Bad input raises `ValueError` with a readable message. For example, bisection on an interval with no sign change, a non-symmetric matrix passed to Cholesky, or an odd n for Simpson's 1/3 rule.

## Method index

| Topic | File | Function |
|---|---|---|
| Computer arithmetic | `err_machine_epsilon.py` | `machine_epsilon(precision)` |
| | `err_ieee754_representation.py` | `ieee754(x, precision)` |
| | `err_chopping_rounding.py` | `chop_round(x, n_digits)` |
| | `err_roundoff_accumulation.py` | `roundoff_accumulation(value, times)` |
| Error analysis | `err_absolute_relative_error.py` | `error_measures(exact, approx)` |
| | `err_error_propagation.py` | `error_propagation(f, x, dx)` |
| | `err_taylor_series.py` | `taylor(f, a, x, n)` |
| Existence of roots | `root_bolzano_theorem.py` | `bolzano(f, a, b)` |
| | `root_intermediate_value_theorem.py` | `ivt(f, a, b, k)` |
| | `root_incremental_search.py` | `incremental_search(f, a, b, n)` |
| | `root_rolle_theorem.py` | `rolle(f, a, b)` |
| | `root_mean_value_theorem.py` | `mean_value(f, a, b)` |
| Root-finding | `root_bisection.py` | `bisection(f, a, b, tol, maxit)` |
| | `root_fixed_point.py` | `fixed_point(g, x0, tol, maxit)` |
| | `root_newton_raphson.py` | `newton_raphson(f, x0, tol, maxit, df=None)` |
| | `root_secant.py` | `secant(f, x_minus1, x0, tol, maxit)` |
| Interpolation | `interp_lagrange.py` | `lagrange(x, y, x_eval, f=None)` |
| | `interp_direct_method.py` | `direct_method(x, y, x_eval, degree=3, f=None)` |
| | `interp_inverse_lagrange.py` | `inverse_lagrange(x, y, y_target)` |
| | `interp_newton_forward_difference.py` | `newton_forward(x, y, x_eval, f=None)` |
| | `interp_newton_backward_difference.py` | `newton_backward(x, y, x_eval, f=None)` |
| | `interp_hermite.py` | `hermite(x, y, dy, x_eval, f=None)` |
| Spline | `interp_cubic_spline.py` | `cubic_spline(x, y, x_eval, f, boundary, d0, dn)` |
| Curve fitting | `fit_exponential.py` | `fit_exponential(x, y)` |
| | `fit_power.py` | `fit_power(x, y)` |
| Integration | `integ_midpoint.py` | `midpoint(f, a, b, n)` |
| | `integ_trapezoidal.py` | `trapezoidal(f, a, b, n)` |
| | `integ_simpson_one_third.py` | `simpson_one_third(f, a, b, n)` |
| | `integ_simpson_three_eighths.py` | `simpson_three_eighths(f, a, b, n)` |
| | `integ_gauss_legendre.py` | `gauss_legendre(f, a, b, n, panels)` |
| | `integ_gauss_hermite.py` | `gauss_hermite(f, n)` (weight e^(-x^2) on the real line) |
| | `integ_gauss_laguerre.py` | `gauss_laguerre(f, n)` (weight e^(-x) on [0, inf)) |
| Differentiation | `diff_central_difference.py` | `central_difference(f, x, h)` |
| ODEs | `ode_rk2.py` | `rk2(f, t0, y0, t_end, h, exact=None)` (Heun's form) |
| Gaussian elimination | `linalg_gaussian_elimination.py` | `gaussian_elimination(A, b)` (no pivoting) |
| Pivoting | `linalg_partial_pivoting.py` | `partial_pivoting(A, b)` |
| | `linalg_scaled_partial_pivoting.py` | `scaled_partial_pivoting(A, b)` |
| | `linalg_complete_pivoting.py` | `complete_pivoting(A, b)` |
| Conditioning | `linalg_condition_number.py` | `condition_number(A, b=None, db=None)` |
| Factorisations | `linalg_lu_decomposition.py` | `lu_decomposition(A, b=None, pivoting=True)` |
| | `linalg_cholesky.py` | `cholesky(A, b=None)` |
| Iterative methods | `linalg_jacobi.py` | `jacobi(A, b, x0, tol, maxit)` |
| | `linalg_gauss_seidel.py` | `gauss_seidel(A, b, x0, tol, maxit)` |
| Best approximation | `approx_gram_schmidt.py` | `gram_schmidt(A, modified=True)` |
| | `approx_qr_factorization.py` | `qr_factorization(A, b=None)` (Householder) |
| | `approx_svd.py` | `svd(A, k=None, b=None)` |
| Optimisation | `opt_gradient_descent.py` | `gradient_descent(f, x0, variables, alpha0, tol)` |
| Eigenvalues | `eig_power_method.py` | `power_method(A, x0, tol)` |
| | `eig_inverse_power_method.py` | `inverse_power_method(A, shift, x0, tol)` |

## Verification (tests/)

- **Textbook/lecture examples reproduced exactly:**
  - Bisection on ln x + x over [0.1, 1]: 14 iterations, x₁₃ = 0.5671936.
  - Secant from x₋₁ = 1, x₀ = 2: x₆ = 0.5671432907.
  - Secant on x³ − 5x + 1: 0.25, 0.18644068, 0.20173626, 0.20163985.
  - Newton forward and backward differences on ln x at x = 1, 2, 3, 4: top diagonal 0, 0.6931, −0.2876, 0.1698; p(1.5) = 0.3931125 and p(3.5) = 1.2465625, and both agree with the Lagrange form at every point.
  - Direct method (cubic) on the class velocity data: v(16) = 392.057.
  - Rolle on x³ − 6x² + 11x − 6 over [1, 3]: c = 2 ∓ 1/√3; mean value theorem on x³ over [0, 2]: c = 2/√3.
  - Inverse Lagrange: the angle whose sine is 0.4 from a 3-point table, 23.577° (exact 23.578°).
  - Elimination example 1 gives (2, 3, −1). Example 2 gives (12/11, 15/11, −4/11) by partial, scaled and complete pivoting.
  - RK2 (Heun) on y′ = y − t² + 1 with h = 0.2 gives y(2) = 5.2330546.
- **SciPy/NumPy comparisons:**
  - `brentq`, `CubicSpline`, `BarycentricInterpolator`, `quad`, `trapezoid`, `simpson`, `leggauss`, `hermgauss`, `laggauss` and `solve_ivp`
  - `linalg.lu`, `solve`, `cholesky`, `lstsq`, `svd`, `eigvals` and `cond`
- **Orders of convergence are checked numerically:** halving h divides the error by 4 (central difference, RK2, trapezoidal) or 16 (Simpson), as the theory predicts.
- **Input validation:** 21 bad inputs are checked to give clear error messages.
- **Every method file is executed on its own**, the way running it from an IDE does.
- **The window is tested too** (`tests/test_app.py`): every one of the 51 menu entries is run with its example and must produce a result and its graph; 23 invalid inputs must each give an error message instead of a crash.
