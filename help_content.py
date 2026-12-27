"""Shared manual and built-in answers. No API or Streamlit dependency here."""
import json
import math
import re
import numpy as np
from catalog import CATALOG


QUICK_START = """1. Choose a **Method group** and method in the sidebar.
2. Try the filled-in example, or enter your own inputs.
3. Press **Calculate** after editing. Results describe the last calculation.
4. Use **Overview**, **Working Table / Iterations**, and **Method Notes** to inspect it.
5. Use **Reset** to restore the selected method's example.
6. Use **Save calculation ↗** or **Download table · CSV** to keep your working.
"""

EXPRESSION_GUIDE = """Enter the expression only: `x^2 - 2`, without `f(x)=` or `=0`.
Use `2*x` for multiplication and `x^2` or `x**2` for powers.
Parentheses matter: write `(x + 2)^(1/3)`.

Functions: `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`,
`exp`, `log`, `ln`, `log10`, `sqrt`, `abs`. Constants: `pi`, `e`.
Angles are in radians; `log` and `ln` are natural logarithms.
Use `x` for ordinary functions, and `x` and `y` for ODEs.
Values must be real and inside the function's domain.

Vectors: `1, 2, 3`. Matrices: one row per line, with commas or spaces between
entries; `4, 1; 1, 3` is also a valid two-row matrix.
"""

READ_RESULTS = """**The large display** is the selected method's answer. It may be
a root, integral, derivative, vector, factorization, or eigenvalue estimate.

**Converged / Complete** means the method met its own stopping rule or finished
its direct calculation. **Limit reached** means the displayed approximation
did not meet that rule before the iteration limit.

**Residual** measures how well the answer satisfies the equation. It is not
automatically the distance to the true answer. **Tolerance** is a stopping
threshold, not a promise of that many correct digits. A SciPy reference is
another numerical calculation, not an exact-error certificate.

**Working Table / Iterations** records the actual algorithm's steps or samples. **Method
notes** explains assumptions, warnings, and the Python routine. For matrix
methods, expand the named factors in **Overview**.
"""

METHOD_CHOOSER = """- Solve `f(x)=0`: **Root finding**. Bisection needs a continuous function and a sign-changing bracket; Newton–Raphson needs a derivative and a starting guess; Secant uses two guesses.
- Estimate values from data: **Interpolation & fitting**. Interpolation passes through points; a fit approximates them.
- Estimate an area: **Numerical integration**.
- Estimate a slope or solve `dy/dx=f(x,y)`: **Differentiation & ODEs**.
- Solve `Ax=b` or inspect factors: **Linear algebra**.
- Least squares, orthonormal bases, QR or SVD: **Best approximation**.
- Minimize a function or estimate eigenpairs: **Optimization & eigenvalues**.
- Examine rounding or reference error: **Arithmetic & errors**.
"""

FIELD_HELP = {
    "f": "The expression to evaluate. Enter only the right-hand expression, without an equals sign.",
    "g": "A rearrangement x=g(x). Enter g(x), not the original f(x). A poor rearrangement may diverge.",
    "derivative": "The derivative of your function. For x^3-x-2, enter 3*x^2-1.",
    "a": "The lower end of the interval. It must be smaller than b.",
    "b": "The upper end of the interval. It must be larger than a.",
    "x0": "The initial x value or first estimate, depending on the selected method.",
    "x1": "The second secant estimate. It must differ from the first.",
    "y0": "The known initial value y(x0).",
    "end": "The final x where you want the ODE solution; it must exceed initial x.",
    "tolerance": "A positive stopping threshold. Each method uses a particular residual, step or interval criterion; see Method Notes.",
    "max_iterations": "Stop after at most this many iterations (1–5000). Raising it does not fix a diverging method.",
    "n": "Number of equal subintervals, not sample points. Simpson 1/3 needs even n; Simpson 3/8 needs a multiple of 3.",
    "h": "A positive sample or ODE step size. A smaller step is not always more accurate because of floating-point rounding.",
    "x": "The point where the derivative is evaluated.",
    "target": "The x value where the interpolant or fitted polynomial is evaluated.",
    "degree": "Polynomial degree. It must be smaller than the number of distinct x values.",
    "order": "The order of a single closed Newton–Cotes panel, from 1 to 8.",
    "nodes": "Number of Gauss–Legendre nodes, from 1 to 20.",
    "reference": "The value you treat as the reference when measuring error.",
    "approximate": "The approximation to compare with your reference.",
    "value": "A finite decimal number to inspect.",
    "digits": "Number of significant digits, not decimal places.",
    "precision": "Choose IEEE 754 binary32 (32-bit) or binary64 (64-bit).",
    "pivoting": "Keep enabled to swap rows when needed and improve elimination stability.",
    "rank_k": "Number of singular values to keep. Between 1 and the smaller matrix dimension.",
    "learning_rate": "The step multiplier for gradient descent. Too large a value can make the iteration diverge.",
    "shift": "Target a nearby eigenvalue. A-shift*I must remain nonsingular.",
}


def field_help(field):
    name, kind = field["name"], field["kind"]
    if kind == "matrix":
        return "One row per line, equal numbers of entries per row. Separate entries with spaces or commas. Columns are the input vectors for QR/Gram–Schmidt."
    if kind == "vector":
        return {"x": "Distinct data x values, in the same order as the y values.",
                "y": "One y value per x value, in matching order.",
                "b": "One right-hand-side number per row of A.",
                "start": "A nonzero starting vector with one entry per matrix row."}.get(name, "Numbers separated by commas or spaces.")
    if kind == "ode_function":
        return "The right-hand side of dy/dx=f(x,y), for example x+y. Both x and y are available."
    return FIELD_HELP[name]


def input_guide(method_id):
    return [{"Input": f["label"], "Example": str(f["default"]), "Meaning": field_help(f)}
            for f in CATALOG[method_id]["fields"]]


def method_steps(method_id):
    item = CATALOG[method_id]
    return (f"**{item['title']}** — {item['explanation']}\n\n"
            f"1. Choose **{item['group']} → {item['title']}** in the sidebar.\n"
            "2. Use **Reset** to try the supplied example, or fill in your inputs.\n"
            "3. Press **Calculate**.\n"
            "4. Open **Working Table / Iterations** for recorded steps and **Method Notes** for assumptions.\n\n"
            f"**Before calculating:** {item['assumption']}")


def safe_value(value):
    """Keep model context small and JSON-safe, including NumPy output."""
    if isinstance(value, np.ndarray):
        value = value.tolist()
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, dict):
        return {str(k): safe_value(v) for k, v in list(value.items())[:20]}
    if isinstance(value, (tuple, list)):
        items = [safe_value(v) for v in value[:12]]
        return items + ([f"… {len(value) - 12} more entries omitted"] if len(value) > 12 else [])
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, str):
        return value[:1600] + ("… [truncated]" if len(value) > 1600 else "")
    return value


def build_context(method_id, state):
    """Whitelist worksheet data; never pass session state or configuration wholesale."""
    item = CATALOG[method_id]
    context = {
        "app": "Instrument Desk", "selected_method": item["title"],
        "method_id": method_id, "group": item["group"], "formula": item["formula"],
        "explanation": item["explanation"], "assumptions": item["assumption"],
        "input_guide": input_guide(method_id),
        "context_note": "Last calculated inputs only. Unsubmitted edits are not visible. Array previews may be truncated; only the last five working rows are included.",
        "last_inputs": {f["name"]: state.get("inputs", {}).get(f["name"])
                        for f in item["fields"]},
    }
    if "error" in state:
        context["calculation_error"] = state["error"]
    if "output" in state:
        output = state["output"]
        context["result"] = {k: output[k] for k in ("value", "metrics", "converged", "note", "reference_note") if k in output}
        context["result"]["recorded_rows"] = len(output.get("rows", []))
        context["result"]["last_working_rows"] = output.get("rows", [])[-5:]
        context["result"]["available_factors"] = list(output.get("matrices", {}))
    return safe_value(context)


def result_help(method_id, state):
    if "error" in state:
        return error_help(method_id, state)
    output = state.get("output")
    if not output:
        return "Press **Calculate** first, then ask me to explain the result."
    value = safe_value(output["value"])
    if isinstance(value, (int, float)):
        value = f"{value:.11g}"
    else:
        value = json.dumps(value, ensure_ascii=False)
    lines = [f"For the **last calculation** using **{CATALOG[method_id]['title']}**, the displayed result is:",
             f"```text\n{value}\n```",
             "The method completed or met its stopping rule." if output["converged"] else
             "**The stopping rule was not met. This is an approximation at the iteration limit.**"]
    meanings = {
        "root": "This is an x estimate satisfying f(x)=0 approximately.",
        "fixed": "This estimates x=g(x). Check that your rearrangement represents the intended original equation.",
        "integral": "This estimates the definite integral between your limits.",
        "derivative": "This estimates the first derivative at your chosen x.",
        "ode": "This estimates y at your final x, starting from the given initial value.",
        "linear": "These are the solution entries for Ax=b, in column order.",
        "eigen": "This is an eigenvalue estimate; inspect the eigenvector and residual in the result.",
        "points": "This is the interpolated or fitted y value at your target x.",
    }
    if CATALOG[method_id]["kind"] in meanings:
        lines.append(meanings[CATALOG[method_id]["kind"]])
    if method_id == "golden_section":
        lines.append("The answer is the minimizer x; the f(x) metric is the objective value there.")
    if method_id == "gradient_descent":
        lines.append("The answer is a stationary-point estimate. This alone does not certify a minimum.")
    if output["metrics"]:
        lines.append("**Recorded measures:**")
        for name, measure in output["metrics"].items():
            formatted = f"{measure:.7g}" if isinstance(measure, (float, int, np.number)) else str(measure)
            lines.append(f"- {name}: {formatted}")
    if output.get("note"):
        lines.append(output["note"])
    lines.append("Open **Working Table / Iterations** for the recorded steps. A residual is not automatically the true solution error.")
    return "\n\n".join(lines)


def error_help(method_id, state):
    error = state.get("error", "")
    if not error:
        if state.get("output", {}).get("converged") is False:
            return ("**The iteration limit was reached.** Check the method's assumptions and starting inputs before increasing the limit.\n\n"
                    + CATALOG[method_id]["assumption"] + "\n\n" + state["output"].get("note", ""))
        return "The last calculation has no recorded error. If you have edited inputs, press **Calculate** first so I can see the new error."
    lower = error.lower()
    if "opposite signs" in lower:
        advice = ("Bisection needs a continuous function over a bracket whose endpoint values have opposite signs. "
                  "A same-sign bracket does not prove that the function has no roots.\n\n"
                  "For a separate worked example, enter `x^2 - 2`, **a=1**, **b=2**: f(1)=-1 and f(2)=2. "
                  "For your own equation, check endpoint signs and continuity before choosing the bracket.")
    elif "even number" in lower:
        advice = "For Simpson 1/3, change **Subintervals n** to a positive even value, such as **12**, then calculate."
    elif "multiple of 3" in lower:
        advice = "For Simpson 3/8, use a positive multiple of 3 for **Subintervals n**, such as **12**."
    elif "positive definite" in lower:
        advice = "Cholesky needs a real symmetric positive definite matrix. Check your matrix, or use Gaussian Elimination for a square nonsingular system that does not meet this condition."
    elif any(word in lower for word in ("expression", "domain", "unknown name", "supported function")):
        advice = EXPRESSION_GUIDE + "\n\nCheck denominators and function domains at every sample point, not only at the endpoints."
    elif any(word in lower for word in ("singular", "pivot", "diagonal", "independent")):
        advice = ("Check for dependent rows/columns and zero pivots. For elimination, enable partial pivoting. "
                  "For Jacobi/Gauss–Seidel, the diagonal must be nonzero; reordering may help but does not guarantee convergence.\n\n"
                  + CATALOG[method_id]["assumption"])
    else:
        advice = CATALOG[method_id]["assumption"] + "\n\nCheck the named input using **How to use → Method walkthrough**, or select **Reset** to restore a valid demonstration."
    return f"The last calculation reported:\n\n```text\n{error[:800]}\n```\n\n{advice}\n\nEdit the inputs and press **Calculate** again."


def brief_result(method_id, state):
    """A short, factual summary for the always-visible result card."""
    if "error" in state:
        return "The last calculation needs an input change: **" + state["error"] + "**. Use Input help or ask about the error below."
    output = state.get("output")
    if not output:
        return "Calculate an example to see its result explained here."
    value = output["value"]
    if not np.isscalar(value):
        return "Your solution is ready in Overview. Expand its factors or open Working Table / Iterations for the recorded steps. " + CATALOG[method_id]["assumption"]
    text = f"The result **{float(value):.11g}** is your {CATALOG[method_id]['title']} estimate. "
    if method_id == "bisection":
        metrics = output["metrics"]
        tolerance = state["inputs"]["tolerance"]
        text = f"The root estimate **{float(value):.11g}** approximately solves `{state['inputs']['f']} = 0`. "
        if not output["converged"]:
            return text + "The iteration limit was reached before meeting the stopping rule. Check Method Notes."
        count = len(output["rows"])
        if metrics.get("Residual |f(x)|", float("inf")) <= tolerance:
            return text + f"It stopped after **{count} iterations** because the residual **{metrics['Residual |f(x)|']:.5g}** is at or below tolerance **{tolerance:.1g}**."
        return text + f"It converged in **{count} iterations**: the interval bound **{metrics['Interval bound']:.5g}** is below tolerance **{tolerance:.1g}**. The residual is **{metrics['Residual |f(x)|']:.5g}**."
    return text + ("The method completed or met its stopping rule. " if output["converged"] else "The iteration limit was reached. ") + "Open Method Notes for its assumptions and stopping details."


def offline_answer(question, method_id, state):
    """Small topic matcher, deliberately labelled built-in help rather than AI."""
    q = question.lower()
    if "error bound" in q:
        if method_id == "bisection":
            return (brief_result(method_id, state) + "\n\nFor a continuous function with opposite endpoint signs, the midpoint is within **(b − a) / 2** of a root in the current bracket. Each halving reduces that bound by half. The residual |f(x)| is a different quantity.")
        return READ_RESULTS + "\n\n" + CATALOG[method_id]["assumption"]
    if "different interval" in q:
        return "You can change the interval in Set Your Inputs, then calculate again. " + CATALOG[method_id]["assumption"]
    if "why did it converge" in q:
        return brief_result(method_id, state) + "\n\n" + CATALOG[method_id]["assumption"]
    if "method details" in q:
        return CATALOG[method_id]["explanation"] + "\n\n" + CATALOG[method_id]["assumption"]
    if any(word in q for word in ("error", "fail", "wrong", "not working", "diverg", "limit reached")):
        return error_help(method_id, state)
    if any(word in q for word in ("result", "answer", "output", "converg")):
        return result_help(method_id, state)
    if any(word in q for word in ("tolerance", "residual", "accuracy", "accurate", "precision")):
        return READ_RESULTS + "\n\n**For this method:** " + CATALOG[method_id]["assumption"]
    if any(word in q for word in ("which method", "choose a method", "choose method", "select a method")):
        return METHOD_CHOOSER
    if any(word in q for word in ("syntax", "expression", "type equation", "write equation", "radian")):
        return EXPRESSION_GUIDE
    if any(word in q for word in ("download", "save", "export")):
        return "Use **Save calculation ↗** below the result to download a text record. For a CSV, open **Working Table / Iterations → Download table · CSV**. Compare methods has its own **Download comparison · CSV** button."
    if "compare" in q:
        return "Open **Compare methods**. Enter the same f(x), its derivative, a valid fixed-point rearrangement g(x), a bracket, starting value and tolerance. Press **Compare methods ↗**. Inspect the original |f(x)| and status for each method; iteration counts do not represent equal work."
    if any(word in q for word in ("input", "field", "parameter")):
        return "\n\n".join(f"**{row['Input']}:** {row['Meaning']}\n\nExample: `{row['Example']}`" for row in input_guide(method_id))
    if any(word in q for word in ("api", "chatbot", "deepseek", "groq", "grok")):
        return "Open **How to use → Connect AI** for setup. Built-in help needs no key. Groq, DeepSeek and Grok are separate providers; enable one with its matching key and an available model. The key stays in your server configuration."
    intro = "" if re.search(r"how|step|start|use|example|help", q) else "Built-in help covers usage, inputs, results and common errors. For a flexible conversation, connect an AI provider in **How to use → Connect AI**.\n\n"
    return intro + method_steps(method_id)
