"""Read mathematical inputs. User expressions are parsed, never passed to eval."""
import ast
import math
import re
import numpy as np


FUNCTIONS = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    "exp": math.exp, "log": math.log, "ln": math.log,
    "log10": math.log10, "sqrt": math.sqrt, "abs": abs,
}
CONSTANTS = {"pi": math.pi, "e": math.e}


def parse_function(expression, variables=("x",)):
    """Return f(x), or f(x,y), using a small allowed mathematical grammar."""
    expression = expression.strip().replace("^", "**")
    if not expression or len(expression) > 400:
        raise ValueError("Enter an expression of 1 to 400 characters.")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError("Check the expression. Write 2*x, sin(x), and x^2.") from exc
    if len(list(ast.walk(tree))) > 160:
        raise ValueError("The expression is too long. Use a simpler formula.")

    def check(node):
        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float) or not math.isfinite(float(node.value)):
                raise ValueError("Only finite numbers are allowed.")
        elif isinstance(node, ast.Name):
            if node.id not in variables and node.id not in CONSTANTS:
                raise ValueError(f"Unknown name: {node.id}. Use x, pi, e, or a supported function.")
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
            check(node.left)
            check(node.right)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            check(node.operand)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id not in FUNCTIONS or len(node.args) != 1 or node.keywords:
                raise ValueError("Use a supported function with one argument, such as sin(x).")
            check(node.args[0])
        else:
            raise ValueError("Use only numbers, variables, + - * / ^, and supported functions.")

    check(tree.body)

    def calculate(node, values):
        if isinstance(node, ast.Constant):
            return float(node.value)
        if isinstance(node, ast.Name):
            return values[node.id] if node.id in values else CONSTANTS[node.id]
        if isinstance(node, ast.UnaryOp):
            value = calculate(node.operand, values)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.Call):
            return FUNCTIONS[node.func.id](calculate(node.args[0], values))
        left = calculate(node.left, values)
        right = calculate(node.right, values)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        if abs(right) > 1000:
            raise ValueError("Exponents must be between -1000 and 1000.")
        return left ** right

    def function(*args):
        if len(args) != len(variables):
            raise ValueError("Wrong number of function inputs.")
        try:
            value = float(calculate(tree.body, dict(zip(variables, args))))
            if not math.isfinite(value):
                raise ValueError("The expression did not produce a finite real number.")
            return value
        except (ValueError, ZeroDivisionError, OverflowError, TypeError) as exc:
            point = ", ".join(f"{name}={value:.6g}" for name, value in zip(variables, args))
            raise ValueError(f"The expression is undefined or too large at {point}. Check its domain.") from exc

    return function


def parse_vector(text, max_size=100):
    parts = re.split(r"[,;\s]+", text.strip())
    try:
        values = np.array([float(part) for part in parts if part], dtype=float)
    except ValueError as exc:
        raise ValueError("Use numbers separated by commas or spaces.") from exc
    if not 1 <= len(values) <= max_size or not np.all(np.isfinite(values)):
        raise ValueError(f"Enter 1 to {max_size} finite numbers.")
    return values


def parse_matrix(text):
    rows = [row.strip() for row in re.split(r"[;\n]+", text.strip()) if row.strip()]
    if not rows or len(rows) > 20:
        raise ValueError("Enter a matrix with 1 to 20 rows.")
    values = [parse_vector(row, 20) for row in rows]
    if any(len(row) != len(values[0]) for row in values):
        raise ValueError("Every matrix row must have the same number of entries.")
    return np.array(values)
