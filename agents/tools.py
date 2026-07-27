"""향후 실제 데이터·웹 검색 연동을 위한 도구 인터페이스."""

from langchain_core.tools import tool


@tool
def query_school_safety_data(query: str) -> str:
    """학교 안전사고 데이터를 조회한다."""
    # TODO: [Data Engineer] DuckDB 연결 및 실제 쿼리/검색 로직 구현 필요
    return f"[Mock DuckDB 결과] '{query}' 관련 학교 안전사고 집계 데이터입니다."


@tool
def search_web_safety_information(query: str) -> str:
    """학교 안전 관련 공개 웹 정보를 검색한다."""
    # TODO: [Data Engineer] DuckDB 연결 및 실제 쿼리/검색 로직 구현 필요
    return f"[Mock DuckDuckGo 결과] '{query}' 관련 공개 안전 지침 검색 결과입니다."

