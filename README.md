# Instrument Desk

Explore **36 numerical methods** across eight topics in a local Streamlit app. Enter a problem, inspect each iteration, compare convergence and export the calculation. Python computes the answers. The built-in guide works offline after setup.

![Bisection in Instrument Desk with the input interval, root estimate, residual and graph](assets/preview.png)

[Method guide](METHOD_GUIDE.md) · [Solvers](methods/) · [Tests](tests/) · [Optional AI setup](AI_SETUP.md)

## Try a calculation

Choose **Root finding → Bisection**. Keep the example `x^3 - x - 2` on the interval [1, 2] and select **Calculate Root**. The estimate should approach **1.52138**. Follow the shrinking interval in the iteration table, then compare the result with Newton-Raphson.

## Start on Windows

1. Clone the repository or extract the downloaded ZIP. Open the directory containing `app.py`.
2. Use 64-bit Python 3.12. The launcher also accepts Python 3.11 and 3.13.
3. Double-click `Start-Instrument-Desk.cmd`.
4. Allow the first launch to install `requirements.txt` into `.venv`.
   Internet is needed for installation. Subsequent numerical calculations
   and built-in help run locally.
5. Open `http://localhost:8501` if the browser does not open automatically.
   Keep the terminal open. Press Ctrl+C there to stop the app.

The launcher updates dependencies when `requirements.txt` changes. If setup
fails, read the terminal error, check Python and internet access, and try again.
If another copy is already running, stop it before starting this folder.
The Windows launcher is included. The verification environment was Linux.

## Manual start

From this folder, create a virtual environment:

```text
python -m venv .venv
```

Windows:

```text
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py --server.headless=false
```

macOS or Linux:

```text
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.headless=false
```

Use `python3` instead of `python` when that is your interpreter command.
Opening `app.py` as a web page will not run the application.

## Use the application

- **Workbench:** choose a group and method, enter the inputs, and press
  Calculate. Read the estimate, working table, graph, metrics, assumptions,
  and method source. Reset restores and calculates the built-in example.
- **Compare methods:** solve one root equation using Bisection, Newton-Raphson,
  Secant, and Fixed-point iteration. Enter the matching derivative and fixed-point
  rearrangement. Other groups are run individually and compared using saved results.
- **Method library:** search the 36 methods and inspect formulas and assumptions.
- **How to use:** open the quick start, guided examples, method walkthroughs,
  output explanations, and optional AI setup.
- **Top search:** press Ctrl+K or use the search box to locate a method.
- **Exports:** save working tables and root comparisons as CSV, and calculation
  records as TXT. Interactive curve charts support zoom, reset, and image download.
- **Ask Desk:** show or hide contextual help beside the worksheet. Built-in help
  needs no API key; optional providers are configured separately.

First check: choose Bisection, enter `x^2 - 2`, bounds `1` and `2`, tolerance
`1e-6`, and press Calculate. The positive root is approximately `1.41421356`.
The result and Ask Desk context refer to the last completed calculation.
Editing a field alone does not recalculate it.

## Visual interface

The current interface has a dark background, bright controls, a rotating
wireframe scene, particles, hover feedback, and navigation transitions.
The scene changes when a method is selected. It uses 3D coordinates and
perspective projection drawn with Canvas 2D; it does not require Three.js
or WebGL. This decorative scene is separate from the numerical result graph.

The intro appears after the Streamlit client initializes and is not a download
progress meter. It can be skipped or replayed. The Motion control pauses effects;
system reduced-motion preferences are respected. Local assets are bundled, and
animation rendering pauses while the browser tab is hidden.

## Included methods

| Group | Tools |
| --- | --- |
| Root finding | Bisection, Fixed-point iteration, Newton-Raphson, Secant |
| Arithmetic and errors | Error analysis, Floating-point explorer, Rounding and chopping |
| Interpolation and fitting | Lagrange, Newton divided differences, Natural cubic spline, Polynomial curve fitting |
| Numerical integration | Midpoint, Trapezoidal, Simpson 1/3, Simpson 3/8, Closed Newton-Cotes, Gauss-Legendre quadrature |
| Differentiation and ODEs | Forward, Backward and Central difference, Midpoint RK2, Classical RK4 |
| Linear algebra | Gaussian elimination, Pivoted LU, Cholesky, Jacobi, Gauss-Seidel, 2-norm conditioning |
| Best approximation | Linear least squares, Modified Gram-Schmidt, Reduced QR, SVD and low-rank approximation |
| Optimization and eigenvalues | Golden-section search, 1D gradient descent, Power iteration, Shifted inverse iteration |

## Project structure

| File or folder | Purpose |
| --- | --- |
| `app.py` | Streamlit application, results, exports and root comparison |
| `catalog.py` | All 36 methods, defaults, formulas, assumptions and solver bindings |
| `methods/` | Numerical algorithms and shared validation |
| `input_helpers.py` | Restricted mathematical expression, vector and matrix parsing |
| `plotting.py` | Plotly curves and Matplotlib visualizations |
| `appearance.py`, `styles.css` | Layout, navigation, search and base appearance |
| `motion.py`, `assets/` | Local motion engine, CSS, JavaScript and SVG resources |
| `help_content.py`, `desk_help.py` | In-app manual and context-aware built-in help |
| `ai_client.py`, `AI_SETUP.md` | Optional provider requests and instructions; the guide loads AI_SETUP.md at runtime |
| `.streamlit/` | Theme configuration and an empty secrets example |
| `requirements.txt` | Pinned runtime dependencies |
| `Start-Instrument-Desk.cmd` | Windows setup and launch script |
| `METHOD_GUIDE.md` | Offline reference for method inputs, outputs and assumptions |
| `tests/`, `requirements-dev.txt` | Optional verification suite and test dependency |
| `.gitignore` | Excludes local environments, caches and private credentials |

Calculation flow: inputs are parsed and validated, the selected `solve()` routine
runs, and its result dictionary is displayed as an estimate, table, metrics and
plot. Numerical modules can also be imported without Streamlit.

## Input and numerical conventions

Use `2*x`, not `2x`; both `x^2` and `x**2` are accepted. Supported functions include
sin, cos, tan, inverse/hyperbolic functions, exp, log/ln, log10, sqrt and abs.
Constants are pi and e; angles are in radians. ODE expressions may use x and y.
Vectors use commas or spaces; matrix rows use newlines or semicolons.
The parser walks an allowed syntax tree and does not call Python `eval`.

Most calculations use double precision. Rounding/chopping models significant
decimal digits: rounding is half away from zero, chopping is toward zero.
Natural splines use zero endpoint second derivatives. RK2 is the midpoint variant.
LU uses PA=LU with partial pivoting. QR reuses modified Gram-Schmidt. Conditioning
reports the spectral 2-norm condition number, not a new solution of Ax=b.

Bisection stops on residual or half-interval size. Newton/Secant use the function
residual, fixed point uses its fixed-point residual, and Jacobi/Gauss-Seidel use
the infinity norm of Ax-b. Golden-section uses interval width; gradient descent
uses gradient magnitude. Iteration counts across methods are not equal-cost
comparisons. A residual, step change and true error are different quantities.

Explicit routines implement the main iterative and direct algorithms. Library
operations provide natural splines (SciPy), Newton-Cotes weights (SciPy), Gaussian
nodes/weights (NumPy), least-squares fits (NumPy/SciPy), SVD (SciPy), conditioning
(NumPy), and the shifted solve inside inverse iteration (NumPy). SciPy quad and
brentq supply optional independent numerical references.

## Limits

Inputs are real-valued. The app cannot prove continuity, contraction, unimodality
or convergence for arbitrary problems. Global polynomial interpolation is limited
to 20 nodes, matrices to 20 by 20, other point sets to 100 entries, iterations to
5000, integration/ODE steps to 10000, and Gaussian nodes to 20.
ODEs are scalar and forward in x with a fixed nominal step; the last step can be
shortened. Optimization is one-dimensional. Power methods target real eigenpairs.
Sampled graphs may miss narrow features. The app runs locally.

## Optional AI help

Built-in help works without credentials. See `AI_SETUP.md` or **How to use >
Connect AI** for the optional Groq, DeepSeek and Grok providers. Configure a key
locally using `.streamlit/secrets.toml` or environment variables. The example
contains no real credentials. Keep API keys out of Git.
Numerical answers always come from the Python solver. Provider text explains them.
Unavailable providers fall back to labelled built-in help.

## Verification

Install test dependencies and run from the project folder:

```text
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Local checks with Python 3.12 and the pinned packages passed all 131
tests. These include every built-in numerical example, analytic comparisons,
invalid inputs, every method screen, resets, root comparison, guide navigation,
and help behavior. Provider cases use mocked requests; no live provider account
was tested. Streamlit interface tests do not verify browser animation appearance.


## Project background

Developed for CS2008 Numerical Computing at FAST-NUCES by Hunain Khawaja and Muhammad Hamza. ChatGPT assisted with code and documentation preparation.
