import sympy as sp
from modules.parser_module import parse_math_object


def _equations_have_same_solution_set(previous_norm, current_norm) -> bool:
    symbols = list(previous_norm.free_symbols.union(current_norm.free_symbols))

    if len(symbols) != 1:
        return False

    variable = symbols[0]

    try:
        previous_solutions = set(sp.solve(sp.Eq(previous_norm, 0), variable))
        current_solutions = set(sp.solve(sp.Eq(current_norm, 0), variable))

        if previous_solutions and current_solutions:
            return previous_solutions == current_solutions

    except Exception:
        return False

    return False


def _equations_are_scalar_multiples(previous_norm, current_norm) -> bool:
    try:
        if current_norm == 0:
            return False

        ratio = sp.simplify(previous_norm / current_norm)

        if ratio != 0 and not ratio.free_symbols:
            return True

    except Exception:
        return False

    return False


def check_equivalence(previous_step: str, current_step: str) -> bool:
    previous_obj = parse_math_object(previous_step)
    current_obj = parse_math_object(current_step)

    if previous_obj["type"] != current_obj["type"]:
        return False

    if previous_obj["type"] == "expression":
        difference = sp.simplify(previous_obj["normalized"] - current_obj["normalized"])
        return difference == 0

    previous_norm = sp.simplify(previous_obj["normalized"])
    current_norm = sp.simplify(current_obj["normalized"])

    direct_difference = sp.simplify(previous_norm - current_norm)

    if direct_difference == 0:
        return True

    if _equations_have_same_solution_set(previous_norm, current_norm):
        return True

    if _equations_are_scalar_multiples(previous_norm, current_norm):
        return True

    return False


def expand_expression(expr):
    return sp.expand(expr)


def simplify_expression(expr):
    return sp.simplify(expr)


def factor_expression(expr):
    return sp.factor(expr)


def multiply_expressions(left_expr, right_expr):
    return sp.expand(left_expr * right_expr)


def format_result(expr) -> str:
    return str(expr).replace("**", "^")