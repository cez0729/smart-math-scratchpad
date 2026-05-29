import streamlit as st


def get_status_icon(status: str) -> str:
    return {
        "Correct": "[OK]",
        "Incorrect": "[X]",
        "Partially Correct": "[!]",
        "Warning": "[!]",
        "Cannot Verify": "[?]"
    }.get(status, "[?]")


def display_feedback(result: dict):
    status = result["status"]

    if status == "Correct":
        st.success(result["message"])
    elif status == "Incorrect":
        st.error(result["message"])
    elif status == "Partially Correct":
        st.warning(result["message"])
    elif status == "Warning":
        st.warning(result["message"])
    else:
        st.info(result["message"])

    st.write(f"**Feedback Type:** {result['type']}")
    st.write(f"**Selected Rule:** {result['rule']}")
    st.write(f"**Verification Engine:** {result.get('engine', 'Prototype Logic')}")