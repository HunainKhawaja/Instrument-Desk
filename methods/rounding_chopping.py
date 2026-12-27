"""Simulate decimal rounding and chopping to significant digits."""
from decimal import Decimal, localcontext, ROUND_DOWN, ROUND_HALF_UP
from .common import result


def solve(value, digits=4):
    number = Decimal(str(value))
    if not number.is_finite() or not 1 <= digits <= 15:
        raise ValueError("Use a finite number and 1 to 15 significant digits.")
    with localcontext() as context:
        context.prec = 350
        unit = Decimal(1).scaleb(number.adjusted() - digits + 1)
        chopped = number.quantize(unit, rounding=ROUND_DOWN)
        rounded = number.quantize(unit, rounding=ROUND_HALF_UP)
    rows = [{"Operation": "Original", "Value": str(number)},
            {"Operation": "Chopped", "Value": str(chopped)},
            {"Operation": "Rounded", "Value": str(rounded)}]
    return result(float(rounded), rows, "Decimal significant-digit simulation. Rounding uses half away from zero; chopping truncates toward zero.",
                  metrics={"Chopping error": float(abs(number - chopped)), "Rounding error": float(abs(number - rounded))})
