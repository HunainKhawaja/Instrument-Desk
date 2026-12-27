"""The menu, example inputs, and short teaching notes for each method."""
from methods import (
    bisection, fixed_point, newton_raphson, secant, error_analysis,
    floating_point, rounding_chopping, lagrange, newton_interpolation,
    cubic_spline, polynomial_fit, midpoint, trapezoidal, simpson_one_third,
    simpson_three_eighths, newton_cotes, gaussian_quadrature,
    forward_difference, backward_difference, central_difference,
    runge_kutta_2, runge_kutta_4, gaussian_elimination, lu_factorization,
    cholesky, jacobi, gauss_seidel, conditioning, least_squares,
    gram_schmidt, qr_factorization, svd, golden_section,
    gradient_descent, power_method, inverse_power,
)


def field(name, label, default, kind="number", **options):
    return {"name": name, "label": label, "default": default, "kind": kind, **options}


TOLERANCE = field("tolerance", "Tolerance", 0.000001, format="%.1e", min_value=1e-14, max_value=1.0)
ITERATIONS = field("max_iterations", "Iteration limit", 100, "integer", min_value=1, max_value=5000)
F = field("f", "Function f(x)", "x^3 - x - 2", "function")
ROOT_BOUNDS = [field("a", "Lower bound a", 1.0), field("b", "Upper bound b", 2.0)]
ROOT_SETTINGS = [TOLERANCE, ITERATIONS]
POINTS = [field("x", "x values", "0, 1, 2, 3", "vector"), field("y", "y values", "1, 2, 5, 10", "vector")]
TARGET = field("target", "Evaluate at x", 1.5)
INTEGRAL = [field("f", "Function f(x)", "x^2", "function"), field("a", "Lower limit a", 0.0), field("b", "Upper limit b", 1.0)]
N = field("n", "Subintervals n", 12, "integer", min_value=1, max_value=10000)
DIFFERENCE = [field("f", "Function f(x)", "sin(x)", "function"), field("x", "Evaluate at x", 1.0), field("h", "Step size h", 0.001, format="%.6f", min_value=1e-12)]
ODE = [field("f", "dy/dx = f(x, y)", "x + y", "ode_function"), field("x0", "Initial x", 0.0), field("y0", "Initial y", 1.0), field("end", "Final x", 1.0), field("h", "Step size h", 0.1, min_value=1e-9, format="%.6f")]
A = field("A", "Matrix A", "4, 1, 1\n1, 5, 2\n1, 2, 6", "matrix")
B = field("b", "Vector b", "6, 8, 9", "vector")
RECTANGULAR = field("A", "Matrix A (columns are vectors)", "1, 1\n1, 2\n1, 3", "matrix")
EIGEN = [field("A", "Matrix A", "4, 1\n1, 3", "matrix"), field("start", "Starting vector", "1, 0", "vector")]
OPT = field("f", "Objective f(x)", "(x - 2)^2 + 1", "function")


def entry(title, group, kind, module, fields, formula, explanation, assumption):
    return {"title": title, "group": group, "kind": kind, "solve": module.solve,
            "fields": fields, "formula": formula, "explanation": explanation,
            "assumption": assumption, "file": module.__name__.replace(".", "/") + ".py"}


CATALOG = {
    "bisection": entry("Bisection", "01 / Root finding", "root", bisection,
        [F, *ROOT_BOUNDS, *ROOT_SETTINGS], r"c = \frac{a+b}{2}",
        "Halve a bracket, keep the side containing a sign change, and repeat.",
        "f must be continuous on [a,b], with opposite signs at the endpoints. The interval bound is a root-location bound only under these assumptions."),
    "fixed_point": entry("Fixed-point iteration", "01 / Root finding", "fixed", fixed_point,
        [field("g", "Rearrangement g(x)", "(x + 2)^(1/3)", "function"), field("x0", "Starting x", 1.5), *ROOT_SETTINGS],
        r"x_{k+1} = g(x_k)", "Rearrange f(x)=0 into x=g(x), then repeatedly substitute the latest value.",
        "The rearrangement matters. A contraction, such as |g′(x)|<1 near the fixed point, supports local convergence. The app measures |g(x)-x|."),
    "newton_raphson": entry("Newton–Raphson", "01 / Root finding", "root", newton_raphson,
        [F, field("derivative", "Derivative f′(x)", "3*x^2 - 1", "function"), field("x0", "Starting x", 1.5), *ROOT_SETTINGS],
        r"x_{k+1}=x_k-\frac{f(x_k)}{f'(x_k)}", "Use the tangent at the current estimate to predict the next root.",
        "Enter the correct derivative. A zero derivative or a poor starting value can cause failure."),
    "secant": entry("Secant", "01 / Root finding", "root", secant,
        [F, field("x0", "First estimate", 1.0), field("x1", "Second estimate", 2.0), *ROOT_SETTINGS],
        r"x_{k+1}=x_k-\frac{f(x_k)(x_k-x_{k-1})}{f(x_k)-f(x_{k-1})}",
        "Estimate a slope from two points, without entering a derivative.", "Starting values must differ. Equal function values cause a zero denominator; convergence is not guaranteed."),
    "error_analysis": entry("Error analysis", "02 / Arithmetic & errors", "arithmetic", error_analysis,
        [field("reference", "Reference value", 3.141592653589793), field("approximate", "Approximate value", 3.14)],
        r"E_a=|x-\hat{x}|,\qquad E_r=\frac{E_a}{|x|}", "Compare an approximation with a supplied reference.", "Relative error is undefined when the reference is zero. A residual and a true error are different quantities."),
    "floating_point": entry("Floating-point explorer", "02 / Arithmetic & errors", "floating", floating_point,
        [field("value", "Decimal input", 0.1), field("precision", "IEEE 754 precision", "32-bit", "choice", options=["32-bit", "64-bit"])],
        r"(-1)^s\,(1.f)_2\,2^{E-\mathrm{bias}}", "Inspect sign, exponent, and fraction bits in binary32 or binary64.", "The displayed formula is for normal numbers. Subnormals use a leading zero and exponent 1-bias. Decimal inputs are first parsed as binary64."),
    "rounding_chopping": entry("Rounding & chopping", "02 / Arithmetic & errors", "arithmetic", rounding_chopping,
        [field("value", "Number", 3.141592653589793), field("digits", "Significant digits", 4, "integer", min_value=1, max_value=15)],
        r"\text{Keep }p\text{ significant decimal digits}", "Compare rounding with truncating toward zero.", "This is a decimal significant-digit model, not an emulation of every IEEE rounding mode."),
    "lagrange": entry("Lagrange interpolation", "03 / Interpolation & fitting", "points", lagrange,
        [*POINTS, TARGET], r"P(x)=\sum_i y_i\prod_{j\ne i}\frac{x-x_j}{x_i-x_j}",
        "Build a polynomial that passes through every supplied data point.", "x values must be distinct. High-degree global interpolation and extrapolation can be unstable."),
    "newton_interpolation": entry("Newton divided differences", "03 / Interpolation & fitting", "points", newton_interpolation,
        [*POINTS, TARGET], r"P(x)=c_0+c_1(x-x_0)+c_2(x-x_0)(x-x_1)+\cdots",
        "Build the divided-difference table, then evaluate the polynomial in nested form.", "Distinct x values are required. Mathematically this is the same interpolating polynomial as Lagrange."),
    "cubic_spline": entry("Natural cubic spline", "03 / Interpolation & fitting", "points", cubic_spline,
        [*POINTS, TARGET], r"S_i(x)=a_it^3+b_it^2+c_it+d_i,\quad t=x-x_i",
        "Join cubic pieces with continuous first and second derivatives.", "Natural end conditions set both endpoint second derivatives to zero. Other spline boundary conditions are not included."),
    "polynomial_fit": entry("Polynomial curve fitting", "03 / Interpolation & fitting", "points", polynomial_fit,
        [*POINTS, field("degree", "Polynomial degree", 2, "integer", min_value=0, max_value=10), TARGET],
        r"\min_c\sum_i\left(y_i-\sum_{j=0}^d c_jx_i^j\right)^2",
        "Find polynomial coefficients that minimize the sum of squared residuals.", "A fit need not pass through each point. Degree must be smaller than the number of distinct x values."),
    "midpoint": entry("Midpoint rule", "04 / Numerical integration", "integral", midpoint,
        [*INTEGRAL, N], r"I\approx h\sum_{i=0}^{n-1}f(a+(i+\tfrac12)h)", "Approximate each strip by a rectangle evaluated at its midpoint.", "Use an integrable, sufficiently smooth function on the finite interval; singular and improper integrals need separate treatment."),
    "trapezoidal": entry("Trapezoidal rule", "04 / Numerical integration", "integral", trapezoidal,
        [*INTEGRAL, N], r"I\approx h\left[\frac{f(a)+f(b)}2+\sum_{i=1}^{n-1}f(a+ih)\right]", "Connect neighboring samples with straight lines and add their areas.", "Composite rule with n equal subintervals. This calculator uses a<b."),
    "simpson_one_third": entry("Simpson’s 1/3 rule", "04 / Numerical integration", "integral", simpson_one_third,
        [*INTEGRAL, N], r"I\approx\frac h3[f_0+4f_1+2f_2+\cdots+4f_{n-1}+f_n]", "Fit parabolas through pairs of subintervals.", "n must be positive and even. Exact for cubic polynomials in exact arithmetic."),
    "simpson_three_eighths": entry("Simpson’s 3/8 rule", "04 / Numerical integration", "integral", simpson_three_eighths,
        [*INTEGRAL, N], r"I\approx\frac{3h}{8}[f_0+3f_1+3f_2+2f_3+\cdots+f_n]", "Fit cubic polynomials across groups of three subintervals.", "n must be a positive multiple of 3."),
    "newton_cotes": entry("Closed Newton–Cotes", "04 / Numerical integration", "integral", newton_cotes,
        [*INTEGRAL, field("order", "Rule order", 4, "integer", min_value=1, max_value=8)], r"I\approx h\sum_{i=0}^n w_i f(a+ih)",
        "Use equally spaced samples and the corresponding closed Newton-Cotes weights.", "This is one closed panel, orders 1–8. Open Newton-Cotes variants are not included."),
    "gaussian_quadrature": entry("Gaussian quadrature", "04 / Numerical integration", "integral", gaussian_quadrature,
        [*INTEGRAL, field("nodes", "Gauss–Legendre nodes", 4, "integer", min_value=1, max_value=20)],
        r"I\approx\frac{b-a}2\sum_i w_i f\left(\frac{a+b}2+\frac{b-a}2t_i\right)",
        "Choose non-uniform Legendre nodes and weights for efficient integration.", "Gauss-Legendre applies to a finite interval with unit weight. Other Gaussian weight families are not included."),
    "forward_difference": entry("Forward difference", "05 / Differentiation & ODEs", "derivative", forward_difference,
        DIFFERENCE, r"f'(x)\approx\frac{f(x+h)-f(x)}h", "Estimate the derivative using the current point and a forward sample.", "First-order truncation error for smooth f; an excessively small step increases cancellation."),
    "backward_difference": entry("Backward difference", "05 / Differentiation & ODEs", "derivative", backward_difference,
        DIFFERENCE, r"f'(x)\approx\frac{f(x)-f(x-h)}h", "Estimate the derivative using the current point and a backward sample.", "First-order truncation error for smooth f; both sample points must be in the function domain."),
    "central_difference": entry("Central difference", "05 / Differentiation & ODEs", "derivative", central_difference,
        DIFFERENCE, r"f'(x)\approx\frac{f(x+h)-f(x-h)}{2h}", "Use symmetric samples around the point of interest.", "Second-order truncation error for smooth f. Small h does not automatically mean greater accuracy."),
    "runge_kutta_2": entry("Runge–Kutta 2", "05 / Differentiation & ODEs", "ode", runge_kutta_2,
        ODE, r"k_1=f(x,y),\quad k_2=f(x+h/2,y+hk_1/2),\quad y_{next}=y+hk_2",
        "Advance a scalar initial-value problem using the explicit midpoint method.", "RK2 here means the midpoint variant. This fixed-step method does not include adaptive error control or ODE systems."),
    "runge_kutta_4": entry("Runge–Kutta 4", "05 / Differentiation & ODEs", "ode", runge_kutta_4,
        ODE, r"y_{next}=y+\frac h6(k_1+2k_2+2k_3+k_4)",
        "Combine four slope estimates to advance a scalar initial-value problem.", "Classical RK4 with fixed nominal step size. The last step may be shortened. Stiff problems need different solvers."),
    "gaussian_elimination": entry("Gaussian elimination", "06 / Linear algebra", "linear", gaussian_elimination,
        [A, B, field("pivoting", "Use partial pivoting", True, "checkbox")], r"Ax=b\;\longrightarrow\;Ux=c",
        "Eliminate entries below the diagonal, then solve upward from the last equation.", "A must be square and nonsingular. Partial pivoting improves stability and is enabled by default."),
    "lu_factorization": entry("LU factorization", "06 / Linear algebra", "linear", lu_factorization,
        [A, B], r"PA=LU,\qquad Ly=Pb,\quad Ux=y", "Factor the matrix into triangular pieces and solve two simpler systems.", "Uses partial pivoting and the PA=LU convention."),
    "cholesky": entry("Cholesky factorization", "06 / Linear algebra", "linear", cholesky,
        [A, B], r"A=LL^T", "Exploit symmetry and positive definiteness to build one triangular factor.", "A must be real, symmetric, and positive definite."),
    "jacobi": entry("Jacobi iteration", "06 / Linear algebra", "linear", jacobi,
        [A, B, *ROOT_SETTINGS], r"x_i^{(k+1)}=\frac{b_i-\sum_{j\ne i}a_{ij}x_j^{(k)}}{a_{ii}}",
        "Update every unknown from the previous complete approximation.", "Starts at zero. Nonzero diagonal entries are required; convergence is not guaranteed for every system."),
    "gauss_seidel": entry("Gauss–Seidel iteration", "06 / Linear algebra", "linear", gauss_seidel,
        [A, B, *ROOT_SETTINGS], r"x_i^{(k+1)}=\frac{b_i-\sum_{j<i}a_{ij}x_j^{(k+1)}-\sum_{j>i}a_{ij}x_j^{(k)}}{a_{ii}}",
        "Reuse each updated unknown immediately as you sweep through the equations.", "Starts at zero. Nonzero diagonal entries are required; some systems diverge."),
    "conditioning": entry("Matrix conditioning", "06 / Linear algebra", "matrix", conditioning,
        [A], r"\kappa_2(A)=\frac{\sigma_{\max}}{\sigma_{\min}}", "Estimate how sensitive a linear system can be to small perturbations.", "A large condition number can magnify input error. The numerical rank depends on floating-point tolerance."),
    "least_squares": entry("Linear least squares", "07 / Best approximation", "linear", least_squares,
        [RECTANGULAR, field("b", "Vector b", "1, 2, 2", "vector")], r"\min_x\|Ax-b\|_2", "Find a vector whose predicted outputs best match b in squared error.", "Rectangular and rank-deficient systems are supported through SciPy's minimum-norm solver."),
    "gram_schmidt": entry("Gram–Schmidt", "07 / Best approximation", "matrix", gram_schmidt,
        [RECTANGULAR], r"v_j=a_j-\sum_{i<j}(q_i^Ta_j)q_i,\qquad q_j=\frac{v_j}{\|v_j\|_2}",
        "Remove previous projections and normalize to build an orthonormal basis.", "Uses the modified algorithm. Columns must be numerically independent, with rows >= columns."),
    "qr_factorization": entry("QR factorization", "07 / Best approximation", "matrix", qr_factorization,
        [RECTANGULAR], r"A=QR,\qquad Q^TQ=I", "Separate a matrix into orthonormal directions and an upper-triangular factor.", "Reduced QR from modified Gram-Schmidt; requires independent columns."),
    "svd": entry("SVD & low-rank approximation", "07 / Best approximation", "matrix", svd,
        [RECTANGULAR, field("rank_k", "Approximation rank k", 1, "integer", min_value=1, max_value=20)],
        r"A=U\Sigma V^T,\qquad A_k=U_k\Sigma_kV_k^T", "Inspect singular values and reconstruct a simpler rank-k matrix.", "Uses SciPy's reduced SVD. A_k is a best rank-k approximation; equally valued singular directions may be non-unique."),
    "golden_section": entry("Golden-section search", "08 / Optimization & eigenvalues", "optimization", golden_section,
        [OPT, field("a", "Lower bound a", -2.0), field("b", "Upper bound b", 6.0), *ROOT_SETTINGS],
        r"r=\frac{\sqrt5-1}2", "Shrink the interval while reusing one interior function evaluation.", "Assumes a unimodal objective within the search interval. The displayed answer is the minimizer x, not f(x)."),
    "gradient_descent": entry("Gradient descent (1D)", "08 / Optimization & eigenvalues", "optimization", gradient_descent,
        [OPT, field("derivative", "Derivative f′(x)", "2*(x - 2)", "function"), field("x0", "Starting x", 0.0), field("learning_rate", "Learning rate", 0.1, min_value=1e-10), *ROOT_SETTINGS],
        r"x_{k+1}=x_k-\alpha f'(x_k)", "Move against the slope of the objective using a fixed learning rate.", "Enter the correct derivative. A stationary point may be a minimum, maximum, or saddle; convergence is not a global-optimality certificate."),
    "power_method": entry("Power iteration", "08 / Optimization & eigenvalues", "eigen", power_method,
        [*EIGEN, *ROOT_SETTINGS], r"v_{k+1}=\frac{Av_k}{\|Av_k\|_2},\qquad\lambda\approx v^TAv",
        "Repeatedly multiply by A to approach a dominant real eigenpair.", "Needs an appropriate starting vector and a separated largest eigenvalue magnitude. Complex eigenpairs are not supported by this real iteration."),
    "inverse_power": entry("Shifted inverse iteration", "08 / Optimization & eigenvalues", "eigen", inverse_power,
        [*EIGEN, field("shift", "Eigenvalue shift", 0.0), *ROOT_SETTINGS],
        r"(A-\mu I)w=v,\qquad v_{next}=\frac{w}{\|w\|_2}",
        "Target a real eigenvalue near a chosen shift through repeated linear solves.", "A-shift*I must be nonsingular. Spectral separation and the starting vector affect convergence."),
}

GROUPS = list(dict.fromkeys(item["group"] for item in CATALOG.values()))
