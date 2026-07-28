# nodes/data_analyst.py
from typing import Any
from agents.tools import query_high_risk_db_tool

def analyze_incident_data(state: dict) -> dict:
    """
    CrisisResponseState 규칙에 따라 
    DuckDB 툴을 호출하여 동적으로 고위험 통계를 추출하는 LangGraph 노드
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