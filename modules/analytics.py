from collections import Counter
from modules.database import get_all_sessions, get_session
from data.practice_problems import PRACTICE_PROBLEMS


def _load_full_sessions() -> list[dict]:
    session_summaries = get_all_sessions()
    full_sessions = []

    for item in session_summaries:
        session = get_session(item["id"])
        if session:
            full_sessions.append(session)

    return full_sessions


def _recommend_problem_names(mistake_counter: Counter, average_score: float) -> list[str]:
    recommendations = []

    mistake_to_problem = {
        "Distribution Error": "Expansion Practice",
        "Division Error": "Linear Equation 1",
        "Missing Solution": "Quadratic Solution",
        "Domain Condition": "Domain Condition",
        "CAS-Based Non-Equivalence": "Linear Equation 2",
        "Parsing Error or Unsupported Input": "Simplify Expression",
    }

    for mistake_type, _count in mistake_counter.most_common():
        problem_name = mistake_to_problem.get(mistake_type)
        if problem_name and problem_name not in recommendations:
            recommendations.append(problem_name)

    if average_score < 60:
        for name in ["Linear Equation 1", "Linear Equation 2", "Simplify Expression"]:
            if name not in recommendations:
                recommendations.append(name)

    elif average_score < 85:
        for name in ["Expansion Practice", "Quadratic Solution"]:
            if name not in recommendations:
                recommendations.append(name)

    else:
        for name in ["Domain Condition", "Quadratic Solution"]:
            if name not in recommendations:
                recommendations.append(name)

    if not recommendations:
        recommendations = ["Linear Equation 1", "Simplify Expression", "Expansion Practice"]

    return recommendations[:4]


def build_learning_dashboard() -> dict:
    sessions = _load_full_sessions()

    if not sessions:
        return {
            "has_data": False,
            "total_sessions": 0,
            "average_score": 0,
            "highest_score": 0,
            "lowest_score": 0,
            "status_counts": {},
            "mistake_counts": {},
            "rule_counts": {},
            "mode_counts": {},
            "low_score_sessions": [],
            "recommendations": [],
        }

    scores = []
    status_counter = Counter()
    mistake_counter = Counter()
    rule_counter = Counter()
    mode_counter = Counter()
    low_score_sessions = []

    for session in sessions:
        analysis = session.get("analysis", {})
        summary = analysis.get("summary", {})
        records = analysis.get("records", [])

        score = float(summary.get("score", 0))
        scores.append(score)
        mode_counter[session.get("mode", "Unknown")] += 1

        if score < 80:
            low_score_sessions.append(
                {
                    "id": session.get("id"),
                    "mode": session.get("mode"),
                    "problem_title": session.get("problem_title"),
                    "score": score,
                    "created_at": session.get("created_at"),
                }
            )

        for record in records:
            status = record.get("status", "Unknown")
            feedback_type = record.get("type", "Unknown")
            inferred_rule = record.get("inferred_rule", "Unknown")

            status_counter[status] += 1
            rule_counter[inferred_rule] += 1

            if status != "Correct":
                mistake_counter[feedback_type] += 1

    average_score = round(sum(scores) / len(scores), 1)
    highest_score = round(max(scores), 1)
    lowest_score = round(min(scores), 1)

    recommendation_names = _recommend_problem_names(mistake_counter, average_score)

    recommendations = []
    for name in recommendation_names:
        problem = PRACTICE_PROBLEMS.get(name)
        if problem:
            recommendations.append(
                {
                    "name": name,
                    "level": problem["level"],
                    "problem": problem["problem"],
                    "concept": problem["concept"],
                    "starter": problem["starter"],
                }
            )

    return {
        "has_data": True,
        "total_sessions": len(sessions),
        "average_score": average_score,
        "highest_score": highest_score,
        "lowest_score": lowest_score,
        "status_counts": dict(status_counter),
        "mistake_counts": dict(mistake_counter),
        "rule_counts": dict(rule_counter),
        "mode_counts": dict(mode_counter),
        "low_score_sessions": low_score_sessions[:5],
        "recommendations": recommendations,
    }


def generate_review_plan(dashboard: dict) -> str:
    lines = []

    lines.append("Smart Math Scratchpad - Adaptive Review Plan")
    lines.append("=" * 55)
    lines.append("")

    if not dashboard.get("has_data"):
        lines.append("No saved learning sessions were found.")
        lines.append("Start with Practice Mode and save at least one session.")
        lines.append("")
        lines.append("Recommended first practice:")
        lines.append("- Linear Equation 1")
        lines.append("- Simplify Expression")
        lines.append("- Expansion Practice")
        return "\n".join(lines)

    lines.append("Learning Summary:")
    lines.append(f"Total Saved Sessions: {dashboard['total_sessions']}")
    lines.append(f"Average Score: {dashboard['average_score']}%")
    lines.append(f"Highest Score: {dashboard['highest_score']}%")
    lines.append(f"Lowest Score: {dashboard['lowest_score']}%")
    lines.append("")

    lines.append("Status Summary:")
    for status, count in dashboard["status_counts"].items():
        lines.append(f"- {status}: {count}")

    lines.append("")
    lines.append("Most Common Mistakes:")
    if dashboard["mistake_counts"]:
        for mistake, count in sorted(
            dashboard["mistake_counts"].items(),
            key=lambda item: item[1],
            reverse=True
        ):
            lines.append(f"- {mistake}: {count}")
    else:
        lines.append("- No major mistake pattern found.")

    lines.append("")
    lines.append("Recommended Practice:")
    if dashboard["recommendations"]:
        for item in dashboard["recommendations"]:
            lines.append(f"- {item['name']} | {item['level']} | {item['concept']}")
            lines.append(f"  Problem: {item['problem']}")
    else:
        lines.append("- Continue with regular algebra practice.")

    lines.append("")
    lines.append("Review Advice:")
    average_score = dashboard["average_score"]

    if average_score < 60:
        lines.append("Focus on easy linear equations and expression simplification first.")
    elif average_score < 85:
        lines.append("Review mistakes and continue with medium-level expansion and equation-solving problems.")
    else:
        lines.append("Your performance is strong. Try harder problems involving domain conditions and missing solutions.")

    lines.append("")
    lines.append("End of Review Plan")

    return "\n".join(lines)
