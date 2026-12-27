"""Independent analytic checks and failure cases, not final handwritten verification."""
import math
import numpy as np
import pytest
from catalog import CATALOG
from input_helpers import parse_function, parse_vector, parse_matrix
from methods import (
    bisection, fixed_point, newton_raphson, secant, midpoint, trapezoidal,
    simpson_one_third, simpson_three_eighths, newton_cotes, gaussian_quadrature,
    forward_difference, backward_difference, central_difference,
    runge_kutta_2, runge_kutta_4, lagrange, newton_interpolation, cubic_spline,
    polynomial_fit, gaussian_elimination, lu_factorization, cholesky,
    jacobi, gauss_seidel, conditioning, least_squares, gram_schmidt,
    qr_factorization, svd, golden_section, gradient_descent,
    power_method, inverse_power, error_analysis, floating_point, rounding_chopping,
)


@pytest.mark.parametrize("method_id", list(CATALOG))
def test_every_built_in_example_is_finite_and_completes(method_id):
    item = CATALOG[method_id]
    arguments = {}
    for field in item["fields"]:
        value = field["default"]
        if field["kind"] == "function":
            value = parse_function(value)
        elif field["kind"] == "ode_function":
            value = parse_function(value, ("x", "y"))
        elif field["kind"] == "vector":
            value = parse_vector(value)
        elif field["kind"] == "matrix":
            value = parse_matrix(value)
        arguments[field["name"]] = value
    answer = item["solve"](**arguments)
    assert answer["converged"]
    assert np.all(np.isfinite(answer["value"]))


@pytest.mark.parametrize("solver,arguments", [
    (bisection.solve, (lambda x: x*x-2, 1, 2)),
    (fixed_point.solve, (lambda x: (x+2/x)/2, 1)),
    (newton_raphson.solve, (lambda x: x*x-2, lambda x: 2*x, 1)),
    (secant.solve, (lambda x: x*x-2, 1, 2)),
])
def test_roots_against_sqrt_two(solver, arguments):
    answer = solver(*arguments, tolerance=1e-10, max_iterations=100)
    assert abs(answer["value"] - math.sqrt(2)) < 2e-10


def test_endpoint_roots_and_iteration_limit():
    assert bisection.solve(lambda x:x-1, 1, 4)["value"] == 1
    assert secant.solve(lambda x:x-1, 1, 4)["value"] == 1
    assert not bisection.solve(lambda x:x*x-2, 1, 2, max_iterations=1)["converged"]
    assert not fixed_point.solve(lambda x:2*x, 1, max_iterations=5)["converged"]


@pytest.mark.parametrize("module", [midpoint, trapezoidal, simpson_one_third, simpson_three_eighths])
def test_composite_integration_linear_exactness(module):
    answer = module.solve(lambda x:3*x+2, -1, 2, n=12)
    assert answer["value"] == pytest.approx(10.5, abs=1e-12)


@pytest.mark.parametrize("module", [simpson_one_third, simpson_three_eighths, newton_cotes, gaussian_quadrature])
def test_cubic_exactness(module):
    assert module.solve(lambda x:x**3, 0, 2)["value"] == pytest.approx(4, abs=1e-12)


def test_integration_refines_toward_analytic_integral():
    exact = 1/3
    for module in (midpoint, trapezoidal):
        coarse = abs(module.solve(lambda x:x*x, 0, 1, 10)["value"] - exact)
        fine = abs(module.solve(lambda x:x*x, 0, 1, 20)["value"] - exact)
        assert coarse / fine == pytest.approx(4, rel=1e-10)
    assert gaussian_quadrature.solve(math.sin, 0, math.pi, nodes=10)["value"] == pytest.approx(2, abs=1e-12)


@pytest.mark.parametrize("module", [forward_difference, backward_difference, central_difference])
def test_derivative_against_cosine(module):
    assert module.solve(math.sin, 1, h=1e-5)["value"] == pytest.approx(math.cos(1), abs=1e-5)


@pytest.mark.parametrize("module,tolerance", [(runge_kutta_2, 1e-4), (runge_kutta_4, 1e-8)])
def test_ode_against_exp_with_short_final_step(module, tolerance):
    answer = module.solve(lambda x,y:y, 0, 1, 1.03, h=0.01)
    assert answer["rows"][-1]["x"] == 1.03
    assert abs(answer["value"] - math.exp(1.03)) < tolerance
    other = module.solve(lambda x,y:y, 0, 1, 1, h=0.3)
    assert other["rows"][-1]["x"] == 1
    assert other["rows"][-1]["h"] == pytest.approx(0.1)


@pytest.mark.parametrize("module", [lagrange, newton_interpolation])
def test_interpolation_matches_polynomial(module):
    x = np.array([-1, 0, 1, 3])
    y = x**3 - 2*x + 1
    assert module.solve(x, y, 1.5)["value"] == pytest.approx(1.375)
    for a,b in zip(x,y):
        assert module.solve(x,y,a)["value"] == pytest.approx(b)


def test_spline_and_curve_fit():
    x = np.array([0, 1, 2, 3])
    for a,b in zip(x,x*x):
        assert cubic_spline.solve(x,x*x,a)["value"] == pytest.approx(b)
    assert cubic_spline.solve(x,2*x+1,1.5)["value"] == pytest.approx(4)
    assert polynomial_fit.solve(x, x*x+1, degree=2,target=1.5)["value"] == pytest.approx(3.25)


@pytest.mark.parametrize("module", [gaussian_elimination, lu_factorization])
def test_pivoting_and_factor_reconstruction(module):
    A = np.array([[0.,2,1], [3,1,2], [1,4,0]])
    expected = np.array([2.,-1,3])
    answer = module.solve(A, A@expected)
    assert answer["value"] == pytest.approx(expected)
    if module is lu_factorization:
        values = answer["matrices"]
        assert values["Permutation P"]@A == pytest.approx(values["Lower triangular L"]@values["Upper triangular U"])


@pytest.mark.parametrize("module", [cholesky, jacobi, gauss_seidel])
def test_positive_definite_system(module):
    A = np.array([[5.,1,1], [1,6,2], [1,2,7]])
    expected = np.array([1.,-2,3])
    answer = module.solve(A,A@expected)
    assert answer["value"] == pytest.approx(expected, abs=1e-6)
    assert answer["converged"]


def test_scaled_system_is_not_falsely_singular():
    A = np.array([[2.,1],[1,3]]) * 1e-20
    for module in (gaussian_elimination, lu_factorization, cholesky):
        assert module.solve(A,A@np.array([1.,2]))["value"] == pytest.approx([1.,2])


def test_conditioning_and_least_squares():
    assert conditioning.solve(np.diag([1.,10]))["value"] == pytest.approx(10)
    A = np.array([[1.,1],[1,2],[1,3]])
    answer = least_squares.solve(A,[1,2,2])
    assert answer["value"] == pytest.approx([2/3, 0.5])
    assert A.T@(A@answer["value"]-np.array([1,2,2])) == pytest.approx([0,0],abs=1e-12)


@pytest.mark.parametrize("module", [gram_schmidt, qr_factorization])
def test_orthogonality(module):
    A = np.array([[1.,2],[3,1],[2,4]])
    answer = module.solve(A)
    Q = answer["value"]
    assert Q.T@Q == pytest.approx(np.eye(2), abs=1e-12)


def test_svd_reconstruction_and_rank_one_error():
    A = np.diag([3.,2,1])
    answer = svd.solve(A,rank_k=1)
    m = answer["matrices"]
    assert m["U"]@m["S"]@m["Vᵀ"] == pytest.approx(A)
    assert answer["metrics"]["Rank-k approximation error"] == pytest.approx(math.sqrt(5))


def test_optimization_against_quadratic_minimum():
    f = lambda x:(x-3)**2+2
    assert golden_section.solve(f,-2,8)["value"] == pytest.approx(3,abs=1e-6)
    assert gradient_descent.solve(f,lambda x:2*(x-3),0)["value"] == pytest.approx(3,abs=1e-6)


def test_eigenpairs_against_known_diagonal_matrix():
    A = np.diag([4.,1.])
    for module, expected in [(power_method,4.),(inverse_power,1.)]:
        answer = module.solve(A,[1,1])
        assert answer["value"] == pytest.approx(expected,abs=1e-10)
        vector = answer["matrices"]["Unit eigenvector"][:,0]
        assert np.linalg.norm(A@vector-answer["value"]*vector) <= 1e-6


def test_error_and_floating_point_conventions():
    assert error_analysis.solve(0,1)["metrics"]["Relative error"] is None
    answer = floating_point.solve(0.1,"32-bit")
    assert answer["bits"] == "00111101110011001100110011001101"
    assert len(floating_point.solve(0.1,"64-bit")["bits"]) == 64
    assert rounding_chopping.solve(-1.255,3)["value"] == -1.26


@pytest.mark.parametrize("expression", ["__import__('os')", "x.__class__", "[x][0]", "True", "sum(x)", "(lambda x:x)(1)", "open('a')", "x if x else 1", "[a for a in x]", "sin(x, x)"])
def test_parser_rejects_non_math_expressions(expression):
    with pytest.raises(ValueError):
        parse_function(expression)


def test_parser_functions_and_domains():
    assert parse_function("sin(pi/2)+exp(0)+ln(e)+sqrt(4)+2^3")(0) == pytest.approx(13)
    assert parse_function("x+y",("x","y"))(2,3) == 5
    with pytest.raises(ValueError): parse_function("1/x")(0)
    with pytest.raises(ValueError): parse_function("sqrt(x)")(-1)
    with pytest.raises(ValueError): parse_function("2^10000")(0)


@pytest.mark.parametrize("action", [
    lambda:bisection.solve(lambda x:x*x+1,-1,1),
    lambda:newton_raphson.solve(lambda x:x*x+1,lambda x:2*x,0),
    lambda:secant.solve(lambda x:x*x,-1,1),
    lambda:simpson_one_third.solve(lambda x:x,0,1,n=3),
    lambda:simpson_three_eighths.solve(lambda x:x,0,1,n=4),
    lambda:lagrange.solve([0,0],[1,2],0),
    lambda:gaussian_elimination.solve([[1,2],[2,4]],[1,2]),
    lambda:cholesky.solve([[1,2],[2,1]],[1,2]),
    lambda:jacobi.solve([[0,1],[1,1]],[1,2]),
    lambda:gram_schmidt.solve([[1,2],[2,4]]),
    lambda:inverse_power.solve([[1,0],[0,2]],[1,1],shift=1),
    lambda:central_difference.solve(parse_function("1/x"),0),
    lambda:parse_matrix("1, 2\n3"),
    lambda:parse_vector("nan, 1"),
    lambda:runge_kutta_4.solve(lambda x,y:y,0,1,1,h=0),
])
def test_invalid_inputs_raise_useful_errors(action):
    with pytest.raises(ValueError):
        action()
