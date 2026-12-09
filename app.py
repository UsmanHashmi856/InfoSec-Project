import streamlit as st

from protocol import run_local_demo


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Secure Salary Average | MPC",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------
# Styling
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 0%, rgba(37, 99, 235, 0.10), transparent 28%),
            radial-gradient(circle at 95% 10%, rgba(14, 165, 233, 0.08), transparent 25%),
            #f5f7fb;
    }

    .block-container {
        max-width: 1120px;
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }

    .hero {
        background: linear-gradient(120deg, #101d3a 0%, #173d70 58%, #12618a 100%);
        border-radius: 22px;
        padding: 2.2rem 2.4rem;
        color: white;
        margin-bottom: 1.6rem;
        box-shadow: 0 14px 35px rgba(16, 29, 58, 0.16);
    }

    .hero-kicker {
        color: #9edcff;
        text-transform: uppercase;
        letter-spacing: 2px;
        font-size: 0.76rem;
        font-weight: 800;
        margin-bottom: 0.7rem;
    }

    .hero h1 {
        color: white;
        font-size: clamp(2rem, 4vw, 2.8rem);
        line-height: 1.12;
        margin: 0 0 0.7rem 0;
        font-weight: 800;
    }

    .hero p {
        color: #d8e8f8;
        font-size: 1rem;
        line-height: 1.65;
        max-width: 760px;
        margin: 0;
    }

    .section-heading {
        color: #152744;
        font-size: 1.35rem;
        font-weight: 800;
        margin: 1.1rem 0 0.25rem 0;
    }

    .section-subtitle {
        color: #64748b;
        font-size: 0.94rem;
        margin-bottom: 1rem;
    }

    div[data-testid="stForm"] {
        background: white;
        border: 1px solid #e5eaf2;
        border-radius: 18px;
        padding: 1.3rem 1.4rem 1rem 1.4rem;
        box-shadow: 0 7px 24px rgba(15, 23, 42, 0.045);
    }

    .participant-label {
        color: #17345a;
        font-weight: 700;
        font-size: 0.98rem;
        margin-bottom: 0.25rem;
    }

    div[data-testid="stNumberInput"] input {
        font-weight: 600;
    }

    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        border-radius: 10px;
        min-height: 2.8rem;
        font-weight: 700;
        border: 1px solid #1d4ed8;
    }

    div[data-testid="stFormSubmitButton"] > button {
        background: #1d4ed8;
        color: white;
    }

    div[data-testid="stFormSubmitButton"] > button:hover {
        background: #1e40af;
        color: white;
        border-color: #1e40af;
    }

    .result-card {
        background: white;
        border: 1px solid #e3eaf4;
        border-radius: 17px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 8px 25px rgba(15, 23, 42, 0.055);
        min-height: 142px;
    }

    .result-label {
        color: #64748b;
        font-size: 0.86rem;
        font-weight: 700;
        margin-bottom: 0.65rem;
    }

    .result-value {
        color: #142b4c;
        font-size: clamp(1.6rem, 3vw, 2.15rem);
        font-weight: 800;
        overflow-wrap: anywhere;
    }

    .result-caption {
        color: #94a3b8;
        font-size: 0.78rem;
        margin-top: 0.45rem;
    }

    .info-panel {
        background: #edf5ff;
        border: 1px solid #d5e7ff;
        border-radius: 15px;
        padding: 1rem 1.2rem;
        color: #24466e;
        line-height: 1.6;
        margin-top: 1.5rem;
    }

    .footer {
        color: #8793a5;
        text-align: center;
        font-size: 0.82rem;
        padding-top: 2rem;
    }

    div[data-testid="stAlert"] {
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------
if "calculation_result" not in st.session_state:
    st.session_state.calculation_result = None

if "calculation_error" not in st.session_state:
    st.session_state.calculation_error = None


def clear_calculation():
    """Clear the current result and reset all salary inputs."""
    st.session_state.calculation_result = None
    st.session_state.calculation_error = None
    for key in ("salary_1", "salary_2", "salary_3"):
        st.session_state[key] = 0


# ---------------------------------------------------------
# Header
# ---------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Information Security Project · MPC</div>
        <h1>🔐 Secure Salary Average</h1>
        <p>
            Calculate the combined salary and average of three participants
            through a Shamir Secret Sharing-based secure aggregation protocol.
            The interface displays only the final aggregate results.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.warning(
    "Centralized classroom mode: this form collects all three salaries in one "
    "Streamlit process. Use the separate three-node participant workflow in "
    "docs/distributed_setup.md to demonstrate independent salary submissions. "
    "Do not enter real confidential salary data here."
)

with st.expander("How to demonstrate three independent founders"):
    st.markdown(
        """
        The distributed workflow runs three separate FastAPI participant nodes.
        Each founder submits a salary only to their own node. The node creates
        Shamir shares locally and sends encrypted shares to the other nodes.
        The coordinator reconstructs the combined sum from aggregate shares.

        Follow the **docs/distributed_setup.md** guide in the GitHub repository.
        The participant workflow uses manually provisioned pairwise keys and is
        a coursework demonstration, not a production security service.
        """
    )


# Small project facts
fact1, fact2, fact3 = st.columns(3)
with fact1:
    st.metric("Participants", "3")
with fact2:
    st.metric("Protocol", "Shamir Secret Sharing")
with fact3:
    st.metric("Execution", "Local Python")


# ---------------------------------------------------------
# Salary input form
# ---------------------------------------------------------
st.markdown('<div class="section-heading">Participant information</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">Enter a whole-number salary for each participant. '
    'All three values are required.</div>',
    unsafe_allow_html=True,
)

with st.form("salary_calculation_form", clear_on_submit=False):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown('<div class="participant-label">👤 Participant 1</div>', unsafe_allow_html=True)
        salary1 = st.number_input(
            "Participant 1 salary",
            min_value=0,
            value=st.session_state.get("salary_1", 0),
            step=1,
            format="%d",
            key="salary_1",
            label_visibility="collapsed",
            help="Enter a non-negative whole-number salary.",
        )

    with col2:
        st.markdown('<div class="participant-label">👤 Participant 2</div>', unsafe_allow_html=True)
        salary2 = st.number_input(
            "Participant 2 salary",
            min_value=0,
            value=st.session_state.get("salary_2", 0),
            step=1,
            format="%d",
            key="salary_2",
            label_visibility="collapsed",
            help="Enter a non-negative whole-number salary.",
        )

    with col3:
        st.markdown('<div class="participant-label">👤 Participant 3</div>', unsafe_allow_html=True)
        salary3 = st.number_input(
            "Participant 3 salary",
            min_value=0,
            value=st.session_state.get("salary_3", 0),
            step=1,
            format="%d",
            key="salary_3",
            label_visibility="collapsed",
            help="Enter a non-negative whole-number salary.",
        )

    calculate = st.form_submit_button(
        "🔒  Calculate Secure Average",
        type="primary",
        use_container_width=True,
    )


# ---------------------------------------------------------
# Run backend protocol
# ---------------------------------------------------------
if calculate:
    salaries = [salary1, salary2, salary3]

    # Streamlit number_input enforces the minimum and integer step.
    # Keep explicit checks here as a second layer of frontend validation.
    if len(salaries) != 3:
        st.session_state.calculation_error = "Exactly three salaries are required."
        st.session_state.calculation_result = None
    elif any(not isinstance(value, int) or value < 0 for value in salaries):
        st.session_state.calculation_error = (
            "All salaries must be non-negative whole numbers."
        )
        st.session_state.calculation_result = None
    else:
        try:
            with st.spinner("Running the secure aggregation protocol..."):
                total, average = run_local_demo(salaries)

            st.session_state.calculation_result = (total, average)
            st.session_state.calculation_error = None

        except (ValueError, TypeError) as error:
            st.session_state.calculation_result = None
            st.session_state.calculation_error = str(error)
        except Exception:
            st.session_state.calculation_result = None
            st.session_state.calculation_error = (
                "The calculation could not be completed. "
                "Check the backend configuration and try again."
            )


# ---------------------------------------------------------
# Results
# ---------------------------------------------------------
if st.session_state.calculation_error:
    st.error(f"Calculation failed: {st.session_state.calculation_error}")

if st.session_state.calculation_result is not None:
    total, average = st.session_state.calculation_result

    st.markdown("---")
    st.markdown('<div class="section-heading">Calculation results</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">The backend protocol completed successfully. '
        'Only the aggregate total and average are shown below.</div>',
        unsafe_allow_html=True,
    )

    result_col1, result_col2 = st.columns(2)

    with result_col1:
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">COMBINED SALARY</div>
                <div class="result-value">{total:,.0f}</div>
                <div class="result-caption">Sum of the three participant salaries</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with result_col2:
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">AVERAGE SALARY</div>
                <div class="result-value">{average:,.2f}</div>
                <div class="result-caption">Combined salary divided by 3</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.success("Calculation completed successfully.")

    st.button(
        "↻  Clear results and start again",
        on_click=clear_calculation,
        use_container_width=True,
    )


# ---------------------------------------------------------
# Project explanation
# ---------------------------------------------------------
st.markdown(
    """
    <div class="info-panel">
        <strong>How this demonstration works</strong><br>
        The Python backend uses Shamir Secret Sharing to split and aggregate
        salary values. Its integrated protocol also uses ECDH for key exchange,
        ECDSA for authentication, and AES-GCM to protect exchanged shares.
        The Streamlit interface calls the backend's
        <code>run_local_demo()</code> function and displays its aggregate output.
        <br><br>
        <strong>Execution note:</strong> This application is intended for local
        project demonstration. The current backend simulates all three
        participants in one Python process; it does not represent three
        independently operated machines.
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="footer">Information Security Project · Secure Salary Average using MPC</div>',
    unsafe_allow_html=True,
)
