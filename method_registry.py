"""
method_registry.py - the list of methods shown in the calculator.

This file contains NO numerical code.  For every method it records
  * the topic and the name shown in the menu,
  * which file in methods/ implements it and which function to call,
  * the input fields (label, kind of input, example value),
  * which kind of plot to draw from the result.
app.py builds the input form from this description and then calls the
function from the method file.

Field = (argument name, label, kind, example value[, choices])
kinds:  expr   mathematical expression in text, e.g.  x^3 - 2x - 5
        num    a number (expressions like pi/2 or 1e-4 are accepted)
        int    a whole number
        vec    numbers separated by spaces or commas
        mat    matrix, one row per line (or rows separated by ;)
        str    text passed on unchanged
        choice one of the listed options
        bool   tick box
An "opt_" prefix means the field may be left empty.
"""

TOPICS = [
    "1. Computer arithmetic and errors",
    "2. Root-finding",
    "3. Interpolation and curve fitting",
    "4. Numerical integration",
    "5. Differentiation and ODEs",
    "6. Linear algebra",
    "7. Best approximation",
    "8. Optimisation and eigenvalues",
]

METHODS = []


def add(topic, name, module, func, fields, plot=None):
    METHODS.append({"topic": TOPICS[topic - 1], "name": name, "module": module,
                    "func": func, "fields": fields, "plot": plot})


PREC = ("precision", "Precision", "choice", "double", ["double", "single"])
TOL = lambda v="1e-6": ("tol", "Tolerance TOL", "num", v)
MAXIT = lambda v="100": ("maxit", "Max iterations", "int", v)

# ---------------------------------------------------------------- 1
add(1, "Machine epsilon", "err_machine_epsilon", "machine_epsilon", [PREC])
add(1, "IEEE-754 representation", "err_ieee754_representation", "ieee754",
    [("x", "Number x", "str", "0.1"), PREC])
add(1, "Chopping and rounding", "err_chopping_rounding", "chop_round",
    [("x", "Number x", "num", "pi"), ("n_digits", "Significant digits n", "int", "5")])
add(1, "Round-off accumulation", "err_roundoff_accumulation", "roundoff_accumulation",
    [("value", "Value to add", "num", "0.1"), ("times", "Number of additions", "int", "10")],
    plot=("column", "difference", "linear"))
add(1, "Absolute and relative error", "err_absolute_relative_error", "error_measures",
    [("exact", "Exact value", "num", "e"), ("approx", "Approximate value", "num", "2.7183")])
add(1, "Error propagation", "err_error_propagation", "error_propagation",
    [("f", "f(x)", "expr", "sqrt(x)"), ("x_approx", "Point x", "num", "2.5"),
     ("delta_x", "Input error dx", "num", "0.01")])
add(1, "Taylor series", "err_taylor_series", "taylor",
    [("f", "f(x)", "expr", "exp(x)"), ("a", "Centre a", "num", "0"),
     ("x", "Evaluate at x", "num", "1"), ("n", "Degree n", "int", "4")], plot="taylor")

# ---------------------------------------------------------------- 2
F1 = ("f", "f(x)", "expr", "x^3 - 2x - 5")
add(2, "Bisection", "root_bisection", "bisection",
    [F1, ("a", "a", "num", "2"), ("b", "b", "num", "3"), TOL("0.5e-4"), MAXIT()], plot="root")
add(2, "Fixed-point iteration", "root_fixed_point", "fixed_point",
    [("g", "g(x)   (x = g(x))", "expr", "(2x + 5)^(1/3)"), ("x0", "Start x0", "num", "2"),
     TOL("0.5e-4"), MAXIT()], plot="cobweb")
add(2, "Newton-Raphson", "root_newton_raphson", "newton_raphson",
    [F1, ("x0", "Start x0", "num", "2"), TOL("0.5e-4"), MAXIT("50"),
     ("df", "f'(x)  (empty = automatic)", "opt_expr", "")], plot="root")
add(2, "Secant", "root_secant", "secant",
    [("f", "f(x)", "expr", "x^3 - 5x + 1"), ("x_minus1", "Start x_-1", "num", "0"),
     ("x0", "Start x_0", "num", "1"), TOL("1e-4"), MAXIT("50")], plot="root")
add(2, "Compare root-finding methods", "comparisons", "compare_roots",
    [F1, ("a", "a", "num", "2"), ("b", "b", "num", "3"), TOL("1e-6"),
     ("g", "g(x) for fixed point (optional)", "opt_expr", "(2x + 5)^(1/3)")], plot="compare")
add(2, "Bolzano's theorem", "root_bolzano_theorem", "bolzano",
    [F1, ("a", "a", "num", "2"), ("b", "b", "num", "3")], plot="bracket")
add(2, "Intermediate value theorem", "root_intermediate_value_theorem", "ivt",
    [("f", "f(x)", "expr", "x^2"), ("a", "a", "num", "1"), ("b", "b", "num", "3"),
     ("k", "Value k", "num", "5")], plot="bracket")
add(2, "Incremental search", "root_incremental_search", "incremental_search",
    [("f", "f(x)", "expr", "x^3 - 5x + 1"), ("a", "a", "num", "-3"), ("b", "b", "num", "3"),
     ("n", "Sub-intervals n", "int", "12")], plot="bracket")
add(2, "Rolle's theorem", "root_rolle_theorem", "rolle",
    [("f", "f(x)", "expr", "x^3 - 6x^2 + 11x - 6"), ("a", "a", "num", "1"),
     ("b", "b", "num", "3")], plot="mvt")
add(2, "Mean value theorem", "root_mean_value_theorem", "mean_value",
    [("f", "f(x)", "expr", "x^3"), ("a", "a", "num", "0"), ("b", "b", "num", "2")], plot="mvt")

# ---------------------------------------------------------------- 3
LNX, LNY = "1 2 3 4", "0 0.6931 1.0986 1.3863"


def interp_fields(x, y, xe, f=""):
    return [("x_data", "x values", "vec", x), ("y_data", "y values (or give f)", "opt_vec", y),
            ("x_eval", "Evaluate at x", "num", xe), ("f", "f(x)  (optional)", "opt_expr", f)]


add(3, "Lagrange interpolation", "interp_lagrange", "lagrange",
    interp_fields("2 2.75 4", "", "3", "1/x"), plot="interp")
add(3, "Direct method (polynomial)", "interp_direct_method", "direct_method",
    [("x_data", "x values", "vec", "0 10 15 20 22.5 30"),
     ("y_data", "y values (or give f)", "opt_vec", "0 227.04 362.78 517.35 602.97 901.67"),
     ("x_eval", "Evaluate at x", "num", "16"), ("degree", "Degree n (3 = cubic)", "int", "3"),
     ("f", "f(x)  (optional)", "opt_expr", "")], plot="interp")
add(3, "Inverse Lagrange interpolation", "interp_inverse_lagrange", "inverse_lagrange",
    [("x_data", "x values", "vec", "20 25 30"), ("y_data", "y values", "vec", "0.3420 0.4226 0.5000"),
     ("y_target", "Find x where y =", "num", "0.4")], plot="inverse")
add(3, "Newton forward differences", "interp_newton_forward_difference", "newton_forward",
    interp_fields(LNX, LNY, "1.5"), plot="interp")
add(3, "Newton backward differences", "interp_newton_backward_difference", "newton_backward",
    interp_fields(LNX, LNY, "3.5"), plot="interp")
add(3, "Hermite interpolation", "interp_hermite", "hermite",
    [("x_data", "x values", "vec", "1 2"), ("y_data", "y values (or give f)", "opt_vec", "0 0.6931"),
     ("dy_data", "y' values (or give f)", "opt_vec", "1 0.5"),
     ("x_eval", "Evaluate at x", "num", "1.5"), ("f", "f(x)  (optional)", "opt_expr", "")],
    plot="interp")
add(3, "Cubic spline", "interp_cubic_spline", "cubic_spline",
    [("x_data", "x values", "vec", "1 2 3"), ("y_data", "y values (or give f)", "opt_vec", "2 3 5"),
     ("x_eval", "Evaluate at x", "num", "2.5"), ("f", "f(x)  (optional)", "opt_expr", ""),
     ("boundary", "Boundary", "choice", "natural", ["natural", "clamped"]),
     ("d0", "Clamped: S'(x_0)", "num", "0"), ("dn", "Clamped: S'(x_n)", "num", "0")],
    plot="spline")
add(3, "Exponential fit  y = a e^(bx)", "fit_exponential", "fit_exponential",
    [("x_data", "x values", "vec", "1 2 3 4 5"),
     ("y_data", "y values", "vec", "3.0 4.9 8.1 13.2 21.7")], plot="fit")
add(3, "Power fit  y = a x^b", "fit_power", "fit_power",
    [("x_data", "x values", "vec", "1 2 3 4 5"),
     ("y_data", "y values", "vec", "0.5 1.7 3.4 5.7 8.4")], plot="fit")

# ---------------------------------------------------------------- 4
INT = [("f", "f(x)", "expr", "exp(-x^2)"), ("a", "Lower limit a", "num", "0"),
       ("b", "Upper limit b", "num", "1")]
N = lambda v: ("n", "Sub-intervals n", "int", v)
add(4, "Midpoint rule", "integ_midpoint", "midpoint", INT + [N("4")], plot="integral")
add(4, "Trapezoidal rule", "integ_trapezoidal", "trapezoidal", INT + [N("4")], plot="integral")
add(4, "Simpson's 1/3 rule", "integ_simpson_one_third", "simpson_one_third",
    INT + [N("4")], plot="integral")
add(4, "Simpson's 3/8 rule", "integ_simpson_three_eighths", "simpson_three_eighths",
    INT + [N("6")], plot="integral")
add(4, "Gauss-Legendre quadrature", "integ_gauss_legendre", "gauss_legendre",
    INT + [("n", "Gauss points n", "int", "3"), ("panels", "Panels", "int", "1")], plot="integral")
add(4, "Gauss-Hermite quadrature", "integ_gauss_hermite", "gauss_hermite",
    [("f", "f(x)   (weight e^(-x^2) is applied automatically)", "expr", "cos(x)"),
     ("n", "Gauss points n", "int", "3")], plot="weighted")
add(4, "Gauss-Laguerre quadrature", "integ_gauss_laguerre", "gauss_laguerre",
    [("f", "f(x)   (weight e^(-x) is applied automatically)", "expr", "sin(x)"),
     ("n", "Gauss points n", "int", "3")], plot="weighted")
add(4, "Compare integration rules", "comparisons", "compare_integration",
    INT + [("n", "Sub-intervals n (multiple of 6)", "int", "6")], plot="bars")

# ---------------------------------------------------------------- 5
DIF = [("f", "f(x)", "expr", "exp(x)"), ("x", "Point x", "num", "1"),
       ("h", "Step h", "num", "0.1"), ("halvings", "Halvings of h", "int", "6")]
add(5, "Central difference", "diff_central_difference", "central_difference", DIF, plot="hstudy")
ODE = [("f", "f(t, y)   (system: f1; f2 with y1, y2)", "expr", "y - t^2 + 1"),
       ("t0", "t0", "num", "0"), ("y0", "y(t0)", "vec", "0.5"),
       ("t_end", "Final time T", "num", "2"), ("h", "Step h", "num", "0.2"),
       ("exact", "Exact y(t)  (optional)", "opt_expr", "(t + 1)^2 - 0.5exp(t)")]
add(5, "Runge-Kutta 2 (RK2)", "ode_rk2", "rk2", ODE, plot="ode")

# ---------------------------------------------------------------- 6
A1, B1 = "2 1 -1\n-3 -1 2\n-2 1 2", "8 -11 -3"
A2, B2 = "0 1 1\n2 4 -1\n1 -1 2", "1 8 -1"
A4, B4 = "10 -1 2 0\n-1 11 -1 3\n2 -1 10 -1\n0 3 -1 8", "6 25 -11 15"
MAT = lambda v: ("A", "Matrix A", "mat", v)
RHS = lambda v: ("b", "Right-hand side b", "vec", v)
add(6, "Gaussian elimination", "linalg_gaussian_elimination", "gaussian_elimination",
    [MAT(A1), RHS(B1)])
add(6, "Partial pivoting", "linalg_partial_pivoting", "partial_pivoting", [MAT(A2), RHS(B2)])
add(6, "Scaled partial pivoting", "linalg_scaled_partial_pivoting", "scaled_partial_pivoting",
    [MAT(A2), RHS(B2)])
add(6, "Complete pivoting", "linalg_complete_pivoting", "complete_pivoting", [MAT(A2), RHS(B2)])
add(6, "Condition number", "linalg_condition_number", "condition_number",
    [MAT("1 1\n1 1.0001"), ("b", "b  (optional)", "opt_vec", "2 2.0001"),
     ("db", "Change in b  (optional)", "opt_vec", "0 0.0001")])
add(6, "LU decomposition", "linalg_lu_decomposition", "lu_decomposition",
    [MAT(A1), ("b", "b  (optional)", "opt_vec", B1),
     ("pivoting", "Partial pivoting (PA = LU)", "bool", True)])
add(6, "Cholesky factorisation", "linalg_cholesky", "cholesky",
    [MAT("4 12 -16\n12 37 -43\n-16 -43 98"), ("b", "b  (optional)", "opt_vec", "1 2 3")])
ITER = [("x0", "Start vector  (empty = zeros)", "opt_vec", ""), TOL("1e-4"), MAXIT()]
add(6, "Jacobi iteration", "linalg_jacobi", "jacobi", [MAT(A4), RHS(B4)] + ITER,
    plot=("column", "||dx||_inf", "log"))
add(6, "Gauss-Seidel iteration", "linalg_gauss_seidel", "gauss_seidel",
    [MAT(A4), RHS(B4)] + ITER, plot=("column", "||dx||_inf", "log"))

# ---------------------------------------------------------------- 7
add(7, "Gram-Schmidt", "approx_gram_schmidt", "gram_schmidt",
    [MAT("1 1 0\n1 0 1\n0 1 1"), ("modified", "Modified Gram-Schmidt", "bool", True)])
add(7, "QR factorisation (Householder)", "approx_qr_factorization", "qr_factorization",
    [MAT("12 -51 4\n6 167 -68\n-4 24 -41"), ("b", "b  (optional, least squares)", "opt_vec", "")])
add(7, "Singular value decomposition", "approx_svd", "svd",
    [MAT("3 2 2\n2 3 -2"), ("k", "Rank-k approximation  (optional)", "opt_int", ""),
     ("b", "b  (optional, least squares)", "opt_vec", "")])

# ---------------------------------------------------------------- 8
add(8, "Gradient descent", "opt_gradient_descent", "gradient_descent",
    [("f", "f(x, y)", "expr", "(x - 1)^2 + 2(y + 2)^2"), ("x0", "Start point", "vec", "0 0"),
     ("variables", "Variables", "str", "x y"), ("alpha0", "Initial step alpha", "num", "0.25"),
     TOL("1e-6"), MAXIT("1000"), ("backtracking", "Backtracking line search", "bool", True)],
    plot=("column", "||grad f||", "log"))
EIG = [("x0", "Start vector  (empty = ones)", "opt_vec", "1 1"), TOL("1e-8"), MAXIT("500")]
add(8, "Power method", "eig_power_method", "power_method",
    [MAT("2 1\n1 3")] + EIG + [("rayleigh", "Use Rayleigh quotient", "bool", False)],
    plot=("column", "lambda_k", "linear"))
add(8, "Inverse power method", "eig_inverse_power_method", "inverse_power_method",
    [MAT("2 1\n1 3"), ("shift", "Shift q", "num", "0")] + EIG,
    plot=("column", "lambda_k = q + 1/mu", "linear"))
