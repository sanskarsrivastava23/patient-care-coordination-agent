import streamlit as st

from graph.workflow import graph

# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Patient Care Coordinator",
    page_icon="🏥",
    layout="centered",
)

# ---------------------------------------------------------
# Title
# ---------------------------------------------------------
st.title("🏥 Patient Care Coordinator")
st.caption(
    "Multi-agent LangGraph + RAG system for patient records, "
    "lab results, medications, appointments, referrals, and follow-ups."
)

# ---------------------------------------------------------
# Sample Data & Demo Prompts
# ---------------------------------------------------------
SAMPLE_PATIENTS = {
    "P1001 — Rahul Sharma (Hypertension)": "P1001",
    "P1002 — Priya Das (Asthma)": "P1002",
    "P1003 — Amit Kumar (Type 2 Diabetes)": "P1003",
}

DEMO_PROMPTS = [
    "Show my latest lab results and active medications.",
    "Do I have any upcoming appointments, pending referrals, or follow-ups?",
    "Summarize my medical history, allergies, and recent visit notes.",
    "Check my blood test results, medications, and next cardiology appointment.",
]

# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "patient_id" not in st.session_state:
    st.session_state.patient_id = "P1001"

if "queued_prompt" not in st.session_state:
    st.session_state.queued_prompt = None

# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------
with st.sidebar:
    st.header("1. Select Demo Patient")

    selected_label = st.selectbox(
        "Sample Patient Profiles",
        options=list(SAMPLE_PATIENTS.keys()) + ["Custom Patient ID..."],
        index=0,
    )

    if selected_label == "Custom Patient ID...":
        custom_id = st.text_input(
            "Enter Patient ID",
            value=st.session_state.patient_id,
            placeholder="e.g. P1004",
        )
        st.session_state.patient_id = custom_id.strip()
    else:
        st.session_state.patient_id = SAMPLE_PATIENTS[selected_label]

    st.caption(f"Active Patient ID: `{st.session_state.patient_id}`")

    st.divider()
    st.header("2. One-Click Test Prompts")
    st.caption("Click any prompt to test multi-agent routing:")

    for idx, prompt_text in enumerate(DEMO_PROMPTS):
        if st.button(prompt_text, key=f"demo_btn_{idx}", use_container_width=True):
            st.session_state.queued_prompt = prompt_text

    st.divider()

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.queued_prompt = None
        st.rerun()

# ---------------------------------------------------------
# Existing chat history
# ---------------------------------------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("trace"):
            with st.expander("🔍 LangGraph Execution Trace"):
                st.json(message["trace"])

# ---------------------------------------------------------
# Chat input (supports both typed input and sidebar buttons)
# ---------------------------------------------------------
typed_query = st.chat_input("Ask a question about your care...")
query = st.session_state.queued_prompt or typed_query

if st.session_state.queued_prompt:
    st.session_state.queued_prompt = None

# ---------------------------------------------------------
# Process query
# ---------------------------------------------------------
if query:
    patient_id = st.session_state.patient_id

    if not patient_id:
        st.warning("Please select or enter a Patient ID in the sidebar first.")
        st.stop()

    st.session_state.messages.append({
        "role": "user",
        "content": query,
    })

    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Supervisor routing request across specialist agents..."):
            trace_payload = None
            try:
                result = graph.invoke({
                    "patient_id": patient_id,
                    "query": query,
                    "errors": [],
                    "human_review_required": False,
                })

                response = result.get(
                    "final_response",
                    "I could not generate a response.",
                )

                trace_payload = {
                    "patient_id": patient_id,
                    "detected_intent": result.get("intent"),
                    "routed_agents": result.get("selected_agents", []),
                    "delegated_tasks": result.get("tasks", []),
                    "human_review_required": result.get("human_review_required", False),
                    "review_reason": result.get("review_reason"),
                }

            except Exception as exc:
                response = (
                    "I couldn't process your request. "
                    "Please check your API keys and try again."
                )
                st.error(str(exc))

        st.markdown(response)

        if trace_payload:
            with st.expander("🔍 LangGraph Execution Trace"):
                st.json(trace_payload)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "trace": trace_payload,
    })