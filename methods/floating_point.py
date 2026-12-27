"""Inspect the IEEE 754 bits of a real number."""
import math
import struct
from .common import result


def solve(value, precision="32-bit"):
    if not math.isfinite(value):
        raise ValueError("Enter a finite real number.")
    single = precision == "32-bit"
    if precision not in ("32-bit", "64-bit"):
        raise ValueError("Choose 32-bit or 64-bit.")
    try:
        packed = struct.pack(">f" if single else ">d", value)
        stored = struct.unpack(">f" if single else ">d", packed)[0]
    except OverflowError as exc:
        raise ValueError("This number is too large for the selected precision.") from exc
    bits = "".join(f"{byte:08b}" for byte in packed)
    exponent_bits = 8 if single else 11
    exponent = bits[1:1 + exponent_bits]
    fraction = bits[1 + exponent_bits:]
    exponent_value = int(exponent, 2)
    bias = 127 if single else 1023
    classification = "zero" if exponent_value == 0 and int(fraction, 2) == 0 else "subnormal" if exponent_value == 0 else "normal"
    rows = [{"Field": "Sign", "Bits / value": bits[0]},
            {"Field": "Exponent bits", "Bits / value": exponent},
            {"Field": "Fraction bits", "Bits / value": fraction},
            {"Field": "Exponent bias", "Bits / value": str(bias)},
            {"Field": "Effective exponent", "Bits / value": str((exponent_value or 1) - bias)},
            {"Field": "Classification", "Bits / value": classification}]
    return result(stored, rows, "Input is first read as Python binary64. The error compares the selected storage format with that parsed input.",
                  metrics={"Storage difference": abs(value - stored)}, bits=bits)
