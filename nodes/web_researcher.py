"""공개 안전 정보 조사 노드."""

from agents.state import CrisisResponseState
from agents.tools import search_web_safety_information


def research_safety_guidance(state: CrisisResponseState) -> CrisisResponseState:
    """요청과 관련된 외부 안전 지침의 초안을 수집한다."""
    # TODO: [Prompt Engineer] 세부 페르소나 및 Few-shot 프롬프트 고도화 필요
    query = state.get("incident_query", "학교 안전사고")
    return {"web_research": search_web_safety_information.invoke({"query": query})}

