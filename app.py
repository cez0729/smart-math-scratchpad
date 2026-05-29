import streamlit as st

from data.demo_cases import TOOL_EXAMPLES, NOTEBOOK_EXAMPLES
from data.practice_problems import PRACTICE_PROBLEMS

from modules.parser_module import parse_side
from modules.algebra_engine import (
    expand_expression,
    simplify_expression,
    factor_expression,
    multiply_expressions,
    format_result
)
from modules.notebook_analyzer import analyze_notebook
from modules.report_generator import generate_notebook_report
from modules.feedback import get_status_icon
from modules.database import (
    init_database,
    save_session,
    get_all_sessions,
    get_session,
    delete_session,
    delete_all_sessions
)
from modules.analytics import build_learning_dashboard, generate_review_plan


st.set_page_config(
    page_title="Smart Math Scratchpad",
    page_icon="M",
    layout="wide"
)


st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #111827 45%, #1e293b 100%);
        color: #f8fafc;
    }

    .block-container {
        padding-top: 2.4rem;
        padding-bottom: 2.4rem;
        max-width: 1180px;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #1e293b 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.25);
    }

    h1, h2, h3 {
        color: #f8fafc !important;
    }

    p, li, span, label {
        color: #e5e7eb !important;
    }

    input, textarea {
        border-radius: 12px !important;
        border: 1px solid rgba(148, 163, 184, 0.4) !important;
        background-color: #1f2937 !important;
        color: #f8fafc !important;
    }

    div[data-baseweb="select"] > div {
        border-radius: 12px !important;
        background-color: #1f2937 !important;
        border: 1px solid rgba(148, 163, 184, 0.4) !important;
    }

    .stButton > button {
        border-radius: 12px !important;
        padding: 0.55rem 1.1rem !important;
        font-weight: 700 !important;
        border: 1px solid rgba(59, 130, 246, 0.7) !important;
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: white !important;
    }

    div[data-testid="stAlert"] {
        border-radius: 16px !important;
    }

    code, pre {
        border-radius: 14px !important;
        background-color: #020617 !important;
        color: #e5e7eb !important;
    }

    .custom-card {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 18px;
        padding: 1.1rem;
        margin-bottom: 1rem;
        box-shadow: 0 14px 30px rgba(0, 0, 0, 0.22);
    }

    .highlight-card {
        background: linear-gradient(135deg, rgba(37, 99, 235, 0.28), rgba(14, 165, 233, 0.18));
        border: 1px solid rgba(96, 165, 250, 0.35);
        border-radius: 20px;
        padding: 1.3rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 16px 34px rgba(37, 99, 235, 0.16);
    }
    </style>
    """,
    unsafe_allow_html=True
)


init_database()


if "practice_analysis" not in st.session_state:
    st.session_state.practice_analysis = None

if "practice_report" not in st.session_state:
    st.session_state.practice_report = ""

if "practice_problem_title" not in st.session_state:
    st.session_state.practice_problem_title = ""

if "practice_solution_text" not in st.session_state:
    st.session_state.practice_solution_text = ""

if "notebook_analysis" not in st.session_state:
    st.session_state.notebook_analysis = None

if "notebook_report" not in st.session_state:
    st.session_state.notebook_report = ""

if "notebook_problem_title" not in st.session_state:
    st.session_state.notebook_problem_title = ""

if "notebook_solution_text" not in st.session_state:
    st.session_state.notebook_solution_text = ""

if "tool_results" not in st.session_state:
    st.session_state.tool_results = []


def render_summary_cards(analysis: dict):
    summary = analysis.get("summary", {})

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(
            f"""
            <div class="custom-card">
                <h4>Transitions</h4>
                <h2>{summary.get('total_transitions', 0)}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="custom-card">
                <h4>Correct</h4>
                <h2>{summary.get('correct', 0)}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="custom-card">
                <h4>Incorrect</h4>
                <h2>{summary.get('incorrect', 0)}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col4:
        st.markdown(
            f"""
            <div class="custom-card">
                <h4>Warnings</h4>
                <h2>{summary.get('warnings', 0)}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col5:
        st.markdown(
            f"""
            <div class="custom-card">
                <h4>Score</h4>
                <h2>{summary.get('score', 0)}%</h2>
            </div>
            """,
            unsafe_allow_html=True
        )


def render_analysis_details(analysis: dict):
    records = analysis.get("records", [])

    if not records:
        st.info("No step transition was analyzed.")
        return

    for record in records:
        icon = get_status_icon(record["status"])
        title = (
            f"{icon} Step {record['from_step_number']} to "
            f"Step {record['to_step_number']}: "
            f"{record['status']} - {record['type']}"
        )

        with st.expander(title):
            col_a, col_b = st.columns(2)

            with col_a:
                st.write("**Previous Step:**")
                st.code(record["previous"])

                st.write("**Current Step:**")
                st.code(record["current"])

            with col_b:
                st.write(f"**Inferred Rule:** {record['inferred_rule']}")
                st.write(f"**Status:** {record['status']}")
                st.write(f"**Feedback Type:** {record['type']}")
                st.write(f"**Engine:** {record['engine']}")

            st.write("**Feedback:**")
            st.info(record["message"])

            col_hint, col_exp = st.columns(2)

            with col_hint:
                st.write("**Hint:**")
                st.warning(record["hint"])

            with col_exp:
                st.write("**Explanation:**")
                st.info(record["explanation"])


def render_report(report_text: str, file_name: str):
    st.text_area("Learning Report", value=report_text, height=300)

    st.download_button(
        label="Download Report as TXT",
        data=report_text,
        file_name=file_name,
        mime="text/plain"
    )


st.sidebar.title("Smart Math Scratchpad")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Practice Mode",
        "Smart Notebook",
        "Algebra Tools",
        "Saved Sessions",
        "Learning Dashboard",
        "Help"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Practical Clean Version")
st.sidebar.caption("Streamlit + SymPy + SQLite")


if page == "Home":
    st.title("Smart Math Scratchpad")
    st.subheader("A practical algebra learning tool for step-by-step reasoning")

    st.markdown(
        """
        <div class="highlight-card">
            <h3>Main Purpose</h3>
            <p>
            This system helps students practice algebra by checking complete solution steps,
            identifying mistakes, generating hints, and saving learning sessions.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="custom-card">
                <h4>Practice Mode</h4>
                <p>Choose a problem, write a solution, and receive step-by-step feedback.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="custom-card">
                <h4>Smart Notebook</h4>
                <p>Use a free scratchpad to analyze any multi-step algebra solution.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="custom-card">
                <h4>Saved Sessions</h4>
                <p>Store and review previous practice records using SQLite.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.header("Cleaned System Design")
    st.write(
        "This version removes less practical demo pages and focuses on core learning functions: "
        "practice problems, full-step solution analysis, algebra tools, and persistent saved sessions."
    )


elif page == "Practice Mode":
    st.title("Practice Mode")

    st.markdown(
        """
        <div class="highlight-card">
            <h3>Guided Algebra Practice</h3>
            <p>
            Select a practice problem, write one algebra step per line, analyze your solution,
            and save the result for review.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_problem_name = st.selectbox(
        "Choose a Practice Problem",
        list(PRACTICE_PROBLEMS.keys())
    )

    problem = PRACTICE_PROBLEMS[selected_problem_name]

    col_problem, col_info = st.columns([2, 1])

    with col_problem:
        st.subheader("Problem")
        st.info(problem["problem"])

        solution_text = st.text_area(
            "Your Solution Steps",
            value=problem["starter"],
            height=260,
            help="Write one algebra step per line."
        )

        save_after_analysis = st.checkbox(
            "Save this session after analysis",
            value=True
        )

        if st.button("Analyze Solution", type="primary"):
            analysis = analyze_notebook(solution_text)
            report = generate_notebook_report(
                analysis,
                problem_title=problem["problem"],
                mode="Practice Mode"
            )

            st.session_state.practice_analysis = analysis
            st.session_state.practice_report = report
            st.session_state.practice_problem_title = problem["problem"]
            st.session_state.practice_solution_text = solution_text

            if save_after_analysis and analysis["summary"]["total_transitions"] > 0:
                session_id = save_session(
                    mode="Practice Mode",
                    problem_title=problem["problem"],
                    solution_text=solution_text,
                    analysis=analysis,
                    report_text=report
                )

                st.success(f"Analysis completed and saved as session #{session_id}.")
            else:
                st.success("Analysis completed.")

    with col_info:
        st.markdown(
            f"""
            <div class="custom-card">
                <h4>Problem Info</h4>
                <p><strong>Level:</strong> {problem['level']}</p>
                <p><strong>Concept:</strong> {problem['concept']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("**Expected format:**")
        st.code(
            "2(x+3)=10\n"
            "2x+6=10\n"
            "2x=4\n"
            "x=2"
        )

    st.divider()

    st.header("Analysis Result")

    if st.session_state.practice_analysis:
        render_summary_cards(st.session_state.practice_analysis)
        st.divider()
        render_analysis_details(st.session_state.practice_analysis)
        st.divider()
        render_report(st.session_state.practice_report, "practice_report.txt")
    else:
        st.info("No practice analysis yet.")


elif page == "Smart Notebook":
    st.title("Smart Notebook")

    st.markdown(
        """
        <div class="highlight-card">
            <h3>Free Algebra Scratchpad</h3>
            <p>
            Enter any algebra problem and your multi-step solution. The system analyzes each
            adjacent step and generates a learning report.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_notebook_name = st.selectbox(
        "Optional Example",
        list(NOTEBOOK_EXAMPLES.keys())
    )

    example = NOTEBOOK_EXAMPLES[selected_notebook_name]

    problem_title = st.text_input(
        "Problem Title",
        value="Custom Algebra Problem"
    )

    notebook_text = st.text_area(
        "Solution Steps",
        value=example["steps"],
        height=280,
        help="Write one algebra step per line."
    )

    save_notebook = st.checkbox(
        "Save this notebook session after analysis",
        value=True
    )

    if st.button("Analyze Notebook", type="primary"):
        analysis = analyze_notebook(notebook_text)
        report = generate_notebook_report(
            analysis,
            problem_title=problem_title,
            mode="Smart Notebook"
        )

        st.session_state.notebook_analysis = analysis
        st.session_state.notebook_report = report
        st.session_state.notebook_problem_title = problem_title
        st.session_state.notebook_solution_text = notebook_text

        if save_notebook and analysis["summary"]["total_transitions"] > 0:
            session_id = save_session(
                mode="Smart Notebook",
                problem_title=problem_title,
                solution_text=notebook_text,
                analysis=analysis,
                report_text=report
            )

            st.success(f"Notebook analyzed and saved as session #{session_id}.")
        else:
            st.success("Notebook analyzed.")

    st.divider()

    st.header("Notebook Result")

    if st.session_state.notebook_analysis:
        render_summary_cards(st.session_state.notebook_analysis)
        st.divider()
        render_analysis_details(st.session_state.notebook_analysis)
        st.divider()
        render_report(st.session_state.notebook_report, "notebook_report.txt")
    else:
        st.info("No notebook analysis yet.")


elif page == "Algebra Tools":
    st.title("Algebra Tools")

    st.markdown(
        """
        <div class="highlight-card">
            <h3>Algebra Transformation Tools</h3>
            <p>
            Use SymPy-powered tools to expand, simplify, factor, or multiply expressions.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    operation_options = ["Expand", "Simplify", "Factor", "Multiply"]

    selected_tool_name = st.selectbox(
        "Choose an Example",
        list(TOOL_EXAMPLES.keys())
    )

    selected_tool = TOOL_EXAMPLES[selected_tool_name]

    operation = st.selectbox(
        "Operation",
        operation_options,
        index=operation_options.index(selected_tool["operation"])
    )

    if operation == "Multiply":
        left_expr_text = st.text_input(
            "Left Expression",
            value=selected_tool["left"] if selected_tool["left"] else "a+b"
        )

        right_expr_text = st.text_input(
            "Right Expression",
            value=selected_tool["right"] if selected_tool["right"] else "a-b"
        )

    else:
        expression = st.text_input(
            "Expression",
            value=selected_tool["expression"] if selected_tool["expression"] else "(x+1)(x+2)"
        )

    if st.button("Run Algebra Tool", type="primary"):
        try:
            if operation == "Multiply":
                left_expr = parse_side(left_expr_text)
                right_expr = parse_side(right_expr_text)
                output = multiply_expressions(left_expr, right_expr)
                input_display = f"({left_expr_text})({right_expr_text})"

            else:
                parsed_expr = parse_side(expression)

                if operation == "Expand":
                    output = expand_expression(parsed_expr)
                elif operation == "Simplify":
                    output = simplify_expression(parsed_expr)
                elif operation == "Factor":
                    output = factor_expression(parsed_expr)
                else:
                    output = parsed_expr

                input_display = expression

            result_text = format_result(output)

            st.success("Result generated successfully.")

            col_a, col_b = st.columns(2)

            with col_a:
                st.write("**Input:**")
                st.code(input_display)

            with col_b:
                st.write("**Result:**")
                st.code(result_text)

            st.session_state.tool_results.append(
                {
                    "operation": operation,
                    "input": input_display,
                    "result": result_text
                }
            )

        except Exception as error:
            st.error("Cannot parse this expression. Please check the notation.")
            st.write(f"Technical detail: {str(error)}")

    st.divider()

    st.header("Recent Tool Results")

    if not st.session_state.tool_results:
        st.info("No algebra tool result yet.")
    else:
        for index, item in enumerate(reversed(st.session_state.tool_results[-5:]), start=1):
            with st.expander(f"Tool Result {index}: {item['operation']}"):
                st.write(f"**Input:** {item['input']}")
                st.write(f"**Result:** {item['result']}")
                st.write(f"**Operation:** {item['operation']}")


elif page == "Saved Sessions":
    st.title("Saved Sessions")

    st.markdown(
        """
        <div class="highlight-card">
            <h3>Persistent Learning Records</h3>
            <p>
            Saved sessions are stored in a local SQLite database, so they remain available
            after refreshing the page.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    sessions = get_all_sessions()

    if not sessions:
        st.info("No saved sessions yet. Analyze and save a Practice Mode or Smart Notebook session first.")
    else:
        col_count, col_delete = st.columns([3, 1])

        with col_count:
            st.write(f"Total saved sessions: {len(sessions)}")

        with col_delete:
            if st.button("Delete All Sessions"):
                delete_all_sessions()
                st.rerun()

        st.divider()

        for session in sessions:
            title = (
                f"Session #{session['id']} | "
                f"{session['mode']} | "
                f"Score: {session['score']}% | "
                f"{session['created_at']}"
            )

            with st.expander(title):
                full_session = get_session(session["id"])

                if full_session:
                    st.write(f"**Problem:** {full_session['problem_title']}")
                    st.write(f"**Mode:** {full_session['mode']}")
                    st.write(f"**Created At:** {full_session['created_at']}")
                    st.write(f"**Score:** {full_session['score']}%")

                    st.write("**Solution Steps:**")
                    st.code(full_session["solution_text"])

                    analysis = full_session["analysis"]

                    st.subheader("Summary")
                    render_summary_cards(analysis)

                    st.subheader("Step Details")
                    render_analysis_details(analysis)

                    st.subheader("Saved Report")
                    st.text_area(
                        f"Report for session {session['id']}",
                        value=full_session["report_text"],
                        height=260
                    )

                    st.download_button(
                        label="Download This Report",
                        data=full_session["report_text"],
                        file_name=f"session_{session['id']}_report.txt",
                        mime="text/plain"
                    )

                    if st.button(f"Delete Session #{session['id']}"):
                        delete_session(session["id"])
                        st.rerun()



elif page == "Learning Dashboard":
    st.title("Learning Dashboard")

    st.markdown(
        """
        <div class="highlight-card">
            <h3>Adaptive Learning Analytics</h3>
            <p>
            This dashboard analyzes saved practice sessions, identifies common mistake patterns,
            and recommends what the student should practice next.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    dashboard = build_learning_dashboard()
    review_plan = generate_review_plan(dashboard)

    if not dashboard["has_data"]:
        st.info("No saved sessions yet. Complete and save at least one Practice Mode or Smart Notebook session first.")

        st.header("Suggested Starting Path")
        st.write("1. Go to Practice Mode.")
        st.write("2. Complete Linear Equation 1.")
        st.write("3. Save the session.")
        st.write("4. Return to Learning Dashboard to view analytics.")

        st.text_area(
            "Starter Review Plan",
            value=review_plan,
            height=260
        )

    else:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(
                f"""
                <div class="custom-card">
                    <h4>Saved Sessions</h4>
                    <h2>{dashboard['total_sessions']}</h2>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:
            st.markdown(
                f"""
                <div class="custom-card">
                    <h4>Average Score</h4>
                    <h2>{dashboard['average_score']}%</h2>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col3:
            st.markdown(
                f"""
                <div class="custom-card">
                    <h4>Highest Score</h4>
                    <h2>{dashboard['highest_score']}%</h2>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col4:
            st.markdown(
                f"""
                <div class="custom-card">
                    <h4>Lowest Score</h4>
                    <h2>{dashboard['lowest_score']}%</h2>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.divider()

        col_left, col_right = st.columns(2)

        with col_left:
            st.header("Status Summary")

            if dashboard["status_counts"]:
                for status, count in dashboard["status_counts"].items():
                    st.write(f"**{status}:** {count}")
            else:
                st.info("No status data available.")

            st.header("Common Mistake Types")

            if dashboard["mistake_counts"]:
                for mistake, count in sorted(
                    dashboard["mistake_counts"].items(),
                    key=lambda item: item[1],
                    reverse=True
                ):
                    st.write(f"**{mistake}:** {count}")
            else:
                st.success("No major mistake pattern found.")

        with col_right:
            st.header("Most Practiced Rules")

            if dashboard["rule_counts"]:
                for rule, count in sorted(
                    dashboard["rule_counts"].items(),
                    key=lambda item: item[1],
                    reverse=True
                ):
                    st.write(f"**{rule}:** {count}")
            else:
                st.info("No rule data available.")

            st.header("Session Sources")

            if dashboard["mode_counts"]:
                for mode, count in dashboard["mode_counts"].items():
                    st.write(f"**{mode}:** {count}")

        st.divider()

        st.header("Recommended Practice")

        if dashboard["recommendations"]:
            for item in dashboard["recommendations"]:
                with st.expander(f"{item['name']} | {item['level']} | {item['concept']}"):
                    st.write(f"**Problem:** {item['problem']}")
                    st.write("**Starter solution format:**")
                    st.code(item["starter"])
                    st.caption("Go to Practice Mode and choose this problem to practice it.")
        else:
            st.info("No recommendations available yet.")

        st.divider()

        st.header("Recent Low-Score Sessions")

        if dashboard["low_score_sessions"]:
            for session in dashboard["low_score_sessions"]:
                st.write(
                    f"Session #{session['id']} | {session['mode']} | "
                    f"{session['problem_title']} | Score: {session['score']}% | "
                    f"{session['created_at']}"
                )
        else:
            st.success("No low-score sessions found.")

        st.divider()

        st.header("Adaptive Review Plan")

        st.text_area(
            "Generated Review Plan",
            value=review_plan,
            height=360
        )

        st.download_button(
            label="Download Review Plan",
            data=review_plan,
            file_name="adaptive_review_plan.txt",
            mime="text/plain"
        )


elif page == "Help":
    st.title("Help")

    st.header("What this system supports")
    st.write("- Guided algebra practice problems")
    st.write("- Free multi-step solution checking")
    st.write("- Step-by-step feedback")
    st.write("- Mistake diagnosis for selected common errors")
    st.write("- SymPy-based equivalence checking")
    st.write("- Algebra tools for expand, simplify, factor, and multiply")
    st.write("- Persistent saved sessions using SQLite")
    st.write("- Downloadable learning reports")

    st.header("Current limitations")
    st.write("- The system focuses on basic algebra.")
    st.write("- It does not solve every advanced equation.")
    st.write("- Some complex transformations may return Cannot Verify.")
    st.write("- Handwriting OCR is removed from the main workflow until a reliable OCR engine is added.")

    st.header("Future improvements")
    st.write("- Real Math OCR handwriting recognition")
    st.write("- Teacher dashboard")
    st.write("- Online database storage")
    st.write("- Student accounts")
    st.write("- More algebra topics")
    st.write("- Step-tree solution paths")
