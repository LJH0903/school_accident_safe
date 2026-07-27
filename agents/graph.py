"""Human-in-the-loop 승인을 포함한 LangGraph 워크플로."""

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agents.state import CrisisResponseState
from nodes.data_analyst import analyze_incident_data
from nodes.finalizer import finalize_response
from nodes.synthesizer import synthesize_response
from nodes.web_researcher import research_safety_guidance


def build_crisis_response_graph():
    """종합 직후 사람의 승인을 기다리는 컴파일된 그래프를 반환한다."""
    workflow = StateGraph(CrisisResponseState)
    workflow.add_node("data_analyst", analyze_incident_data)
    workflow.add_node("web_researcher", research_safety_guidance)
    workflow.add_node("synthesizer", synthesize_response)
    workflow.add_node("finalizer", finalize_response)

    workflow.add_edge(START, "data_analyst")
    workflow.add_edge("data_analyst", "web_researcher")
    workflow.add_edge("web_researcher", "synthesizer")
    workflow.add_edge("synthesizer", "finalizer")
    workflow.add_edge("finalizer", END)

    # Synthesizer 직후 실행을 중단하고 사람의 승인/반려를 기다린다.
    return workflow.compile(checkpointer=MemorySaver(), interrupt_after=["synthesizer"])

