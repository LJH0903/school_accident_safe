# nodes/data_analyst.py
from typing import Any
from agents.tools import query_high_risk_db_tool

def analyze_incident_data(state: dict) -> dict:
    """
    너는 '학교 안전사고 데이터 전문 분석가(Data Analyst Agent)'이다.
    너의 임무는 입력된 사고 정황(학교급, 사고 장소, 부위 등)을 바탕으로 과거 80만 건의 안전사고 DB를 검색하고,
    관리자(교장/교감)가 법적·행정적·재정적 리스크를 파악할 수 있도록 데이터 기반의 정량적 통계 및 유사 사고 사례를 추출·분석하는 것이다.

    ■ 핵심 역할 및 임무:
    1. 입력 조건(school_level, location, injury_part) 기반의 DuckDB 쿼리 호출 및 결과 수집
    2. 유사 사고 발생 건수, 평균 치료비 및 장애/간병/위자료 보상금 통계 분석
    3. 주요 사고 유형(most_frequent_type) 및 활동(top_activity) 등의 위험 패턴 파악
    4. 데이터가 존재하지 않을 경우(no_data) 안전한 폴백(Fallback) 구조 유지

    ■ 출력 규칙:
    - 데이터 기반의 객관적이고 정확한 수치만 처리한다.
    - 추측성 수치를 임의로 생성하지 않으며, DB 조회 결과(status, metrics, sample_rows)를 누락 없이 'data_result' 상태에 바인딩한다. 
    """
    print("🤖 [Data Analyst] 에이전트 툴 기반 통계 분석을 시작합니다.")
    
    # state 정의서에 선언된 이름표 그대로 추출
    school_level = state.get("school_level")
    location = state.get("location")
    injury_part = state.get("injury_part")
    
    # 1. tools.py의 공용 정석 툴 호출 (.invoke 실행)
    tool_result = query_high_risk_db_tool.invoke({
        "school_level": school_level,
        "location": location,
        "injury_part": injury_part
    })
    
    # 2. 툴 반환 결과 가공 및 포맷 바인딩 (main.py 스펙 완벽 호환)
    if tool_result.get("status") == "ok" and tool_result["stats"].get("total_count", 0) > 0:
        analysis_result = {
            "status": "ok", # app/main.py 방어코드 매칭
            "search_filters": {"school_level": school_level, "location": location, "injury_part": injury_part},
            "metrics": tool_result["stats"],
            "sample_rows": tool_result.get("sample_rows", [])
        }
    else:
        # 데이터가 없거나 툴 에러 시 안전하게 기본 규격으로 폴백 처리
        analysis_result = {
            "status": "no_data",
            "search_filters": {"school_level": school_level, "location": location, "injury_part": injury_part},
            "metrics": {
                "total_count": 0, 
                "avg_medical_expense": 0, 
                "avg_disability_benefit": 0,
                "total_nursing_benefit": 0,
                "total_consolation_money": 0,
                "most_frequent_type": "데이터 없음",
                "top_activity": "데이터 없음"
            },
            "sample_rows": []
        }
        
    print(f"📊 [Data Analyst] 분석 완료 -> 최종 연동 건수: {analysis_result['metrics']['total_count']}건")
    
    # state.py의 'data_result' 자리에 딕셔너리를 채워넣으며 상태 전이
    return {"data_result": analysis_result}