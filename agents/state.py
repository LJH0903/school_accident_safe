# agents/state.py
import operator
from typing import Annotated, Any, Literal, TypedDict


class CrisisResponseState(TypedDict, total=False):
    """각 노드가 읽고 쓰는 통합 데이터 구조 계약."""

    # 1. 학교 안전사고 UI 입력 파라미터
    school_level: str   # 학교급 (예: 초등학교)
    location: str       # 사고장소 (예: 운동장)
    injury_part: str    # 사고부위 (예: 골절)
    
    # 2. 통합 데이터 파이프라인 규격
    data_result: dict[str, Any]       # DuckDB 기반 고위험 보상 데이터 통계 (metrics 필드 포함)
    web_results: list[dict[str, Any]] # 웹 검색 원본 데이터 목록 (타입 유연성 확보) -> (manual_retriever 교체로 인해 사용안함)
    
    # 3. 에이전트 간 가공 텍스트 및 초안
    web_research: str                 # 웹 리서처가 추출한 주요 스니펫 요약본  -> (manual_retriever 교체로 인해 사용안함)
    manual_context: str               # manual_retriever 결과
    draft_response: str               # 신사이저가 생성한 위기대응 조치안 초안
    final_response: str               # 파이널라이저가 가공한 최종 마스터 플랜
    
    # 4. 인간 검토 및 승인 프로세스 상태 제어
    review_status: Literal["pending", "approved", "rejected"]
    review_feedback: str
    
    # 5. LangGraph 노드 실행 간 누적(Append) 리스트 레이어
    errors: Annotated[list[str], operator.add]
    agent_trace: Annotated[list[dict[str, Any]], operator.add]  # 복합 추적 데이터 대응
    source_urls: Annotated[list[str], operator.add] #-> (manual_retriever 교체로 인해 사용안함)