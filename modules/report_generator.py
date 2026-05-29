def generate_notebook_report(
    analysis: dict,
    problem_title: str = "",
    mode: str = "Smart Notebook"
) -> str:
    steps = analysis.get("steps", [])
    records = analysis.get("records", [])
    summary = analysis.get("summary", {})

    lines = []

    lines.append("Smart Math Scratchpad - Learning Report")
    lines.append("=" * 55)
    lines.append(f"Mode: {mode}")

    if problem_title:
        lines.append(f"Problem: {problem_title}")

    lines.append("")

    lines.append("Student Steps:")
    for index, step in enumerate(steps, start=1):
        lines.append(f"Step {index}: {step}")

    lines.append("")
    lines.append("Summary:")
    lines.append(f"Total Transitions Checked: {summary.get('total_transitions', 0)}")
    lines.append(f"Correct: {summary.get('correct', 0)}")
    lines.append(f"Incorrect: {summary.get('incorrect', 0)}")
    lines.append(f"Warnings or Partially Correct: {summary.get('warnings', 0)}")
    lines.append(f"Cannot Verify: {summary.get('cannot_verify', 0)}")
    lines.append(f"Score: {summary.get('score', 0)}%")

    lines.append("")
    lines.append("Detailed Step Analysis:")
    lines.append("-" * 55)

    if not records:
        lines.append("No step transitions were analyzed.")
    else:
        for record in records:
            lines.append(
                f"Step {record['from_step_number']} to Step {record['to_step_number']}"
            )
            lines.append(f"Previous: {record['previous']}")
            lines.append(f"Current: {record['current']}")
            lines.append(f"Inferred Rule: {record['inferred_rule']}")
            lines.append(f"Status: {record['status']}")
            lines.append(f"Feedback Type: {record['type']}")
            lines.append(f"Engine: {record['engine']}")
            lines.append(f"Feedback: {record['message']}")
            lines.append(f"Hint: {record['hint']}")
            lines.append(f"Explanation: {record['explanation']}")
            lines.append("")

    lines.append("Recommended Next Step:")

    if summary.get("incorrect", 0) > 0:
        lines.append("Review the incorrect transformation steps and retry similar problems.")
    elif summary.get("warnings", 0) > 0:
        lines.append("Review domain conditions and missing solution cases.")
    else:
        lines.append("Continue practicing more advanced algebra transformations.")

    lines.append("")
    lines.append("End of Report")

    return "\n".join(lines)