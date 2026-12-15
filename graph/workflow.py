from langgraph.graph import END, START, StateGraph

from agents.care_coordinator import care_coordinator
from agents.care_management_agent import care_management_agent
from agents.clinical_agent import clinical_agent
from agents.patient_agent import patient_agent
from agents.supervisor import supervisor_agent
from graph.state import PatientCareState

# ---------------------------------------------------------
# Conditional wrappers
# ---------------------------------------------------------

def run_patient_agent(state: PatientCareState):
    if "patient_agent" not in state.get("selected_agents", []):
        return {}

    return patient_agent(state)


def run_clinical_agent(state: PatientCareState):
    if "clinical_agent" not in state.get("selected_agents", []):
        return {}

    return clinical_agent(state)


def run_care_management_agent(state: PatientCareState):
    if "care_management_agent" not in state.get("selected_agents", []):
        return {}

    return care_management_agent(state)


# ---------------------------------------------------------
# Build Graph
# ---------------------------------------------------------

builder = StateGraph(PatientCareState)

builder.add_node("supervisor", supervisor_agent)

builder.add_node("patient_agent", run_patient_agent)
builder.add_node("clinical_agent", run_clinical_agent)
builder.add_node(
    "care_management_agent",
    run_care_management_agent
)

builder.add_node("coordinator", care_coordinator)


# ---------------------------------------------------------
# START -> Supervisor
# ---------------------------------------------------------

builder.add_edge(START, "supervisor")


# ---------------------------------------------------------
# Supervisor -> Specialists
#
# All three graph nodes start in the same graph step.
# Unselected agents simply return {}.
# ---------------------------------------------------------

builder.add_edge("supervisor", "patient_agent")
builder.add_edge("supervisor", "clinical_agent")
builder.add_edge("supervisor", "care_management_agent")


# ---------------------------------------------------------
# Wait for ALL specialist branches
# ---------------------------------------------------------

builder.add_edge(
    [
        "patient_agent",
        "clinical_agent",
        "care_management_agent"
    ],
    "coordinator"
)


# ---------------------------------------------------------
# Coordinator -> END
# ---------------------------------------------------------

builder.add_edge("coordinator", END)


graph = builder.compile()