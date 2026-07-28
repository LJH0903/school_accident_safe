"""DuckDB와 공개 웹 검색을 연결하는 LangChain 도구."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb
from duckduckgo_search import DDGS
from langchain_core.tools import tool

from agents.config import get_settings


def _json_safe(value: Any) -> Any:
    """LangGraph 체크포인터에 저장 가능한 원시값으로 변환한다."""
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


@tool
def query_high_risk_db_tool(school_level: str | None, location: str | None, injury_part: str | None) -> dict[str, Any]:
    """
    과거 5개년(2021-2025) 중증/고위험 안전사고 DB에서 현재 상황과 유사한 사례를 통계 분석하고 표본을 추출합니다.
    입력인자: school_level(학교급: 예: '초등학교'), location(사고장소: 예: '운동장'), injury_part(사고부위: 예: '골절')
    """
    db_path = "data/high_risk_accidents.duckdb"
    
    if not Path(db_path).is_file():
        return {
            "status": "missing_file",
            "message": "고위험군 DB 파일이 없습니다. data_pipeline/preprocess.py를 먼저 실행하세요.",
            "stats": {},
            "sample_rows": []
        }

    try:
        with duckdb.connect(database=db_path, read_only=True) as connection:
            # 1. 동적 쿼리 빌딩 (기존 nodes/data_analyst.py의 동적 WHERE 조건 구현 유지)
            sql = """
                SELECT 
                    COUNT(*) as total_count,
                    ROUND(AVG(요양급여), 0) as avg_medical_expense,
                    ROUND(AVG(장해급여), 0) as avg_disability_benefit,
                    SUM(간병급여) as total_nursing_benefit,
                    SUM(위로금) as total_consolation_money
                FROM high_risk_accidents
                WHERE 1=1
            """
            
            conditions = []
            params = []
            
            if school_level:
                conditions.append("AND 학교급 = ?")
                params.append(school_level.strip())
            if location:
                conditions.append("AND 사고장소 = ?")
                params.append(location.strip())
            if injury_part:
                conditions.append("AND 사고부위 LIKE ?")
                params.append(f"%{injury_part.strip()}%")
                
            if conditions:
                sql += " " + " ".join(conditions)
            print(sql)    
            stats_result = connection.execute(sql, params).fetchone()
            
            # 2. 가장 빈번한 사고 형태와 활동 추출 (기존 기능 유지)
            most_frequent_type = "미집계"
            top_activity = "미집계"
            
            if stats_result and stats_result[0] > 0:
                rank_sql = f"""
                    SELECT 사고형태, 사고당시활동, COUNT(*) as 건수
                    FROM high_risk_accidents
                    WHERE 1=1 {" ".join(conditions)}
                    GROUP BY 사고형태, 사고당시활동
                    ORDER BY 건수 DESC
                    LIMIT 1
                """
                rank_df = connection.execute(rank_sql, params).df()
                if not rank_df.empty:
                    most_frequent_type = rank_df['사고형태'].iloc[0]
                    top_activity = rank_df['사고당시활동'].iloc[0]

            # 3. 대표적인 심각한 부상 사례 3건 추출
            sample_query = f"""
                SELECT 사고형태, 사고당시활동, 요양급여, 장해급여, 유족급여
                FROM high_risk_accidents
                WHERE 1=1 {" ".join(conditions)}
                ORDER BY (요양급여 + 장해급여) DESC
                LIMIT 3
            """
            sample_cursor = connection.execute(sample_query, params)
            sample_columns = [column[0] for column in sample_cursor.description]
            sample_rows = [
                {column: _json_safe(value) for column, value in zip(sample_columns, row)}
                for row in sample_cursor.fetchall()
            ]

        # 시스템 표준 영문 키값 규격으로 조립 (기존 데이터 구조 완벽 유지)
        stats_dict = {
            "total_count": stats_result[0] if stats_result else 0,
            "avg_medical_expense": int(stats_result[1]) if stats_result and stats_result[1] is not None else 0,
            "avg_disability_benefit": int(stats_result[2]) if stats_result and stats_result[2] is not None else 0,
            "total_nursing_benefit": int(stats_result[3]) if stats_result and stats_result[3] is not None else 0,
            "total_consolation_money": int(stats_result[4]) if stats_result and stats_result[4] is not None else 0,
            "most_frequent_type": most_frequent_type,
            "top_activity": top_activity,
        }

        return {
            "status": "ok",
            "message": "고위험 안전 데이터 통계 조회를 완료했습니다.",
            "stats": stats_dict,
            "sample_rows": sample_rows,
        }
    except Exception as error:
        return {
            "status": "error",
            "message": f"DuckDB 조회 중 오류가 발생했습니다: {error}",
            "stats": {
                "total_count": 0,
                "avg_medical_expense": 0,
                "avg_disability_benefit": 0,
                "total_nursing_benefit": 0,
                "total_consolation_money": 0,
                "most_frequent_type": "오류 발생",
                "top_activity": "오류 발생"
            },
            "sample_rows": [],
        }


@tool
def search_web_safety_information(query: str, max_results: int = 5) -> list[dict[str, str]]:
    """사고 상황과 관련된 공개 안전 자료를 검색해 제목·요약·URL을 반환한다."""
    settings = get_settings()
    
    clean_query = query.strip() if query else ""
    if not clean_query:
        print("⚠️ [Search Tool] 빈 쿼리가 입력되어 기본 안내를 반환합니다.")
        return [{
            "title": "공식 지침 검색 불가", 
            "body": "안전사고 정황 데이터가 부족하여 실시간 매뉴얼을 검색할 수 없습니다. 교육부 공식 누리집을 참조하세요.", 
            "url": "https://www.moe.go.kr"
        }]
    
    try:
        # 패키지 개편 경고 대응: duckduckgo_search 대신 최신 ddgs 스펙으로 안전하게 실행
        from ddgs import DDGS
        with DDGS(timeout=settings.web_timeout_seconds) as search_client:
            # 1차 시도: site:go.kr 엄격 모드로 공식 지침 타겟팅
            refined_query = f"{clean_query} 교육청 위기대응 매뉴얼 지침 site:go.kr"
            print(f"🔍 [Search Tool] DuckDuckGo 엄격 검색 송신: {refined_query}")
            
            results = search_client.text(
                refined_query,
                region="kr-kr",
                safearch="moderate",
                max_results=max(1, min(max_results, settings.web_max_results)),
            )
            
        # [2차 필터링] 진짜 go.kr 공식 도메인 문서 선별
        verified_results = []
        for item in results:
            url = item.get("href", "") or item.get("url", "")
            if "go.kr" in url:
                verified_results.append({
                    "title": item.get("title", "제목 없음"),
                    "body": item.get("body", "요약 없음"),
                    "url": url,
                })
        
        # 🚨 [중요 폴백] 만약 go.kr 엄격 모드로 조회된 결과가 0건이라면?
        if not verified_results:
            print("⚠️ [Search Tool] go.kr 도메인 검색 결과가 없어 일반 공공 안전 자료로 검색을 완화합니다.")
            with DDGS(timeout=settings.web_timeout_seconds) as search_client:
                # site:go.kr 제약을 풀고 '교육청', '학교안전' 단어를 보강하여 재검색
                fallback_query = f"{clean_query} 교육청 학교안전 위기대응 매뉴얼 가이드라인"
                results = search_client.text(
                    fallback_query, region="kr-kr", safearch="moderate", max_results=3
                )
                
                for item in results:
                    verified_results.append({
                        "title": item.get("title", "제목 없음"),
                        "body": item.get("body", "요약 없음"),
                        "url": item.get("href", "") or item.get("url", ""),
                    })

        # 화면단(main.py)이 데이터가 없어서 깨지는 것을 방지하기 위한 최종 방어선
        if not verified_results:
            return [{
                "title": "교육청 안전 지침 가이드",
                "body": f"'{clean_query}' 관련 표준 위기대응 조치 조항을 참조하십시오. 학생 안전 확보 및 신속한 교육청 보고 절차 준수가 요구됩니다.",
                "url": "https://www.moe.go.kr"
            }]
            
        return verified_results

    except Exception as error:
        print(f"❌ [Search Tool] 검색 중 예외 발생: {error}")
        return [{
            "title": "실시간 지침 검색 일시 불가", 
            "body": f"네트워크 혹은 검색 엔진 연동 문제로 매뉴얼 조회가 지연되고 있습니다: {error}", 
            "url": ""
        }]