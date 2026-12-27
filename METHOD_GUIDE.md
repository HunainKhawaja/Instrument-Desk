# Method guide

These are the built-in examples in the working calculator. They are useful starting points for review, not replacements for handwritten solutions.

## 01 / Root finding

### Bisection

Halve a bracket, keep the side containing a sign change, and repeat.

File: `methods/bisection.py`

Formula: $c = \frac{a+b}{2}$

Default inputs:

- Function f(x): `x^3 - x - 2`
- Lower bound a: `1.0`
- Upper bound b: `2.0`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `1.5213804244995117`

Assumptions: f must be continuous on [a,b], with opposite signs at the endpoints. The interval bound is a root-location bound only under these assumptions.

### Fixed-point iteration

Rearrange f(x)=0 into x=g(x), then repeatedly substitute the latest value.

File: `methods/fixed_point.py`

Formula: $x_{k+1} = g(x_k)$

Default inputs:

- Rearrangement g(x): `(x + 2)^(1/3)`
- Starting x: `1.5`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `1.5213795156203622`

Assumptions: The rearrangement matters. A contraction, such as |g′(x)|<1 near the fixed point, supports local convergence. The app measures |g(x)-x|.

### Newton–Raphson

Use the tangent at the current estimate to predict the next root.

File: `methods/newton_raphson.py`

Formula: $x_{k+1}=x_k-\frac{f(x_k)}{f'(x_k)}$

Default inputs:

- Function f(x): `x^3 - x - 2`
- Derivative f′(x): `3*x^2 - 1`
- Starting x: `1.5`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `1.5213798059647863`

Assumptions: Enter the correct derivative. A zero derivative or a poor starting value can cause failure.

### Secant

Estimate a slope from two points, without entering a derivative.

File: `methods/secant.py`

Formula: $x_{k+1}=x_k-\frac{f(x_k)(x_k-x_{k-1})}{f(x_k)-f(x_{k-1})}$

Default inputs:

- Function f(x): `x^3 - x - 2`
- First estimate: `1.0`
- Second estimate: `2.0`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `1.5213797079848717`

Assumptions: Starting values must differ. Equal function values cause a zero denominator; convergence is not guaranteed.

## 02 / Arithmetic & errors

### Error analysis

Compare an approximation with a supplied reference.

File: `methods/error_analysis.py`

Formula: $E_a=|x-\hat{x}|,\qquad E_r=\frac{E_a}{|x|}$

Default inputs:

- Reference value: `3.141592653589793`
- Approximate value: `3.14`

Computed default result: `0.0015926535897929917`

Assumptions: Relative error is undefined when the reference is zero. A residual and a true error are different quantities.

### Floating-point explorer

Inspect sign, exponent, and fraction bits in binary32 or binary64.

File: `methods/floating_point.py`

Formula: $(-1)^s\,(1.f)_2\,2^{E-\mathrm{bias}}$

Default inputs:

- Decimal input: `0.1`
- IEEE 754 precision: `32-bit`

Computed default result: `0.10000000149011612`

Assumptions: The displayed formula is for normal numbers. Subnormals use a leading zero and exponent 1-bias. Decimal inputs are first parsed as binary64.

### Rounding & chopping

Compare rounding with truncating toward zero.

File: `methods/rounding_chopping.py`

Formula: $\text{Keep }p\text{ significant decimal digits}$

Default inputs:

- Number: `3.141592653589793`
- Significant digits: `4`

Computed default result: `3.142`

Assumptions: This is a decimal significant-digit model, not an emulation of every IEEE rounding mode.

## 03 / Interpolation & fitting

### Lagrange interpolation

Build a polynomial that passes through every supplied data point.

File: `methods/lagrange.py`

Formula: $P(x)=\sum_i y_i\prod_{j\ne i}\frac{x-x_j}{x_i-x_j}$

Default inputs:

- x values: `0, 1, 2, 3`
- y values: `1, 2, 5, 10`
- Evaluate at x: `1.5`

Computed default result: `3.25`

Assumptions: x values must be distinct. High-degree global interpolation and extrapolation can be unstable.

### Newton divided differences

Build the divided-difference table, then evaluate the polynomial in nested form.

File: `methods/newton_interpolation.py`

Formula: $P(x)=c_0+c_1(x-x_0)+c_2(x-x_0)(x-x_1)+\cdots$

Default inputs:

- x values: `0, 1, 2, 3`
- y values: `1, 2, 5, 10`
- Evaluate at x: `1.5`

Computed default result: `3.25`

Assumptions: Distinct x values are required. Mathematically this is the same interpolating polynomial as Lagrange.

### Natural cubic spline

Join cubic pieces with continuous first and second derivatives.

File: `methods/cubic_spline.py`

Formula: $S_i(x)=a_it^3+b_it^2+c_it+d_i,\quad t=x-x_i$

Default inputs:

- x values: `0, 1, 2, 3`
- y values: `1, 2, 5, 10`
- Evaluate at x: `1.5`

Computed default result: `3.1999999999999997`

Assumptions: Natural end conditions set both endpoint second derivatives to zero. Other spline boundary conditions are not included.

### Polynomial curve fitting

Find polynomial coefficients that minimize the sum of squared residuals.

File: `methods/polynomial_fit.py`

Formula: $\min_c\sum_i\left(y_i-\sum_{j=0}^d c_jx_i^j\right)^2$

Default inputs:

- x values: `0, 1, 2, 3`
- y values: `1, 2, 5, 10`
- Polynomial degree: `2`
- Evaluate at x: `1.5`

Computed default result: `3.2499999999999996`

Assumptions: A fit need not pass through each point. Degree must be smaller than the number of distinct x values.

## 04 / Numerical integration

### Midpoint rule

Approximate each strip by a rectangle evaluated at its midpoint.

File: `methods/midpoint.py`

Formula: $I\approx h\sum_{i=0}^{n-1}f(a+(i+\tfrac12)h)$

Default inputs:

- Function f(x): `x^2`
- Lower limit a: `0.0`
- Upper limit b: `1.0`
- Subintervals n: `12`

Computed default result: `0.33275462962962954`

Assumptions: Use an integrable, sufficiently smooth function on the finite interval; singular and improper integrals need separate treatment.

### Trapezoidal rule

Connect neighboring samples with straight lines and add their areas.

File: `methods/trapezoidal.py`

Formula: $I\approx h\left[\frac{f(a)+f(b)}2+\sum_{i=1}^{n-1}f(a+ih)\right]$

Default inputs:

- Function f(x): `x^2`
- Lower limit a: `0.0`
- Upper limit b: `1.0`
- Subintervals n: `12`

Computed default result: `0.3344907407407407`

Assumptions: Composite rule with n equal subintervals. This calculator uses a<b.

### Simpson’s 1/3 rule

Fit parabolas through pairs of subintervals.

File: `methods/simpson_one_third.py`

Formula: $I\approx\frac h3[f_0+4f_1+2f_2+\cdots+4f_{n-1}+f_n]$

Default inputs:

- Function f(x): `x^2`
- Lower limit a: `0.0`
- Upper limit b: `1.0`
- Subintervals n: `12`

Computed default result: `0.3333333333333333`

Assumptions: n must be positive and even. Exact for cubic polynomials in exact arithmetic.

### Simpson’s 3/8 rule

Fit cubic polynomials across groups of three subintervals.

File: `methods/simpson_three_eighths.py`

Formula: $I\approx\frac{3h}{8}[f_0+3f_1+3f_2+2f_3+\cdots+f_n]$

Default inputs:

- Function f(x): `x^2`
- Lower limit a: `0.0`
- Upper limit b: `1.0`
- Subintervals n: `12`

Computed default result: `0.33333333333333326`

Assumptions: n must be a positive multiple of 3.

### Closed Newton–Cotes

Use equally spaced samples and the corresponding closed Newton-Cotes weights.

File: `methods/newton_cotes.py`

Formula: $I\approx h\sum_{i=0}^n w_i f(a+ih)$

Default inputs:

- Function f(x): `x^2`
- Lower limit a: `0.0`
- Upper limit b: `1.0`
- Rule order: `4`

Computed default result: `0.3333333333333333`

Assumptions: This is one closed panel, orders 1–8. Open Newton-Cotes variants are not included.

### Gaussian quadrature

Choose non-uniform Legendre nodes and weights for efficient integration.

File: `methods/gaussian_quadrature.py`

Formula: $I\approx\frac{b-a}2\sum_i w_i f\left(\frac{a+b}2+\frac{b-a}2t_i\right)$

Default inputs:

- Function f(x): `x^2`
- Lower limit a: `0.0`
- Upper limit b: `1.0`
- Gauss–Legendre nodes: `4`

Computed default result: `0.33333333333333326`

Assumptions: Gauss-Legendre applies to a finite interval with unit weight. Other Gaussian weight families are not included.

## 05 / Differentiation & ODEs

### Forward difference

Estimate the derivative using the current point and a forward sample.

File: `methods/forward_difference.py`

Formula: $f'(x)\approx\frac{f(x+h)-f(x)}h$

Default inputs:

- Function f(x): `sin(x)`
- Evaluate at x: `1.0`
- Step size h: `0.001`

Computed default result: `0.5398814803603269`

Assumptions: First-order truncation error for smooth f; an excessively small step increases cancellation.

### Backward difference

Estimate the derivative using the current point and a backward sample.

File: `methods/backward_difference.py`

Formula: $f'(x)\approx\frac{f(x)-f(x-h)}h$

Default inputs:

- Function f(x): `sin(x)`
- Evaluate at x: `1.0`
- Step size h: `0.001`

Computed default result: `0.5407229512750522`

Assumptions: First-order truncation error for smooth f; both sample points must be in the function domain.

### Central difference

Use symmetric samples around the point of interest.

File: `methods/central_difference.py`

Formula: $f'(x)\approx\frac{f(x+h)-f(x-h)}{2h}$

Default inputs:

- Function f(x): `sin(x)`
- Evaluate at x: `1.0`
- Step size h: `0.001`

Computed default result: `0.5403022158176896`

Assumptions: Second-order truncation error for smooth f. Small h does not automatically mean greater accuracy.

### Runge–Kutta 2

Advance a scalar initial-value problem using the explicit midpoint method.

File: `methods/runge_kutta_2.py`

Formula: $k_1=f(x,y),\quad k_2=f(x+h/2,y+hk_1/2),\quad y_{next}=y+hk_2$

Default inputs:

- dy/dx = f(x, y): `x + y`
- Initial x: `0.0`
- Initial y: `1.0`
- Final x: `1.0`
- Step size h: `0.1`

Computed default result: `3.42816169321645`

Assumptions: RK2 here means the midpoint variant. This fixed-step method does not include adaptive error control or ODE systems.

### Runge–Kutta 4

Combine four slope estimates to advance a scalar initial-value problem.

File: `methods/runge_kutta_4.py`

Formula: $y_{next}=y+\frac h6(k_1+2k_2+2k_3+k_4)$

Default inputs:

- dy/dx = f(x, y): `x + y`
- Initial x: `0.0`
- Initial y: `1.0`
- Final x: `1.0`
- Step size h: `0.1`

Computed default result: `3.4365594882703316`

Assumptions: Classical RK4 with fixed nominal step size. The last step may be shortened. Stiff problems need different solvers.

## 06 / Linear algebra

### Gaussian elimination

Eliminate entries below the diagonal, then solve upward from the last equation.

File: `methods/gaussian_elimination.py`

Formula: $Ax=b\;\longrightarrow\;Ux=c$

Default inputs:

- Matrix A: `4, 1, 1; 1, 5, 2; 1, 2, 6`
- Vector b: `6, 8, 9`
- Use partial pivoting: `True`

Computed default result: `[1. 1. 1.]`

Assumptions: A must be square and nonsingular. Partial pivoting improves stability and is enabled by default.

### LU factorization

Factor the matrix into triangular pieces and solve two simpler systems.

File: `methods/lu_factorization.py`

Formula: $PA=LU,\qquad Ly=Pb,\quad Ux=y$

Default inputs:

- Matrix A: `4, 1, 1; 1, 5, 2; 1, 2, 6`
- Vector b: `6, 8, 9`

Computed default result: `[1. 1. 1.]`

Assumptions: Uses partial pivoting and the PA=LU convention.

### Cholesky factorization

Exploit symmetry and positive definiteness to build one triangular factor.

File: `methods/cholesky.py`

Formula: $A=LL^T$

Default inputs:

- Matrix A: `4, 1, 1; 1, 5, 2; 1, 2, 6`
- Vector b: `6, 8, 9`

Computed default result: `[1. 1. 1.]`

Assumptions: A must be real, symmetric, and positive definite.

### Jacobi iteration

Update every unknown from the previous complete approximation.

File: `methods/jacobi.py`

Formula: $x_i^{(k+1)}=\frac{b_i-\sum_{j\ne i}a_{ij}x_j^{(k)}}{a_{ii}}$

Default inputs:

- Matrix A: `4, 1, 1; 1, 5, 2; 1, 2, 6`
- Vector b: `6, 8, 9`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `[0.99999991 0.9999999  0.99999991]`

Assumptions: Starts at zero. Nonzero diagonal entries are required; convergence is not guaranteed for every system.

### Gauss–Seidel iteration

Reuse each updated unknown immediately as you sweep through the equations.

File: `methods/gauss_seidel.py`

Formula: $x_i^{(k+1)}=\frac{b_i-\sum_{j<i}a_{ij}x_j^{(k+1)}-\sum_{j>i}a_{ij}x_j^{(k)}}{a_{ii}}$

Default inputs:

- Matrix A: `4, 1, 1; 1, 5, 2; 1, 2, 6`
- Vector b: `6, 8, 9`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `[1.00000009 0.99999996 1.        ]`

Assumptions: Starts at zero. Nonzero diagonal entries are required; some systems diverge.

### Matrix conditioning

Estimate how sensitive a linear system can be to small perturbations.

File: `methods/conditioning.py`

Formula: $\kappa_2(A)=\frac{\sigma_{\max}}{\sigma_{\min}}$

Default inputs:

- Matrix A: `4, 1, 1; 1, 5, 2; 1, 2, 6`

Computed default result: `2.433183066483998`

Assumptions: A large condition number can magnify input error. The numerical rank depends on floating-point tolerance.

## 07 / Best approximation

### Linear least squares

Find a vector whose predicted outputs best match b in squared error.

File: `methods/least_squares.py`

Formula: $\min_x\|Ax-b\|_2$

Default inputs:

- Matrix A (columns are vectors): `1, 1; 1, 2; 1, 3`
- Vector b: `1, 2, 2`

Computed default result: `[0.66666667 0.5       ]`

Assumptions: Rectangular and rank-deficient systems are supported through SciPy's minimum-norm solver.

### Gram–Schmidt

Remove previous projections and normalize to build an orthonormal basis.

File: `methods/gram_schmidt.py`

Formula: $v_j=a_j-\sum_{i<j}(q_i^Ta_j)q_i,\qquad q_j=\frac{v_j}{\|v_j\|_2}$

Default inputs:

- Matrix A (columns are vectors): `1, 1; 1, 2; 1, 3`

Computed default result: `[[ 5.77350269e-01 -7.07106781e-01];  [ 5.77350269e-01 -3.14018492e-16];  [ 5.77350269e-01  7.07106781e-01]]`

Assumptions: Uses the modified algorithm. Columns must be numerically independent, with rows >= columns.

### QR factorization

Separate a matrix into orthonormal directions and an upper-triangular factor.

File: `methods/qr_factorization.py`

Formula: $A=QR,\qquad Q^TQ=I$

Default inputs:

- Matrix A (columns are vectors): `1, 1; 1, 2; 1, 3`

Computed default result: `[[ 5.77350269e-01 -7.07106781e-01];  [ 5.77350269e-01 -3.14018492e-16];  [ 5.77350269e-01  7.07106781e-01]]`

Assumptions: Reduced QR from modified Gram-Schmidt; requires independent columns.

### SVD & low-rank approximation

Inspect singular values and reconstruct a simpler rank-k matrix.

File: `methods/svd.py`

Formula: $A=U\Sigma V^T,\qquad A_k=U_k\Sigma_kV_k^T$

Default inputs:

- Matrix A (columns are vectors): `1, 1; 1, 2; 1, 3`
- Approximation rank k: `1`

Computed default result: `[4.07914333 0.60049122]`

Assumptions: Uses SciPy's reduced SVD. A_k is a best rank-k approximation; equally valued singular directions may be non-unique.

## 08 / Optimization & eigenvalues

### Golden-section search

Shrink the interval while reusing one interior function evaluation.

File: `methods/golden_section.py`

Formula: $r=\frac{\sqrt5-1}2$

Default inputs:

- Objective f(x): `(x - 2)^2 + 1`
- Lower bound a: `-2.0`
- Upper bound b: `6.0`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `2.0000001938619523`

Assumptions: Assumes a unimodal objective within the search interval. The displayed answer is the minimizer x, not f(x).

### Gradient descent (1D)

Move against the slope of the objective using a fixed learning rate.

File: `methods/gradient_descent.py`

Formula: $x_{k+1}=x_k-\alpha f'(x_k)$

Default inputs:

- Objective f(x): `(x - 2)^2 + 1`
- Derivative f′(x): `2*(x - 2)`
- Starting x: `0.0`
- Learning rate: `0.1`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `1.9999995886238606`

Assumptions: Enter the correct derivative. A stationary point may be a minimum, maximum, or saddle; convergence is not a global-optimality certificate.

### Power iteration

Repeatedly multiply by A to approach a dominant real eigenpair.

File: `methods/power_method.py`

Formula: $v_{k+1}=\frac{Av_k}{\|Av_k\|_2},\qquad\lambda\approx v^TAv$

Default inputs:

- Matrix A: `4, 1; 1, 3`
- Starting vector: `1, 0`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `4.618033988749704`

Assumptions: Needs an appropriate starting vector and a separated largest eigenvalue magnitude. Complex eigenpairs are not supported by this real iteration.

### Shifted inverse iteration

Target a real eigenvalue near a chosen shift through repeated linear solves.

File: `methods/inverse_power.py`

Formula: $(A-\mu I)w=v,\qquad v_{next}=\frac{w}{\|w\|_2}$

Default inputs:

- Matrix A: `4, 1; 1, 3`
- Starting vector: `1, 0`
- Eigenvalue shift: `0.0`
- Tolerance: `1e-06`
- Iteration limit: `100`

Computed default result: `2.381966011250453`

Assumptions: A-shift*I must be nonsingular. Spectral separation and the starting vector affect convergence.
