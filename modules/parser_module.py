import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor
)


def parse_side(side: str):
    if not side or not side.strip():
        raise ValueError("Empty expression cannot be parsed.")

    transformations = (
        standard_transformations
        + (implicit_multiplication_application, convert_xor)
    )

    x, y, z, a, b, c, m, n = sp.symbols("x y z a b c m n")

    return parse_expr(
        side.strip(),
        transformations=transformations,
        local_dict={
            "x": x,
            "y": y,
            "z": z,
            "a": a,
            "b": b,
            "c": c,
            "m": m,
            "n": n
        }
    )


def parse_math_object(text: str):
    if not text or not text.strip():
        raise ValueError("Empty input cannot be parsed.")

    text = text.strip()

    if text.count("=") > 1:
        raise ValueError("Only one equal sign is supported.")

    if "=" in text:
        left, right = text.split("=", 1)
        left_expr = parse_side(left)
        right_expr = parse_side(right)

        return {
            "type": "equation",
            "left": left_expr,
            "right": right_expr,
            "normalized": sp.simplify(left_expr - right_expr),
            "raw": text
        }

    expr = parse_side(text)

    return {
        "type": "expression",
        "expr": expr,
        "normalized": sp.simplify(expr),
        "raw": text
    }
