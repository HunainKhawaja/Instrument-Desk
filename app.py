"""Instrument Desk: a Streamlit interface for the separate numerical methods.

Read in this order: catalog.py -> a method file -> run_method() -> workbench().
"""
from pathlib import Path
from html import escape
import json
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.integrate import quad
from scipy.optimize import brentq
import streamlit as st
from catalog import CATALOG, GROUPS
from input_helpers import parse_function, parse_vector, parse_matrix
from plotting import make_plot, interactive_plot, canvas, INK, ORANGE
from desk_help import render_assistant, render_manual
from help_content import field_help
from appearance import apply_theme, icon, top_bar, workspace_header, set_view
from motion import install_motion, render_motion_hero, sync_motion

ROOT = Path(__file__).parent
st.set_page_config(page_title="Instrument Desk · Numerical Calculator", page_icon="◧", layout="wide", initial_sidebar_state="expanded")
apply_theme()
install_motion()


def number(value, digits=9):
    if value is None:
        return "Undefined"
    if np.isposinf(value):
        return "∞"
    if np.isneginf(value):
        return "−∞"
    return f"{float(value):.{digits}g}"


def default_inputs(item):
    return {field["name"]: field["default"] for field in item["fields"]}


def show_table(frame, **options):
    # Keep small errors and close estimates visible instead of rounding to zero.
    columns = {name: st.column_config.NumberColumn(format="%.11g")
               for name in frame.select_dtypes(include="number").columns}
    st.dataframe(frame, column_config=columns, hide_index=True, width="stretch", **options)


def run_method(item, inputs):
    """Convert text inputs, then call the selected Python method."""
    arguments = inputs.copy()
    for field in item["fields"]:
        key, kind = field["name"], field["kind"]
        if kind in ("function", "ode_function"):
            variables = ("x", "y") if kind == "ode_function" else ("x",)
            arguments[key] = parse_function(inputs[key], variables)
        elif kind == "vector":
            arguments[key] = parse_vector(inputs[key])
        elif kind == "matrix":
            arguments[key] = parse_matrix(inputs[key])
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        output = item["solve"](**arguments)
    # An independent reference is useful, but it is not an exact-error certificate.
    if item["kind"] == "integral":
        try:
            with warnings.catch_warnings(record=True) as notices:
                reference, estimate = quad(arguments["f"], arguments["a"], arguments["b"], limit=100)
            if not notices:
                output["metrics"]["Difference vs SciPy"] = abs(output["value"] - reference)
                output["reference_note"] = f"Independent adaptive quadrature: {reference:.12g}. Its estimated absolute error is {estimate:.3g}. The difference is not a guaranteed true error."
            else:
                output["reference_note"] = "The independent quadrature check issued a warning; no reference difference is shown."
        except (ValueError, ArithmeticError):
            output["reference_note"] = "An independent quadrature reference was unavailable for this input."
    if item["kind"] != "matrix" or not np.isscalar(output["value"]):
        if not np.all(np.isfinite(np.asarray(output["value"], dtype=float))):
            raise ValueError("The calculation overflowed. Reduce the input scale or change the parameters.")
    return output


def reset_example(method_id):
    # Explicitly update widget state so the browser resets its visible fields too.
    for field in CATALOG[method_id]["fields"]:
        st.session_state[f"input_{method_id}_{field['name']}"] = field["default"]
    st.session_state.pop(f"run_{method_id}", None)


def input_widget(field, method_id):
    kind, label = field["kind"], field["label"]
    key = f"input_{method_id}_{field['name']}"
    saved = st.session_state.get(f"run_{method_id}", {}).get("inputs", {})
    default = saved.get(field["name"], field["default"])
    if kind == "matrix":
        return st.text_area(label, default, height=108, key=key, help="One row per line. Separate entries with commas or spaces; semicolons also separate rows.")
    if kind in ("function", "ode_function", "vector"):
        return st.text_input(label, default, key=key, help=field_help(field))
    if kind == "checkbox":
        return st.checkbox(label, default, key=key)
    if kind == "choice":
        return st.selectbox(label, field["options"], index=field["options"].index(default), key=key)
    settings = {name: field[name] for name in ("min_value", "max_value", "format") if name in field}
    if kind == "integer":
        return st.number_input(label, value=int(default), step=1, key=key, help=field_help(field), **settings)
    return st.number_input(label, value=float(default), key=key, help=field_help(field), **settings)


def input_form(method_id, item):
    inputs = {}
    with st.container(key="input_panel"):
        with st.container(key="input_heading"):
            title, toggle = st.columns([1.5, 1], gap="small", vertical_alignment="center")
            with title:
                st.html(f'<div class="panel-heading">{icon("sliders")}Set Your Inputs</div>')
            with toggle:
                st.toggle("Show Ask Desk", value=True, key="show_desk_help")
        with st.form(f"form_{method_id}", border=False):
            fields = item["fields"]
            index = 0
            while index < len(fields):
                field = fields[index]
                numeric = field["kind"] in ("number", "integer")
                next_numeric = index + 1 < len(fields) and fields[index + 1]["kind"] in ("number", "integer")
                if numeric and next_numeric:
                    columns = st.columns(2)
                    for column, current in zip(columns, fields[index:index + 2]):
                        with column:
                            inputs[current["name"]] = input_widget(current, method_id)
                    index += 2
                else:
                    inputs[field["name"]] = input_widget(field, method_id)
                    index += 1
            primary, secondary = st.columns([1.9, 1], gap="small")
            with primary:
                submitted = st.form_submit_button("Calculate Root" if item["kind"] in ("root", "fixed") else "Calculate", icon=":material/play_arrow:", type="primary", width="stretch", key=f"calculate_{method_id}")
            with secondary:
                st.form_submit_button("Reset", icon=":material/sync:", on_click=reset_example, args=(method_id,), width="stretch", key=f"reset_{method_id}")
        example = next((f["default"] for f in fields if f["kind"] in ("function", "ode_function")), None)
        if example is not None:
            default = default_inputs(item)
            bounds = f" &nbsp; (a = {default['a']:g}, b = {default['b']:g})" if "a" in default and "b" in default else ""
            st.html(f'<div class="example-note">{icon("sparkles", 16)}<span>Use example: &nbsp; <em>{escape(str(example))}{bounds}</em></span></div>')
        else:
            st.html('<div class="example-note">Reset loads a complete example for this method.</div>')
    with st.container(key="method_glance"):
        with st.expander("Method at a Glance", icon=":material/menu_book:", expanded=True):
            st.write("Keep a bracket [a, b] with a sign change, and repeat:" if method_id == "bisection" else item["explanation"])
            st.latex(item["formula"])
    return submitted, inputs


def result_label(item, method_id):
    if item["kind"] in ("root", "fixed"):
        return "ROOT ESTIMATE"
    if item["kind"] == "integral":
        return "INTEGRAL ESTIMATE"
    if item["kind"] == "derivative":
        return "DERIVATIVE ESTIMATE"
    if item["kind"] == "ode":
        return "Y AT FINAL X"
    if item["kind"] == "optimization":
        return "STATIONARY POINT" if method_id == "gradient_descent" else "MINIMIZER ESTIMATE"
    if item["kind"] == "eigen":
        return "EIGENVALUE ESTIMATE"
    return {"error_analysis": "ABSOLUTE ERROR", "rounding_chopping": "ROUNDED VALUE",
            "floating_point": "STORED VALUE", "conditioning": "2-NORM CONDITION NUMBER",
            "svd": "SINGULAR VALUES", "gram_schmidt": "ORTHONORMAL BASIS", "qr_factorization": "QR FACTORS"}.get(method_id, "SOLUTION" if item["kind"] == "linear" else "ESTIMATED VALUE")


def draw_readout(item, method_id, inputs, output):
    value = output["value"]
    if np.isscalar(value):
        display = number(value, 11)
    else:
        array = np.asarray(value)
        if array.ndim == 2:
            display = f"{array.shape[0]} × {array.shape[1]} matrix"
        elif len(array) <= 4:
            display = "[ " + ", ".join(number(v, 5) for v in array) + " ]"
        else:
            display = f"{len(array)} values"
    converged = output["converged"]
    status = "COMPLETE" if converged else "LIMIT REACHED"
    if "max_iterations" in [f["name"] for f in item["fields"]] and converged:
        status = "CONVERGED"
    expression = inputs.get("f", inputs.get("g", ""))
    detail = f" · {escape(expression)}" + (" = 0" if item["kind"] == "root" else "") if expression else ""
    description = "From your last calculation" + detail
    st.html(f'<div class="readout"><div class="readout-top"><span>{icon("target", 19)}{result_label(item, method_id)}</span><span class="status-pill {"warning" if not converged else ""}">{icon("check", 14)}{status}</span></div><div class="readout-value">{escape(display)}</div><div class="readout-bottom">{description}</div></div>')
    metrics = list(output["metrics"].items())[:2]
    if output["rows"] and "Iteration" in output["rows"][0]:
        metrics.insert(0, ("Iterations", len(output["rows"])))
    if not metrics:
        metrics = [("Recorded steps", len(output["rows"])), ("Precision", "float64")]
    stats = ""
    for index, (label, value) in enumerate(metrics[:3]):
        text = value if isinstance(value, str) else number(value, 5)
        stats += f'<div class="stat">{icon(["layers", "sigma", "bounds"][index], 18)}<div><div class="stat-label">{escape(label)}</div><div class="stat-value">{escape(text)}</div></div></div>'
    st.html(f'<div class="stats">{stats}</div>')


def render_output(method_id, item, inputs, output):
    draw_readout(item, method_id, inputs, output)
    if not output["converged"]:
        st.warning(output["note"])
    with st.container(key="result_panel"):
        graph, working, notes = st.tabs([":material/layers: Overview", ":material/table: Working Table / Iterations", ":material/description: Method Notes"])
        with graph:
            chart_title = "f(x) and Root Estimate" if item["kind"] == "root" else "Your calculation, visualized"
            st.html(f'<div class="chart-title">{chart_title}</div>')
            interactive = interactive_plot(item, inputs, output)
            figure = make_plot(item, inputs, output) if interactive is None else None
            if interactive is not None:
                st.plotly_chart(interactive, width="stretch", theme=None, key=f"plot_{method_id}",
                                config={"displayModeBar": True, "displaylogo": False, "scrollZoom": False,
                                        "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d", "pan2d"]})
            elif figure is not None:
                st.pyplot(figure, width="stretch")
                plt.close(figure)
            elif "bits" in output:
                bits = output["bits"]
                exponent_size = 8 if len(bits) == 32 else 11
                st.code(f'{bits[0]} | {bits[1:1 + exponent_size]} | {bits[1 + exponent_size:]}', language=None)
                st.caption("Sign | Exponent | Fraction")
            elif output["rows"]:
                show_table(pd.DataFrame(output["rows"]))
            if not np.isscalar(output["value"]) and np.asarray(output["value"]).ndim == 1:
                show_table(pd.DataFrame({"Index": np.arange(1, len(output["value"]) + 1), "Value": output["value"]}))
            for label, matrix in output.get("matrices", {}).items():
                with st.expander(label):
                    show_table(pd.DataFrame(matrix))
        with working:
            if output["rows"]:
                frame = pd.DataFrame(output["rows"])
                show_table(frame, height=min(390, len(frame) * 35 + 40))
                st.download_button("Download table · CSV", frame.to_csv(index=False), f"{method_id}_table.csv", "text/csv", key=f"csv_{method_id}")
            else:
                st.info("This result uses a direct factorization or met the stopping condition at the starting point. Inspect the factors or solution in Overview.")
        with notes:
            st.write(item["assumption"])
            st.write(output["note"])
            if output.get("reference_note"):
                st.info(output["reference_note"])
            st.caption("Error measures are labelled individually. A small residual is not necessarily a small solution error for an ill-conditioned problem.")
            with st.expander("Open the Python method"):
                st.code((ROOT / item["file"]).read_text(), language="python")
    run_text = f"Instrument Desk | {item['title']}\n\nINPUTS\n{json.dumps(inputs, indent=2)}\n\nRESULT\n{output['value']}\n\nMEASURES\n{output['metrics']}\n\nCONVERGED / COMPLETED\n{output['converged']}\n\nNOTES\n{item['assumption']}\n{output['note']}\n"
    if output["rows"]:
        run_text += "\nWORKING TABLE\n" + pd.DataFrame(output["rows"]).to_csv(index=False)
    with st.container(key="save_calculation"):
        st.download_button("Save calculation ↗", run_text, f"{method_id}_calculation.txt", "text/plain", key=f"export_{method_id}")


def workbench(method_id):
    item = CATALOG[method_id]
    show_help = st.session_state.get("show_desk_help", True)
    with st.container(key="workbench"):
        columns = st.columns([1, 1.45, 1] if show_help else [1, 1.65], gap="medium")
    left, right = columns[:2]
    with left:
        submitted, inputs = input_form(method_id, item)
    state_key = f"run_{method_id}"
    if state_key not in st.session_state or submitted:
        try:
            output = run_method(item, inputs)
            st.session_state[state_key] = {"inputs": inputs, "output": output}
        except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
            st.session_state[state_key] = {"inputs": inputs, "error": str(exc)}
    with right:
        state = st.session_state[state_key]
        if "error" in state:
            st.error(state["error"])
            st.info("Adjust the input and calculate again, or load the example with Reset.")
        else:
            render_output(method_id, item, state["inputs"], state["output"])
    if show_help:
        with columns[2]:
            render_assistant(method_id, state)


def compare_roots():
    st.caption("Use the same f(x) for all methods. The fixed-point rearrangement and derivative must correspond to this function.")
    st.caption("Each method uses its own stopping rule: Bisection uses residual or interval width; Newton/Secant use |f(x)|; fixed point uses |g(x)-x|. Iteration counts do not measure equal computational work.")
    with st.form("compare_form"):
        left, right = st.columns(2)
        with left:
            expression = st.text_input("Function f(x)", "x^3 - x - 2")
            derivative = st.text_input("Derivative f′(x)", "3*x^2 - 1")
            g_expression = st.text_input("Rearrangement g(x)", "(x + 2)^(1/3)")
        with right:
            c1, c2 = st.columns(2)
            a = c1.number_input("Bracket / first estimate", value=1.0)
            b = c2.number_input("Bracket / second estimate", value=2.0)
            start = st.number_input("Newton & fixed-point starting x", value=1.5)
            c1, c2 = st.columns(2)
            tolerance = c1.number_input("Shared tolerance", value=1e-6, min_value=1e-14, max_value=1.0, format="%.1e")
            limit = c2.number_input("Shared iteration limit", value=100, min_value=1, max_value=5000)
        submitted = st.form_submit_button("Compare methods ↗", type="primary", key="compare_submit")
    if submitted:
        try:
            f = parse_function(expression)
            reference = None
            try:
                reference = brentq(f, a, b, xtol=1e-13)
            except (ValueError, ArithmeticError):
                pass
            methods = {
                "bisection": {"f": expression, "a": a, "b": b},
                "newton_raphson": {"f": expression, "derivative": derivative, "x0": start},
                "secant": {"f": expression, "x0": a, "x1": b},
                "fixed_point": {"g": g_expression, "x0": start},
            }
            rows, traces = [], {}
            for method_id, inputs in methods.items():
                inputs.update(tolerance=tolerance, max_iterations=limit)
                row = {"Method": CATALOG[method_id]["title"]}
                try:
                    output = run_method(CATALOG[method_id], inputs)
                    root = float(output["value"])
                    residual = abs(f(root))
                    status = "Converged" if output["converged"] else "Limit reached"
                    if method_id == "fixed_point" and residual > tolerance * 10:
                        status = "Does not satisfy the original f(x)"
                    row.update({"Root": root, "Iterations": len(output["rows"]), "Original |f(x)|": residual,
                                "Distance to reference": abs(root - reference) if reference is not None else None, "Status": status})
                    traces[row["Method"]] = [(entry["Iteration"], abs(f(entry["x"]))) for entry in output["rows"]]
                except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
                    row["Status"] = str(exc)
                rows.append(row)
            st.session_state["comparison"] = {"rows": rows, "traces": traces, "reference": reference, "expression": expression}
        except (ValueError, ArithmeticError) as exc:
            st.session_state["comparison"] = {"error": str(exc)}
    if "comparison" in st.session_state:
        data = st.session_state["comparison"]
        if "error" in data:
            st.error(data["error"])
            return
        st.caption(f"Last calculated equation: {data['expression']} = 0")
        frame = pd.DataFrame(data["rows"])
        show_table(frame)
        fig, ax = canvas()
        for index, (label, trace) in enumerate(data["traces"].items()):
            if trace:
                ax.semilogy([p[0] for p in trace], [max(p[1], 1e-16) for p in trace],
                            label=label, lw=1.7, color=[ORANGE, INK, "#7d905e", "#b59965"][index])
        ax.set_xlabel("Iteration", color=INK)
        ax.set_ylabel("Original |f(x)| · log scale", color=INK)
        if any(data["traces"].values()):
            ax.legend(frameon=False, labelcolor=INK)
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)
        if data["reference"] is not None:
            st.caption(f"SciPy Brent reference: {data['reference']:.12g}. This is a numerical reference, not an exact solution. If the interval contains multiple roots, methods may approach different roots. Residuals below 1e-16 are plotted at 1e-16.")
        else:
            st.caption("A bracketed reference was unavailable. Methods are still compared by their residual for the original equation.")
        st.download_button("Download comparison · CSV", frame.to_csv(index=False), "root_comparison.csv", "text/csv")
    else:
        st.info("Set the shared problem above, then compare the four methods.")


def method_library():
    query = st.text_input("Find a method", placeholder="Try Simpson, matrix, or Runge…")
    filtered = [item for item in CATALOG.values() if query.lower() in (item["title"] + " " + item["group"]).lower()]
    st.caption(f"{len(filtered)} methods · choose a group and method in the sidebar to calculate.")
    for group in GROUPS:
        items = [item for item in filtered if item["group"] == group]
        if not items:
            continue
        with st.expander(group, expanded=bool(query)):
            for item in items:
                st.html(f'<div class="library-card"><h3>{escape(item["title"])}</h3><p>{escape(item["explanation"])}</p></div>')
                st.latex(item["formula"])
                st.caption(item["assumption"])


with st.sidebar:
    st.html('<div class="brand"><span class="brand-mark">i.</span><span class="brand-name">Instrument<br>Desk</span></div><div class="eyebrow">YOUR WORKSPACE</div>')
    group = st.selectbox("Method group", GROUPS, label_visibility="collapsed", key="method_group")
    st.html(f'<div class="eyebrow">{"ROOT-FINDING METHODS" if group == GROUPS[0] else escape(group.split(" / ")[-1])}</div>')
    available = [key for key, value in CATALOG.items() if value["group"] == group]
    symbols = {"bisection": "adjust", "fixed_point": "circle", "newton_raphson": "bolt", "secant": "link"}
    method_id = st.radio("Choose a method", available, format_func=lambda key: f":material/{symbols.get(key, 'functions')}: {CATALOG[key]['title']}", label_visibility="collapsed", key=f"method_{group}", width="stretch")
    st.html(f'<div class="sidebar-note"><div class="eyebrow">BUILT FOR UNDERSTANDING</div><b>{len(CATALOG)} methods. One desk.</b>Every estimate has a story.<br>Follow the working, step by step.</div>')
    with st.container(key="sidebar_tour"):
        st.html('<div class="tour-title">Numerical Computing<br>Made Modern</div>')
        st.button("Take a 1-min tour", icon=":material/play_arrow:", key="open_tour", on_click=set_view, args=("How to use",))

top_bar(method_id)
render_motion_hero(method_id)
navigation = workspace_header(method_id)
with st.container(key="page_content"):
    if navigation == "Workbench":
        workbench(method_id)
    elif navigation == "Compare methods":
        compare_roots()
    elif navigation == "Method library":
        method_library()
    else:
        render_manual(method_id)
st.html('<div class="footer"><span>INSTRUMENT DESK · NUMERICAL COMPUTING</span><span>THINK. CALCULATE. UNDERSTAND.</span></div>')
sync_motion(method_id, navigation)
