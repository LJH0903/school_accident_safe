"""LangGraph 노드가 공유하는 최소 상태 정의."""

from typing import Literal, TypedDict


class CrisisResponseState(TypedDict, total=False):
    """위기 대응 워크플로의 노드 간 데이터 계약."""

    incident_query: str
    data_analysis: str
    web_research: str
    draft_response: str
    review_status: Literal["pending", "approved", "rejected"]
    final_response: str

