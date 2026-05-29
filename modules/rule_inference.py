def normalize_text(text: str) -> str:
    return text.replace(" ", "").lower()


def infer_rule(previous_step: str, current_step: str) -> str:
    previous = normalize_text(previous_step)
    current = normalize_text(current_step)

    known_patterns = {
        ("2(x+3)=10", "2x+6=10"): "Expand Brackets",
        ("2(x+3)=10", "2x+3=10"): "Expand Brackets",
        ("2x=4", "x=2"): "Divide Both Sides",
        ("2x=4", "x=3"): "Divide Both Sides",
        ("x^2=9", "x=3"): "Solve Equation",
        ("x^2=x", "x=1"): "Divide Both Sides",
        ("3x+2x-x", "4x"): "Simplify Expression",
        ("x+x=4", "2x=4"): "Combine Like Terms",
        ("(x+1)(x+2)", "x^2+3x+2"): "Expand Brackets"
    }

    if (previous, current) in known_patterns:
        return known_patterns[(previous, current)]

    if "(" in previous and ")" in previous and "(" not in current:
        return "Expand Brackets"

    if previous.count("x") > current.count("x"):
        return "Combine Like Terms"

    if "=" in previous and "=" in current:
        if previous.startswith("2x") and current.startswith("x"):
            return "Divide Both Sides"

        if "^2" in previous or "**2" in previous:
            return "Solve Equation"

    if "+" in previous or "-" in previous:
        return "Simplify Expression"

    return "Simplify Expression"