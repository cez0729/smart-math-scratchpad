from modules.algebra_engine import check_equivalence


def normalize_text(text: str) -> str:
    return text.replace(" ", "").lower()


def verify_step(previous_step: str, current_step: str, rule: str) -> dict:
    previous = normalize_text(previous_step)
    current = normalize_text(current_step)

    diagnosis_cases = {
        ("2(x+3)=10", "2x+6=10"): {
            "status": "Correct",
            "type": "Valid Transformation",
            "message": "Correct. This step is mathematically equivalent to the previous step.",
            "hint": "You correctly expanded the bracket.",
            "explanation": "The expression 2(x+3) expands to 2x+6 because both x and 3 are multiplied by 2."
        },
        ("2(x+3)=10", "2x+3=10"): {
            "status": "Incorrect",
            "type": "Distribution Error",
            "message": "Incorrect. Mistake Type: Distribution Error.",
            "hint": "Check how you expanded the bracket.",
            "explanation": "When expanding 2(x+3), both x and 3 must be multiplied by 2. The correct expansion is 2x+6."
        },
        ("2x=4", "x=2"): {
            "status": "Correct",
            "type": "Valid Division",
            "message": "Correct. Dividing both sides by 2 gives x=2.",
            "hint": "You divided both sides by the same non-zero value.",
            "explanation": "From 2x=4, dividing both sides by 2 gives x=2."
        },
        ("2x=4", "x=3"): {
            "status": "Incorrect",
            "type": "Division Error",
            "message": "Incorrect. Mistake Type: Division Error.",
            "hint": "Check the result of 4 divided by 2.",
            "explanation": "From 2x=4, dividing both sides by 2 gives x=2, not x=3."
        },
        ("x^2=9", "x=3"): {
            "status": "Partially Correct",
            "type": "Missing Solution",
            "message": "Partially correct. The solution x=-3 is missing.",
            "hint": "Remember that both positive and negative values can satisfy x^2=9.",
            "explanation": "The equation x^2=9 has two solutions: x=3 and x=-3."
        },
        ("x^2=x", "x=1"): {
            "status": "Warning",
            "type": "Domain Condition",
            "message": "Warning. This step is valid only if x is not zero.",
            "hint": "Be careful when dividing both sides by a variable.",
            "explanation": "From x^2=x, dividing by x assumes x is not zero. The original equation also has x=0 as a solution."
        }
    }

    result = diagnosis_cases.get((previous, current))

    if result:
        result["rule"] = rule
        result["engine"] = "Rule-based diagnosis"
        return result

    try:
        is_equivalent = check_equivalence(previous_step, current_step)

        if is_equivalent:
            return {
                "status": "Correct",
                "type": "CAS-Based Equivalence Check",
                "message": "Correct. SymPy verified that the two steps are mathematically equivalent.",
                "hint": "The two forms simplify to the same mathematical meaning.",
                "explanation": "The system parsed both steps into SymPy expressions and compared their simplified forms.",
                "rule": rule,
                "engine": "SymPy"
            }

        return {
            "status": "Incorrect",
            "type": "CAS-Based Non-Equivalence",
            "message": "Incorrect. SymPy found that the two steps are not mathematically equivalent.",
            "hint": "Review the algebraic transformation used in this step.",
            "explanation": "The system converted both steps into normalized SymPy forms, but their relationship did not match.",
            "rule": rule,
            "engine": "SymPy"
        }

    except Exception as error:
        return {
            "status": "Cannot Verify",
            "type": "Parsing Error or Unsupported Input",
            "message": "Cannot Verify. The system could not parse or verify this input.",
            "hint": "Try using clear algebraic notation, such as 2(x+3)=10 or 3x+2x-x.",
            "explanation": f"Technical detail: {str(error)}",
            "rule": rule,
            "engine": "SymPy"
        }