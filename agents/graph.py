# agents/graph.py
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agents.state import CrisisResponseState
from nodes.data_analyst import analyze_incident_data
from nodes.finalizer import finalize_response
from nodes.synthesizer import synthesize_response
from nodes.web_researcher import research_safety_guidance


def route_after_review(state: CrisisResponseState):
    """사람의 검토 상태(review_status)에 따라 워크플로 경로를 동적으로 결정한다."""
    status = state.get("review_status", "pending")
    
    if status == "approved":
        # 승인 시 최종화 노드로 진입
        return "finalizer"
    elif status == "rejected":
        # 💡 반려 시 데이터를 재분석하고 지침을 다시 찾도록 처음 단계로 루프 백(Loop-back)
        print("🔄 [Graph] 검토 반려: 처음 단계로 복귀하여 데이터를 재조정합니다.")
        return "data_analyst"
    
    # 기본 안전장치: 결정되지 않았다면 대기
    return "synthesizer"


def build_crisis_response_graph():
    """데이터·웹 조사를 정석 병렬 실행하고 종합 직후 인간 승인을 대기 및 라우팅하는 그래프 구축."""
    workflow = StateGraph(CrisisResponseState)
    
    # 1. 노드 등록
    workflow.add_node("data_analyst", analyze_incident_data)
    workflow.add_node("web_researcher", research_safety_guidance)
    workflow.add_node("synthesizer", synthesize_response)
    workflow.add_node("finalizer", finalize_response)

    # 2. 💡 정석 병렬 진입 (START에서 분기)
    workflow.add_edge(START, "data_analyst")
    workflow.add_edge(START, "web_researcher")
    
    # 3. 💡 병렬 합류 (두 노드의 결과가 모두 모여야 synthesizer가 시작되도록 리스트 묶음 처리)
    workflow.add_edge(["data_analyst", "web_researcher"], "synthesizer")
    
    # 4. 💡 인간 검토 결과를 반영할 조건부 에지(Conditional Edge) 매핑
    # synthesizer가 실행된 직후 인터럽트가 걸리며, 사람이 지표를 입력한 뒤 resumed 될 때 이 라우팅 함수를 타고 분기합니다.
    workflow.add_conditional_edges(
        "synthesizer",
        route_after_review,
        {
            "finalizer": "finalizer",
            "data_analyst": "data_analyst",  # 반려 시 복귀 경로 명시
            "synthesizer": "synthesizer"
        }
    )
    
    # 5. 종착지 연결
    workflow.add_edge("finalizer", END)

    # 종합 초안 생성 직후(synthesizer) 그래프를 일시정지하고 인간의 개입을 기다림
    return workflow.compile(checkpointer=MemorySaver(), interrupt_after=["synthesizer"])