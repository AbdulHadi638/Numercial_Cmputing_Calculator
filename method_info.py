"""
method_info.py - the plain-language explanation shown in the
"Method (formulas)" tab for every method in the menu.

No numerical code here.  Each entry (keyed by the menu name) has
    what     - one or two sentences: what the method does
    formula  - the key formula(s)
    steps    - how it works, step by step
    notes    - when it works, when it stops, what to watch out for
"""

INFO = {
    # ------------------------------------------------------------ 1. errors
    "Machine epsilon": dict(
        what="Finds the smallest number eps that the computer can still add to 1 and "
             "notice a difference. It measures how precise floating-point numbers are.",
        formula="eps = smallest 2^(-k) such that  fl(1 + eps) > 1\n"
                "unit round-off  u = eps / 2",
        steps=["Start with eps = 1.",
               "Keep halving eps while 1 + eps/2 is still bigger than 1.",
               "When 1 + eps/2 rounds back to exactly 1, the current eps is the answer."],
        notes="Double precision: eps = 2^-52 ≈ 2.22e-16 (about 16 digits).\n"
              "Single precision: eps = 2^-23 ≈ 1.19e-7 (about 7 digits)."),

    "IEEE-754 representation": dict(
        what="Shows how a number is stored in the computer as sign, exponent and "
             "mantissa bits, and how much error that storage introduces.",
        formula="x = (-1)^s × (1.f)₂ × 2^(e - bias)\n"
                "double: 1 + 11 + 52 bits, bias 1023\n"
                "single: 1 +  8 + 23 bits, bias 127",
        steps=["Write the sign bit s (0 = positive, 1 = negative).",
               "Store the exponent e with the bias added.",
               "Store the fraction bits f of the normalised mantissa 1.f.",
               "Compare the stored value with the typed value to get the representation error."],
        notes="Numbers like 0.1 have no exact binary form, so they are rounded "
              "(0.1 is stored with an error of about 5.6e-18)."),

    "Chopping and rounding": dict(
        what="Stores a number with only n significant digits, by cutting off "
             "(chopping) or by rounding, and compares the two errors.",
        formula="x = 0.d₁d₂…dₙdₙ₊₁… × 10^e\n"
                "chopping: keep d₁…dₙ          relative error ≤ 10^(1-n)\n"
                "rounding: round at digit n     relative error ≤ 0.5 × 10^(1-n)",
        steps=["Write x in normalised form 0.d₁d₂… × 10^e.",
               "Chopping: drop every digit after the n-th.",
               "Rounding: round the n-th digit using the next digit.",
               "Compute the absolute and relative error of each."],
        notes="Rounding is always at least as accurate as chopping."),

    "Round-off accumulation": dict(
        what="Adds the same number many times and shows how tiny rounding errors "
             "pile up into a visible error.",
        formula="running sum  S_k = S_(k-1) + value\n"
                "error = S_k - k × value",
        steps=["Add the value to a running sum, again and again.",
               "After selected steps, compare the sum with k × value.",
               "The difference is the accumulated round-off error."],
        notes="0.1 is not exact in binary, so adding it 10 times does not give exactly 1."),

    "Absolute and relative error": dict(
        what="Measures how far an approximation is from the exact value.",
        formula="absolute error   E_a = |x - x*|\n"
                "relative error   E_r = |x - x*| / |x|\n"
                "percentage error = 100 × E_r\n"
                "x* has n correct significant digits if E_r ≤ 5 × 10^(-n)",
        steps=["Subtract the approximation from the exact value.",
               "Divide by the exact value for the relative error.",
               "Use the relative error to count the correct significant digits."],
        notes="The exact value must not be 0 (the relative error would be undefined)."),

    "Error propagation": dict(
        what="Shows how an error in the input x carries through to the output f(x).",
        formula="|f(x + Δx) - f(x)| ≈ |f'(x)| × |Δx|\n"
                "condition number  κ = |x f'(x) / f(x)|",
        steps=["Compute f'(x) exactly.",
               "Estimate the output error as |f'(x)| × Δx.",
               "Compare with the actual change f(x ± Δx) - f(x).",
               "κ tells how much the relative error is magnified."],
        notes="κ small (< 10): well-conditioned.  κ large: small input errors become "
              "large output errors."),

    "Taylor series": dict(
        what="Approximates f(x) by a polynomial built from the derivatives of f at "
             "a point a, and bounds the truncation error.",
        formula="Pₙ(x) = Σ_(k=0..n) f⁽ᵏ⁾(a) / k! × (x - a)^k\n"
                "Rₙ(x) = f⁽ⁿ⁺¹⁾(ξ) / (n+1)! × (x - a)^(n+1),  ξ between a and x",
        steps=["Compute f(a), f'(a), f''(a), … up to degree n.",
               "Add the terms one by one; the table shows each partial sum.",
               "Bound the error using the largest |f⁽ⁿ⁺¹⁾| between a and x."],
        notes="The closer x is to a, and the higher n, the smaller the error."),

    # ------------------------------------------------------------ 2. roots
    "Bisection": dict(
        what="Finds a root of f(x) = 0 by repeatedly halving an interval [a, b] "
             "where f changes sign.",
        formula="x_k = (a + b) / 2\n"
                "if f(a) f(x_k) < 0 :  b = x_k    else :  a = x_k\n"
                "error ≤ (b - a) / 2^(k+1)",
        steps=["Check that f(a) and f(b) have opposite signs.",
               "Take the midpoint x_k.",
               "Keep the half where the sign change is.",
               "Repeat until the interval is shorter than TOL."],
        notes="Always converges if f is continuous and changes sign, but slowly "
              "(one binary digit per step).\nStops when |b - a| ≤ TOL or MAXIT is reached."),

    "Fixed-point iteration": dict(
        what="Rewrites f(x) = 0 as x = g(x) and keeps applying g until x stops changing.",
        formula="x_(k+1) = g(x_k)",
        steps=["Choose a rearrangement x = g(x) and a start value x₀.",
               "Compute x₁ = g(x₀), x₂ = g(x₁), …",
               "Stop when two successive values differ by less than TOL."],
        notes="Converges if |g'(x)| < 1 near the root; the smaller |g'|, the faster.\n"
              "If |g'| > 1 it diverges; try another rearrangement."),

    "Newton-Raphson": dict(
        what="Finds a root by following the tangent line of f down to the x-axis.",
        formula="x_(k+1) = x_k - f(x_k) / f'(x_k)",
        steps=["Start from a guess x₀.",
               "Draw the tangent at x_k; where it crosses zero is x_(k+1).",
               "Repeat until |x_(k+1) - x_k| < TOL."],
        notes="Very fast near the root (quadratic: correct digits roughly double each step).\n"
              "Fails if f'(x_k) = 0, and can diverge from a bad start.\n"
              "f'(x) is computed exactly unless you type it yourself."),

    "Secant": dict(
        what="Like Newton's method, but uses the slope of the line through the last "
             "two points instead of the derivative.",
        formula="x_(k+1) = x_k - f(x_k) (x_k - x_(k-1)) / (f(x_k) - f(x_(k-1)))",
        steps=["Start from two guesses x₋₁ and x₀.",
               "Draw the line through the last two points; where it crosses zero is the next x.",
               "Repeat until |x_(k+1) - x_k| ≤ TOL."],
        notes="No derivative needed. Order ≈ 1.618 (between bisection and Newton).\n"
              "Breaks down if f(x_k) = f(x_(k-1))."),

    "Compare root-finding methods": dict(
        what="Solves the same equation f(x) = 0 with several methods and compares "
             "their accuracy and number of iterations.",
        formula="Bisection on [a, b]\n"
                "Secant from x₋₁ = a, x₀ = b\n"
                "Newton-Raphson from (a + b)/2\n"
                "Fixed point from (a + b)/2  (if g is given)",
        steps=["Find a very accurate reference root with SciPy (brentq).",
               "Run each method with the same tolerance.",
               "Table: root, iterations, |f(root)| and error of each method.",
               "Plot: error per iteration (log scale) for every method."],
        notes="Typical result: Newton needs the fewest iterations, bisection the most."),

    "Bolzano's theorem": dict(
        what="Checks whether a root is guaranteed to exist in [a, b].",
        formula="f continuous on [a, b] and f(a) f(b) < 0\n"
                "⇒  there is a c in (a, b) with f(c) = 0",
        steps=["Evaluate f(a) and f(b).",
               "If their product is negative, a root exists."],
        notes="If f(a) f(b) > 0 the theorem says nothing: there may be no root, or an "
              "even number of roots."),

    "Intermediate value theorem": dict(
        what="Checks that f takes a given value k somewhere in [a, b], and finds that point.",
        formula="f continuous on [a, b] and k between f(a) and f(b)\n"
                "⇒  there is a c in [a, b] with f(c) = k",
        steps=["Check that k lies between f(a) and f(b).",
               "Locate c by bisection on g(x) = f(x) - k."],
        notes="Bolzano's theorem is the special case k = 0."),

    "Incremental search": dict(
        what="Scans an interval in small steps to find every sub-interval that "
             "contains a root.",
        formula="split [a, b] into n parts  x_i = a + i (b - a)/n\n"
                "bracket where  f(x_i) f(x_(i+1)) ≤ 0",
        steps=["Evaluate f at every grid point.",
               "Mark each sub-interval where the sign changes.",
               "Use each bracket as the start interval for bisection or secant."],
        notes="Can miss two roots that lie inside the same small sub-interval; "
              "use a larger n to be safe."),

    "Rolle's theorem": dict(
        what="If f has the same value at both ends of [a, b], there is a point in "
             "between where the tangent is horizontal. The calculator finds that point.",
        formula="f continuous on [a, b], differentiable on (a, b), f(a) = f(b)\n"
                "⇒  there is a c in (a, b) with f'(c) = 0",
        steps=["Check that f(a) = f(b).",
               "Compute f'(x) exactly.",
               "Scan (a, b) for sign changes of f'(x).",
               "Refine each one with bisection to get c."],
        notes="If f(a) ≠ f(b) the theorem does not apply (use the Mean Value Theorem).\n"
              "The plot shows the horizontal tangent at c."),

    "Mean value theorem": dict(
        what="Somewhere in (a, b) the tangent to f is parallel to the straight line "
             "joining the two end points. The calculator finds that point.",
        formula="f continuous on [a, b], differentiable on (a, b)\n"
                "⇒  there is a c in (a, b) with\n"
                "    f'(c) = (f(b) - f(a)) / (b - a)",
        steps=["Compute the slope of the secant: (f(b) - f(a)) / (b - a).",
               "Compute f'(x) exactly.",
               "Find every c where f'(c) equals that slope (scan + bisection)."],
        notes="Rolle's theorem is the special case f(a) = f(b) (slope 0).\n"
              "The plot shows the secant and the parallel tangent at c."),

    # ------------------------------------------------------------ 3. interpolation
    "Lagrange interpolation": dict(
        what="Builds the polynomial that passes exactly through all data points and "
             "uses it to estimate y at a new x.",
        formula="p(x) = Σ y_i L_i(x)\n"
                "L_i(x) = Π_(j≠i) (x - x_j) / (x_i - x_j)",
        steps=["For each data point compute the basis value L_i(x).",
               "Multiply by y_i and add everything up.",
               "If f(x) is given, the true value and the error are also shown."],
        notes="n points give a polynomial of degree n - 1. The x values must be distinct."),

    "Direct method (polynomial)": dict(
        what="Finds the interpolating polynomial by solving directly for its "
             "coefficients a₀, a₁, a₂, …",
        formula="p(x) = a₀ + a₁x + a₂x² + … + aₙxⁿ\n"
                "p(xᵢ) = yᵢ for each point  →  V a = y\n"
                "V = [ 1  xᵢ  xᵢ²  …  xᵢⁿ ]   (Vandermonde matrix)",
        steps=["Choose the n + 1 data points closest to x (n = degree).",
               "Write one equation p(xᵢ) = yᵢ for each point.",
               "Solve the linear system for a₀ … aₙ.",
               "Substitute x into p(x)."],
        notes="n = 1 linear, n = 2 quadratic, n = 3 cubic.\n"
              "Gives the same polynomial as Lagrange (the interpolating polynomial is unique)."),

    "Inverse Lagrange interpolation": dict(
        what="The reverse question: given a y value, estimate the x where the data "
             "reaches it. The roles of x and y are swapped in the Lagrange formula.",
        formula="x(y*) = Σ x_i L_i(y*)\n"
                "L_i(y*) = Π_(j≠i) (y* - y_j) / (y_i - y_j)",
        steps=["Treat the y values as the nodes and the x values as the data.",
               "Compute each L_i at the target y*.",
               "x(y*) = Σ x_i L_i(y*)."],
        notes="The y values must be distinct. It is reliable only when y is steadily "
              "increasing or decreasing (one x for each y)."),

    "Newton forward differences": dict(
        what="Interpolation for equally spaced x values, built from a forward "
             "difference table. Best near the start of the table.",
        formula="s = (x - x₀) / h\n"
                "p(x) = y₀ + s Δy₀ + s(s-1)/2! Δ²y₀ + s(s-1)(s-2)/3! Δ³y₀ + …\n"
                "Δy_i = y_(i+1) - y_i",
        steps=["Build the difference table Δy, Δ²y, Δ³y, …",
               "Take the top diagonal Δᵏy₀.",
               "Compute s and add the terms."],
        notes="The x values must be equally spaced with step h."),

    "Newton backward differences": dict(
        what="Interpolation for equally spaced x values, built from a backward "
             "difference table. Best near the end of the table.",
        formula="s = (x - xₙ) / h\n"
                "p(x) = yₙ + s ∇yₙ + s(s+1)/2! ∇²yₙ + s(s+1)(s+2)/3! ∇³yₙ + …\n"
                "∇y_i = y_i - y_(i-1)",
        steps=["Build the difference table ∇y, ∇²y, ∇³y, …",
               "Take the bottom diagonal ∇ᵏyₙ.",
               "Compute s and add the terms."],
        notes="Gives the same polynomial as the forward form; only the starting point differs."),

    "Hermite interpolation": dict(
        what="Builds a polynomial that matches both the values y and the slopes y' "
             "at every data point.",
        formula="nodes doubled:  z = x₀, x₀, x₁, x₁, …\n"
                "f[zᵢ, zᵢ] = f'(xᵢ)   (repeated node uses the derivative)\n"
                "H(x) = f[z₀] + f[z₀,z₁](x - z₀) + f[z₀,z₁,z₂](x - z₀)(x - z₁) + …",
        steps=["Write every x twice in the list z.",
               "Build the divided difference table; where two z's are equal, use y'.",
               "Take the top row as the coefficients.",
               "Evaluate H(x) with nested multiplication."],
        notes="n points give a polynomial of degree 2n - 1.\n"
              "Give the y' values, or f(x) so the derivatives can be computed."),

    "Cubic spline": dict(
        what="Joins the data points with a separate cubic on each interval, so that "
             "the curve is smooth (equal slope and curvature at every point).",
        formula="S_i(x) = a_i + b_i (x - x_i) + c_i (x - x_i)² + d_i (x - x_i)³\n"
                "natural:  S''(x₀) = S''(xₙ) = 0\n"
                "clamped:  S'(x₀), S'(xₙ) given",
        steps=["Set up a tridiagonal linear system for the c_i.",
               "Solve it, then compute b_i and d_i from the c_i.",
               "Evaluate the cubic of the interval that contains x."],
        notes="Avoids the wild wiggles of one high-degree polynomial through many points."),

    "Exponential fit  y = a e^(bx)": dict(
        what="Finds the exponential curve that best fits the data in the least-squares sense.",
        formula="ln y = ln a + b x   (a straight line in x and ln y)\n"
                "normal equations:\n"
                "[ n     Σx  ] [ln a]   [ Σ ln y   ]\n"
                "[ Σx    Σx² ] [ b  ] = [ Σ x ln y ]",
        steps=["Take ln of every y.",
               "Fit a straight line to (x, ln y) with the normal equations.",
               "Convert back: a = e^(ln a)."],
        notes="Every y must be positive. R² close to 1 means a good fit."),

    "Power fit  y = a x^b": dict(
        what="Finds the power curve that best fits the data in the least-squares sense.",
        formula="ln y = ln a + b ln x   (a straight line in ln x and ln y)",
        steps=["Take ln of every x and every y.",
               "Fit a straight line to (ln x, ln y) with the normal equations.",
               "Convert back: a = e^(ln a)."],
        notes="Every x and y must be positive. R² close to 1 means a good fit."),

    # ------------------------------------------------------------ 4. integration
    "Midpoint rule": dict(
        what="Approximates the area under f by rectangles whose height is f at the "
             "middle of each sub-interval.",
        formula="h = (b - a) / n,   m_i = a + (i + ½) h\n"
                "∫ f dx ≈ h [ f(m₀) + f(m₁) + … + f(mₙ₋₁) ]",
        steps=["Split [a, b] into n equal parts.",
               "Evaluate f at each midpoint.",
               "Add them up and multiply by h."],
        notes="Error O(h²): halving h divides the error by about 4."),

    "Trapezoidal rule": dict(
        what="Approximates the area under f by trapezoids (straight lines between points).",
        formula="h = (b - a) / n\n"
                "∫ f dx ≈ h/2 [ f₀ + 2f₁ + 2f₂ + … + 2fₙ₋₁ + fₙ ]",
        steps=["Split [a, b] into n equal parts.",
               "Weight the two end points by 1 and every inner point by 2.",
               "Multiply the weighted sum by h/2."],
        notes="Error O(h²). Exact for straight lines."),

    "Simpson's 1/3 rule": dict(
        what="Fits a parabola through every pair of sub-intervals and integrates it.",
        formula="h = (b - a) / n,   n even\n"
                "∫ f dx ≈ h/3 [ f₀ + 4f₁ + 2f₂ + 4f₃ + … + 4fₙ₋₁ + fₙ ]",
        steps=["Split [a, b] into an even number n of parts.",
               "Weights 1, 4, 2, 4, …, 2, 4, 1.",
               "Multiply the weighted sum by h/3."],
        notes="Error O(h⁴): halving h divides the error by about 16. Exact for cubics."),

    "Simpson's 3/8 rule": dict(
        what="Fits a cubic through every three sub-intervals and integrates it.",
        formula="h = (b - a) / n,   n a multiple of 3\n"
                "∫ f dx ≈ 3h/8 [ f₀ + 3f₁ + 3f₂ + 2f₃ + 3f₄ + … + 3fₙ₋₁ + fₙ ]",
        steps=["Split [a, b] into n parts, n a multiple of 3.",
               "Weights 1, 3, 3, 2, 3, 3, 2, …, 3, 3, 1.",
               "Multiply the weighted sum by 3h/8."],
        notes="Error O(h⁴), like Simpson's 1/3 rule."),

    "Gauss-Legendre quadrature": dict(
        what="Uses a few specially chosen points and weights instead of equal spacing, "
             "which gives very high accuracy with few function evaluations.",
        formula="∫₋₁¹ f(t) dt ≈ Σ wᵢ f(tᵢ)   (tᵢ = roots of the Legendre polynomial Pₙ)\n"
                "for [a, b]:  x = (b - a)/2 · t + (a + b)/2,   dx = (b - a)/2 dt",
        steps=["Compute the n nodes tᵢ and weights wᵢ.",
               "Map them from [-1, 1] to [a, b].",
               "Add wᵢ f(xᵢ) and multiply by (b - a)/2.",
               "With panels > 1, do this on each piece and add."],
        notes="n points are exact for polynomials of degree ≤ 2n - 1."),

    "Gauss-Hermite quadrature": dict(
        what="Gaussian quadrature for integrals over the whole real line that contain "
             "the factor e^(-x²).",
        formula="∫₋∞^∞ e^(-x²) f(x) dx ≈ Σ wᵢ f(xᵢ)\n"
                "xᵢ = roots of the Hermite polynomial Hₙ",
        steps=["Type only f(x); the weight e^(-x²) is built in.",
               "Compute the n nodes xᵢ and weights wᵢ.",
               "Add wᵢ f(xᵢ)."],
        notes="Exact for polynomials f of degree ≤ 2n - 1.\n"
              "Example: f = x² gives √π / 2 exactly with n = 2."),

    "Gauss-Laguerre quadrature": dict(
        what="Gaussian quadrature for integrals from 0 to ∞ that contain the factor e^(-x).",
        formula="∫₀^∞ e^(-x) f(x) dx ≈ Σ wᵢ f(xᵢ)\n"
                "xᵢ = roots of the Laguerre polynomial Lₙ",
        steps=["Type only f(x); the weight e^(-x) is built in.",
               "Compute the n nodes xᵢ and weights wᵢ.",
               "Add wᵢ f(xᵢ)."],
        notes="Exact for polynomials f of degree ≤ 2n - 1.\n"
              "Example: f = x³ gives 3! = 6 exactly with n = 2."),

    "Compare integration rules": dict(
        what="Computes the same integral with every rule and compares their errors.",
        formula="Midpoint, Trapezoidal, Simpson 1/3, Simpson 3/8 (all with n sub-intervals)\n"
                "and 3-point Gauss-Legendre",
        steps=["Compute an accurate reference value with SciPy (quad).",
               "Apply every rule with the same n.",
               "Table: value, error and number of function evaluations.",
               "Bar chart: error of each rule (shorter bar = more accurate)."],
        notes="n must be a multiple of 6 so that both Simpson rules can be used."),

    # ------------------------------------------------------------ 5. ODEs
    "Central difference": dict(
        what="Approximates the derivative f'(x) using the points just to the left and "
             "right of x.",
        formula="f'(x) ≈ [ f(x + h) - f(x - h) ] / (2h)\n"
                "error = -(h²/6) f‴(ξ)   →   O(h²)",
        steps=["Evaluate f at x + h and at x - h.",
               "Divide their difference by 2h.",
               "Repeat with h/2, h/4, … (the table) and compare with the exact derivative."],
        notes="Second order: halving h divides the error by about 4.\n"
              "Do not make h too small: round-off error then grows again."),

    "Runge-Kutta 2 (RK2)": dict(
        what="Solves y' = f(t, y) step by step. Each step averages the slope at the "
             "start and an estimated slope at the end (a second-order Runge-Kutta method).",
        formula="k₁ = f(t_k, y_k)\n"
                "k₂ = f(t_k + h, y_k + h k₁)\n"
                "y_(k+1) = y_k + h/2 (k₁ + k₂)",
        steps=["Start from y(t₀) = y₀.",
               "k₁: slope at the start of the step.",
               "k₂: slope at the end, using an Euler guess.",
               "Step forward with the average of k₁ and k₂.",
               "Repeat until t reaches T."],
        notes="Global error O(h²): halving h divides the error by about 4.\n"
              "Works for systems too: write y1' and y2' as  f1; f2."),

    # ------------------------------------------------------------ 6. linear algebra
    "Gaussian elimination": dict(
        what="Solves Ax = b by turning A into an upper-triangular matrix with row "
             "operations, then solving from the bottom up.",
        formula="multiplier  m_ik = a_ik / a_kk\n"
                "Row_i ← Row_i - m_ik × Row_k\n"
                "back substitution:  x_i = (b_i - Σ_(j>i) a_ij x_j) / a_ii",
        steps=["For each column k, eliminate the entries below the pivot a_kk.",
               "Repeat until the matrix is upper triangular.",
               "Solve for x from the last row upwards."],
        notes="No pivoting: fails if a pivot is 0, and is inaccurate if a pivot is tiny."),

    "Partial pivoting": dict(
        what="Gaussian elimination that first swaps rows so that the largest number "
             "in the column becomes the pivot.",
        formula="pivot row p = row with the largest |a_ik|, i ≥ k\n"
                "swap Row_k ↔ Row_p, then eliminate as usual",
        steps=["In column k, find the entry with the largest absolute value.",
               "Swap that row to the pivot position.",
               "Eliminate below the pivot.",
               "Back substitution."],
        notes="Avoids zero pivots and keeps multipliers |m| ≤ 1, which reduces round-off."),

    "Scaled partial pivoting": dict(
        what="Like partial pivoting, but compares each candidate pivot to the "
             "largest number in its own row.",
        formula="scale factor  s_i = max_j |a_ij|\n"
                "pivot row p = row with the largest |a_ik| / s_i",
        steps=["Compute the scale factor of every row once.",
               "In column k, choose the row with the largest ratio |a_ik| / s_i.",
               "Swap, eliminate, then back substitution."],
        notes="Better than partial pivoting when the rows have very different sizes."),

    "Complete pivoting": dict(
        what="Chooses the largest number in the whole remaining sub-matrix as the "
             "pivot, swapping both rows and columns.",
        formula="pivot (p, q) = position of the largest |a_ij|, i, j ≥ k\n"
                "swap Row_k ↔ Row_p and Column_k ↔ Column_q",
        steps=["Find the largest entry in the remaining sub-matrix.",
               "Swap its row and column into the pivot position.",
               "Column swaps reorder the unknowns, so keep track of the order.",
               "Eliminate, back substitute, then put x back in the original order."],
        notes="The most stable choice, but the most work."),

    "Condition number": dict(
        what="Measures how sensitive the solution of Ax = b is to small changes in "
             "the data.",
        formula="κ(A) = ||A|| × ||A⁻¹||\n"
                "relative change in x ≤ κ(A) × relative change in b\n"
                "digits lost ≈ log₁₀ κ(A)",
        steps=["Compute A⁻¹.",
               "Compute the 1-, ∞- and 2-norms of A and A⁻¹.",
               "Multiply to get κ in each norm.",
               "Optional: change b slightly and compare how much x changes."],
        notes="κ near 1: well-conditioned.  κ very large: ill-conditioned (small "
              "changes in b give large changes in x)."),

    "LU decomposition": dict(
        what="Factors A into a lower-triangular L and an upper-triangular U, so that "
             "systems with A can be solved by two easy triangular solves.",
        formula="P A = L U   (P = row swaps from partial pivoting)\n"
                "solve  L y = P b  (forward),  then  U x = y  (backward)",
        steps=["Do Gaussian elimination; U is the final upper-triangular matrix.",
               "Store each multiplier m_ik in L (L has 1s on its diagonal).",
               "Record the row swaps in P.",
               "If b is given, solve Ly = Pb and then Ux = y."],
        notes="Factor once, then solve quickly for many right-hand sides b."),

    "Cholesky factorisation": dict(
        what="Factors a symmetric positive definite matrix as A = L Lᵀ, about twice "
             "as fast as LU.",
        formula="l_jj = √( a_jj - Σ_(k<j) l_jk² )\n"
                "l_ij = ( a_ij - Σ_(k<j) l_ik l_jk ) / l_jj,   i > j",
        steps=["Work column by column.",
               "Compute the diagonal entry l_jj, then the entries below it.",
               "If b is given, solve L y = b and then Lᵀ x = y."],
        notes="A must be symmetric (A = Aᵀ) and positive definite; otherwise a square "
              "root of a negative number appears and the method stops."),

    "Jacobi iteration": dict(
        what="Solves Ax = b by repeatedly solving each equation for its own unknown, "
             "using the values from the previous step.",
        formula="x_i⁽ᵏ⁺¹⁾ = ( b_i - Σ_(j≠i) a_ij x_j⁽ᵏ⁾ ) / a_ii",
        steps=["Start from x⁽⁰⁾ (zeros if empty).",
               "Compute every new x_i using only the old values.",
               "Repeat until the largest change ||x⁽ᵏ⁺¹⁾ - x⁽ᵏ⁾||∞ < TOL."],
        notes="Converges if A is strictly diagonally dominant (or, in general, if the "
              "spectral radius ρ < 1; it is shown in the result)."),

    "Gauss-Seidel iteration": dict(
        what="Like Jacobi, but uses each new value as soon as it is computed.",
        formula="x_i⁽ᵏ⁺¹⁾ = ( b_i - Σ_(j<i) a_ij x_j⁽ᵏ⁺¹⁾ - Σ_(j>i) a_ij x_j⁽ᵏ⁾ ) / a_ii",
        steps=["Start from x⁽⁰⁾ (zeros if empty).",
               "Update x₁, then use the new x₁ to update x₂, and so on.",
               "Repeat until the largest change < TOL."],
        notes="Usually converges about twice as fast as Jacobi. Same convergence "
              "conditions (diagonal dominance, ρ < 1)."),

    # ------------------------------------------------------------ 7. best approximation
    "Gram-Schmidt": dict(
        what="Turns the columns of A into orthonormal vectors (perpendicular, length 1), "
             "giving A = Q R.",
        formula="v_j = a_j - Σ_(i<j) (q_i · a_j) q_i\n"
                "q_j = v_j / ||v_j||,   r_ij = q_i · a_j,   r_jj = ||v_j||",
        steps=["Take the next column a_j.",
               "Subtract its components along all previous q_i.",
               "Normalise what is left to get q_j.",
               "Modified version: subtract one component at a time (more stable)."],
        notes="The columns of A must be linearly independent."),

    "QR factorisation (Householder)": dict(
        what="Factors A = Q R (Q orthogonal, R upper triangular) using reflections; "
             "used to solve least-squares problems.",
        formula="Householder reflection  H = I - 2 v vᵀ  (zeros a column below the diagonal)\n"
                "R = Hₙ … H₂ H₁ A,   Q = H₁ H₂ … Hₙ\n"
                "least squares:  R x = Qᵀ b",
        steps=["For each column, build the reflection that zeros it below the diagonal.",
               "Apply it to A (which becomes R) and accumulate Q.",
               "If b is given, solve R x = Qᵀ b by back substitution."],
        notes="More accurate than the normal equations for least squares."),

    "Singular value decomposition": dict(
        what="Factors any matrix as A = U Σ Vᵀ. The singular values σ show how much A "
             "stretches space in each direction.",
        formula="σ_i = √λ_i,  λ_i = eigenvalues of AᵀA\n"
                "v_i = eigenvectors of AᵀA,   u_i = A v_i / σ_i\n"
                "rank-k approximation  A_k = Σ_(i≤k) σ_i u_i v_iᵀ",
        steps=["Compute the eigenvalues and eigenvectors of AᵀA.",
               "σ_i = square roots of the eigenvalues (largest first).",
               "u_i = A v_i / σ_i.",
               "Optional: rank-k approximation, or the least-squares solution x = A⁺ b."],
        notes="rank = number of non-zero σ.  κ₂ = σ_max / σ_min.\n"
              "‖A - A_k‖₂ = σ_(k+1): the best possible rank-k approximation."),

    # ------------------------------------------------------------ 8. optimisation / eigen
    "Gradient descent": dict(
        what="Finds a minimum of f by repeatedly stepping downhill, in the direction "
             "opposite to the gradient.",
        formula="x_(k+1) = x_k - α ∇f(x_k)\n"
                "backtracking: halve α until  f(x - α∇f) ≤ f(x) - 10⁻⁴ α ||∇f||²",
        steps=["Start from x₀.",
               "Compute the gradient ∇f (exact partial derivatives).",
               "Choose the step α (halved until f really decreases).",
               "Step downhill; stop when ||∇f|| < TOL."],
        notes="Works for one variable (Variables = x) or several (x y).\n"
              "Without backtracking, too large an α makes it diverge."),

    "Power method": dict(
        what="Finds the largest eigenvalue (in absolute value) of A and its "
             "eigenvector by multiplying a vector by A again and again.",
        formula="y = A x_k\n"
                "λ_k = y_p  (the entry where x_k = 1)\n"
                "x_(k+1) = y / (largest entry of y)",
        steps=["Start from x₀ (ones if empty), scaled so its largest entry is 1.",
               "Multiply by A.",
               "The scaling factor approaches the dominant eigenvalue λ₁.",
               "Repeat until x stops changing (change < TOL)."],
        notes="Speed depends on |λ₂ / λ₁|: the closer to 1, the slower.\n"
              "Rayleigh quotient option: λ = xᵀAx / xᵀx (faster for symmetric A)."),

    "Inverse power method": dict(
        what="Finds the eigenvalue of A closest to a chosen shift q (the smallest one "
             "when q = 0), together with its eigenvector.",
        formula="solve (A - qI) y = x_k\n"
                "μ_k → 1 / (λ - q)   ⇒   λ = q + 1/μ_k\n"
                "x_(k+1) = y / (largest entry of y)",
        steps=["Factor A - qI once (LU).",
               "Each step: solve (A - qI) y = x and scale y.",
               "λ = q + 1/μ, where μ is the scaling factor.",
               "Repeat until x stops changing."],
        notes="It is the power method applied to (A - qI)⁻¹.\n"
              "q must not be exactly an eigenvalue (A - qI would be singular)."),
}
