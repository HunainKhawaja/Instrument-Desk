"""First derivative from a centered difference."""
import math
from .common import result


def solve(f, x, h=0.001):
    if not math.isfinite(h) or h <= 0 or x + h == x or x - h == x:
        raise ValueError("Use a positive, finite step that changes x.")
    f(x)  # A derivative requires the function to be defined at the target.
    left, right = f(x - h), f(x + h)
    value = (right - left) / (2 * h)
    return result(value, [{"x": x - h, "f(x)": left}, {"x": x + h, "f(x)": right}],
                  "Second-order truncation error O(h^2) for a sufficiently smooth function. Very small h can amplify round-off.", metrics={"Step h": h})
