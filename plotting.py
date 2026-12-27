"""Interactive curves and matrix plots, separate from the numerical routines."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from input_helpers import parse_function

INK = "#b5e8e2"
ORANGE = "#ffb277"
MUTED = "#99b2c6"
PAPER = "#101c2b"


def canvas():
    fig, ax = plt.subplots(figsize=(7.8, 3.8), dpi=130)
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#3e5467")
    ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=8)
    ax.grid(color="#2b4053", linewidth=0.7, linestyle="--", alpha=0.8)
    ax.set_axisbelow(True)
    return fig, ax


def sample(f, grid):
    values = []
    for x in grid:
        try:
            values.append(f(float(x)))
        except (ValueError, OverflowError, ZeroDivisionError):
            values.append(np.nan)
    return np.array(values)


def make_plot(item, inputs, output):
    kind = item["kind"]
    fig, ax = canvas()
    if "plot_x" in output:
        ax.plot(output["plot_x"], output["plot_y"], color=INK, lw=2.2, label="Approximation")
        if "data_x" in output:
            ax.scatter(output["data_x"], output["data_y"], color=ORANGE, edgecolors=PAPER, s=45, zorder=5, label="Data points")
        if kind == "points":
            ax.scatter([inputs["target"]], [output["value"]], marker="D", color=ORANGE, s=40, zorder=6, label="Evaluation")
        ax.set_xlabel("x", color=MUTED)
        ax.set_ylabel("y", color=MUTED)
        ax.legend(frameon=False, fontsize=8, labelcolor=INK)
    elif kind in ("root", "fixed", "integral", "derivative", "optimization"):
        expression = inputs.get("f", inputs.get("g", "x"))
        f = parse_function(expression)
        center = float(output["value"])
        if kind in ("root", "optimization", "fixed"):
            candidates = [center] + [float(inputs[k]) for k in ("a", "b", "x0", "x1") if k in inputs]
            low, high = min(candidates), max(candidates)
            padding = max((high - low) * 0.15, 0.3)
            low, high = low - padding, high + padding
        elif kind == "integral":
            low, high = inputs["a"], inputs["b"]
        else:
            center = inputs["x"]
            low, high = center - 1, center + 1
        grid = np.linspace(low, high, 400)
        values = sample(f, grid)
        ax.axhline(0, color="#6d8798", lw=0.8)
        ax.plot(grid, values, color=INK, lw=2.2, label="g(x)" if kind == "fixed" else "f(x)")
        if kind == "integral":
            ax.fill_between(grid, values, 0, color=ORANGE, alpha=0.16)
        elif kind == "derivative":
            value = f(center)
            tangent = value + output["value"] * (grid - center)
            ax.plot(grid, tangent, color=ORANGE, ls="--", lw=1.5, label="Estimated tangent")
            ax.scatter([center], [value], color=ORANGE, s=45, zorder=5)
        else:
            value = f(center)
            ax.axvline(center, color=ORANGE, ls=(0, (4, 4)), lw=1)
            ax.scatter([center], [value], color=ORANGE, s=55, edgecolors=PAPER, linewidths=1.5, zorder=6, label="Estimate")
            if kind == "fixed":
                ax.plot(grid, grid, color=MUTED, ls="--", lw=1, label="y = x")
        ax.set_xlabel("x", color=MUTED)
        ax.set_ylabel("g(x)" if kind == "fixed" else "f(x)", color=MUTED)
        ax.legend(frameon=False, fontsize=8, loc="best", labelcolor=INK)
    elif kind in ("linear", "eigen") and output["rows"] and "Residual" in output["rows"][0] and "Iteration" in output["rows"][0]:
        iterations = [row["Iteration"] for row in output["rows"]]
        residuals = [max(row["Residual"], np.finfo(float).tiny) for row in output["rows"]]
        ax.semilogy(iterations, residuals, color=ORANGE, marker="o", markersize=3, lw=1.5)
        ax.set_xlabel("Iteration", color=MUTED)
        ax.set_ylabel("Residual (log scale)", color=MUTED)
    elif kind in ("linear", "matrix", "eigen"):
        matrices = output.get("matrices", {})
        if matrices:
            name, values = next(iter(matrices.items()))
            values = np.asarray(values)
            ax.imshow(values, cmap="BrBG", aspect="auto")
            ax.grid(False)
            ax.set_title(name, loc="left", color=INK, fontsize=11, pad=12)
            ax.set_xticks(range(values.shape[1]), [str(i + 1) for i in range(values.shape[1])])
            ax.set_yticks(range(values.shape[0]), [str(i + 1) for i in range(values.shape[0])])
            if values.size <= 64:
                minimum, maximum = np.min(values), np.max(values)
                for (i, j), value in np.ndenumerate(values):
                    relative = (value - minimum) / (maximum - minimum) if maximum != minimum else 0.5
                    color = "white" if relative < 0.2 or relative > 0.8 else INK
                    ax.text(j, i, f"{value:.3g}", ha="center", va="center", color=color, fontsize=11)
        else:
            plt.close(fig)
            return None
    else:
        plt.close(fig)
        return None
    fig.tight_layout(pad=1.4)
    return fig


def interactive_plot(item, inputs, output):
    """Interactive curves; matrix views retain the simple Matplotlib renderer."""
    import plotly.graph_objects as go
    kind = item['kind']
    if 'plot_x' not in output and kind not in ('root', 'fixed', 'integral', 'derivative', 'optimization'):
        return None
    fig = go.Figure()

    def curve(x, y, name, color='#8ee7db', dashed=False, fill=None):
        fig.add_trace(go.Scatter(x=list(x), y=list(y), name=name, mode='lines',
                                line=dict(color=color, width=2.5, dash='dash' if dashed else 'solid'),
                                fill=fill, fillcolor='rgba(107,222,204,.13)', connectgaps=False,
                                hovertemplate='x = %{x:.8g}<br>y = %{y:.8g}<extra>%{fullData.name}</extra>'))

    def points(x, y, name):
        fig.add_trace(go.Scatter(x=list(x), y=list(y), name=name, mode='markers',
                                marker=dict(color='#ffb277', size=11, line=dict(color='#142433', width=2)),
                                hovertemplate='x = %{x:.10g}<br>y = %{y:.10g}<extra>%{fullData.name}</extra>'))

    ylabel = 'y'
    if 'plot_x' in output:
        curve(output['plot_x'], output['plot_y'], 'Approximation')
        if 'data_x' in output:
            points(output['data_x'], output['data_y'], 'Data points')
        if kind == 'points':
            points([inputs['target']], [output['value']], 'Evaluation')
    else:
        f = parse_function(inputs.get('f', inputs.get('g', 'x')))
        center = float(output['value'])
        if kind in ('root', 'fixed', 'optimization'):
            candidates = [center] + [float(inputs[k]) for k in ('a', 'b', 'x0', 'x1') if k in inputs]
            low, high = min(candidates), max(candidates)
            padding = max((high - low) * .2, .2)
            low, high = low - padding, high + padding
        elif kind == 'integral':
            low, high = inputs['a'], inputs['b']
        else:
            center = inputs['x']
            low, high = center - 1, center + 1
        grid = np.linspace(low, high, 400)
        values = sample(f, grid)
        ylabel = 'g(x)' if kind == 'fixed' else 'f(x)'
        curve(grid, values, ylabel, fill='tozeroy' if kind == 'integral' else None)
        if kind == 'derivative':
            curve(grid, f(center) + output['value'] * (grid - center), 'Estimated tangent', '#ffb277', True)
            points([center], [f(center)], 'Evaluation')
        elif kind != 'integral':
            fig.add_vline(x=center, line_color='#ffb277', line_dash='dash', line_width=1)
            points([center], [f(center)], 'Estimate')
            if kind == 'fixed':
                curve(grid, grid, 'y = x', '#9caed4', True)
    axes = dict(showgrid=True, gridcolor='#293e51', gridwidth=1, zeroline=True,
                zerolinecolor='#668295', zerolinewidth=1, showline=True, linecolor='#466175',
                ticks='', tickfont=dict(size=12, color='#9db6ca'), fixedrange=False)
    fig.update_layout(height=294, margin=dict(l=44, r=8, t=32, b=36),
                      paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      font=dict(family='Arial, sans-serif', color='#c9dfea', size=12),
                      legend=dict(x=.015, y=.98, bgcolor='rgba(16,31,46,.85)', font=dict(size=12)),
                      xaxis=dict(**axes, title=dict(text='x', standoff=8)),
                      yaxis=dict(**axes, title=dict(text=ylabel, standoff=8)),
                      hovermode='closest', dragmode='zoom')
    return fig
