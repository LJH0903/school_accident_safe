"""학교 안전 데이터 분석 노드."""

from agents.state import CrisisResponseState
from agents.tools import query_school_safety_data


def analyze_incident_data(state: CrisisResponseState) -> CrisisResponseState:
    """사고 요청에 대한 데이터 분석 초안을 만든다."""
    # TODO: [Prompt Engineer] 세부 페르소나 및 Few-shot 프롬프트 고도화 필요
    query = state.get("incident_query", "학교 안전사고")
    return {"data_analysis": query_school_safety_data.invoke({"query": query})}

