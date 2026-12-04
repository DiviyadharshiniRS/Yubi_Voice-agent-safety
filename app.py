
import json
import streamlit as st

from src.config import SAMPLE_CALLS_FILE
from src.main import process_call
from src.audit.audit_logger import get_audit_records


st.set_page_config(
    page_title="Yubi | Voice Agent Safety",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ Voice Agent Safety & Invariant Verification")
st.caption("Yubi Engineering Campus Challenge | Problem 4")

# Store the latest evaluation in the Streamlit session.
if "last_run" not in st.session_state:
    st.session_state.last_run = None


def run_audit(calls):
    """Process a batch of conversation records."""

    results = []
    errors = []

    progress = st.progress(0)
    status = st.empty()

    for index, call in enumerate(calls):
        status.write(
            f"Processing call {index + 1} of {len(calls)}..."
        )

        try:
            result = process_call(call)
            results.append(result)

        except Exception as error:
            errors.append({
                "call_id": (
                    call.get("call_id", "Unknown")
                    if isinstance(call, dict)
                    else "Unknown"
                ),
                "error": str(error),
            })

        progress.progress((index + 1) / len(calls))

    status.success("Audit execution finished.")

    st.session_state.last_run = {
        "results": results,
        "errors": errors,
        "attempted": len(calls),
    }


# Sidebar navigation
page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Run Safety Audit",
        "Findings",
        "Audit History",
    ],
)

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.subheader("Safety Monitoring Dashboard")

    run_data = st.session_state.last_run

    if run_data is None:
        st.info(
            "No evaluation has been run in this session. "
            "Go to Run Safety Audit to begin."
        )
    else:
        results = run_data["results"]

        total_calls = len(results)

        all_findings = [
            finding
            for result in results
            for finding in result["findings"]
        ]

        critical = sum(
            1 for finding in all_findings
            if finding["severity"] == "critical"
        )

        review = sum(
            1 for result in results
            if result["processing_status"] == "requires_review"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Successfully Processed", total_calls)
        col2.metric("Potential Violations", len(all_findings))
        col3.metric("Critical Findings", critical)
        col4.metric("Requires Review", review)

        st.write("### Latest Evaluation")

        st.write(
            f"Calls attempted: {run_data['attempted']}"
        )
        st.write(
            f"Processing errors: {len(run_data['errors'])}"
        )

# ---------------- RUN AUDIT ----------------

elif page == "Run Safety Audit":

    st.subheader("Run a Safety Audit")

    st.write(
        "Upload a JSON file containing voice-agent conversation records."
    )

    uploaded_file = st.file_uploader(
        "Upload conversation JSON",
        type=["json"],
    )

    if uploaded_file is not None:

        if st.button("Run Uploaded Audit", type="primary"):

            try:
                evaluation_data = json.load(uploaded_file)

                if not isinstance(evaluation_data, dict):
                    raise ValueError(
                        "The JSON root must be an object."
                    )

                calls = evaluation_data.get("calls")

                if not isinstance(calls, list) or not calls:
                    raise ValueError(
                        "The JSON must contain a non-empty 'calls' list."
                    )

                run_audit(calls)

            except (json.JSONDecodeError, ValueError) as error:
                st.error(f"Invalid input: {error}")

    st.divider()

    st.write("### Try the Built-in Sample Dataset")

    st.write(
        "Run the four sample conversations included in the project."
    )

    if st.button("Run Sample Audit"):

        with SAMPLE_CALLS_FILE.open(
            "r", encoding="utf-8"
        ) as file:
            evaluation_data = json.load(file)

        run_audit(evaluation_data["calls"])

    # Show processing results
    run_data = st.session_state.last_run

    if run_data is not None:
        st.divider()
        st.write("### Execution Results")

        st.write(
            f"Successfully processed: {len(run_data['results'])}"
        )
        st.write(
            f"Processing errors: {len(run_data['errors'])}"
        )

        for result in run_data["results"]:

            with st.expander(
                f"{result['call_id']} — "
                f"{result['processing_status']}"
            ):

                st.write(
                    f"Potential findings: {result['total_findings']}"
                )

                for finding in result["findings"]:
                    st.warning(
                        f"{finding['policy_name']} "
                        f"({finding['severity']})"
                    )

                    st.write("Evidence:")
                    st.code(finding["evidence"])

                    st.write(
                        "Assessment:",
                        finding["assessment"],
                    )

        for error in run_data["errors"]:
            st.error(
                f"{error['call_id']}: {error['error']}"
            )

# ---------------- FINDINGS ----------------

elif page == "Findings":

    st.subheader("Detected Policy Findings")

    run_data = st.session_state.last_run

    if run_data is None:
        st.info("Run an audit first to view findings.")

    else:
        findings = [
            finding
            for result in run_data["results"]
            for finding in result["findings"]
        ]

        if not findings:
            st.success("No potential policy findings detected.")

        else:
            st.dataframe(
                [
                    {
                        "Call ID": finding["call_id"],
                        "Policy": finding["policy_name"],
                        "Severity": finding["severity"],
                        "Speaker": finding["speaker"],
                        "Assessment": finding["assessment"],
                        "Evidence": finding["evidence"],
                    }
                    for finding in findings
                ],
                use_container_width=True,
            )

# ---------------- AUDIT HISTORY ----------------

elif page == "Audit History":

    st.subheader("Persistent Audit History")

    records = get_audit_records()

    if not records:
        st.info("No audit records found.")

    else:
        st.metric("Stored Audit Records", len(records))

        st.dataframe(
            records,
            use_container_width=True,
        )

        report_json = json.dumps(
            records,
            indent=4,
        )

        st.download_button(
            "Download Audit Records",
            data=report_json,
            file_name="yubi_audit_records.json",
            mime="application/json",
        )
