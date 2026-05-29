from modules.rule_inference import infer_rule
from modules.verifier import verify_step


def split_notebook_steps(notebook_text: str) -> list[str]:
    if not notebook_text:
        return []

    return [
        line.strip()
        for line in notebook_text.splitlines()
        if line.strip()
    ]


def analyze_notebook(notebook_text: str) -> dict:
    steps = split_notebook_steps(notebook_text)
    records = []

    if len(steps) < 2:
        return {
            "steps": steps,
            "records": [],
            "summary": {
                "total_transitions": 0,
                "correct": 0,
                "incorrect": 0,
                "warnings": 0,
                "cannot_verify": 0,
                "score": 0
            },
            "message": "Please enter at least two algebra steps."
        }

    for index in range(len(steps) - 1):
        previous_step = steps[index]
        current_step = steps[index + 1]

        inferred_rule = infer_rule(previous_step, current_step)
        result = verify_step(previous_step, current_step, inferred_rule)

        records.append(
            {
                "transition_number": index + 1,
                "from_step_number": index + 1,
                "to_step_number": index + 2,
                "previous": previous_step,
                "current": current_step,
                "inferred_rule": inferred_rule,
                "status": result["status"],
                "type": result["type"],
                "message": result["message"],
                "hint": result["hint"],
                "explanation": result["explanation"],
                "engine": result.get("engine", "Prototype Logic")
            }
        )

    total_transitions = len(records)
    correct = sum(1 for record in records if record["status"] == "Correct")
    incorrect = sum(1 for record in records if record["status"] == "Incorrect")
    warnings = sum(
        1 for record in records
        if record["status"] in ["Warning", "Partially Correct"]
    )
    cannot_verify = sum(
        1 for record in records
        if record["status"] == "Cannot Verify"
    )

    score = round((correct / total_transitions) * 100, 1) if total_transitions else 0

    return {
        "steps": steps,
        "records": records,
        "summary": {
            "total_transitions": total_transitions,
            "correct": correct,
            "incorrect": incorrect,
            "warnings": warnings,
            "cannot_verify": cannot_verify,
            "score": score
        },
        "message": "Notebook analysis completed."
    }