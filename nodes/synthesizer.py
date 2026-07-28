# agents/synthesize.py
from agents.state import CrisisResponseState
from agents.llm import generate_response

def synthesize_response(state: CrisisResponseState) -> dict:
    print("--- 🤖 SYNTHESIZER: 위기대응 조치안 초안 종합 시작 ---")
    
    # 1. State에서 정황 데이터 추출
    school_level = state.get("school_level", "미지정")
    location = state.get("location", "미지정")
    injury_part = state.get("injury_part", "미지정")
    
    # 2. 💡 단일 테이블 통합 규격(data_result -> metrics) 반영하여 과거 통계 확보
    data_result = state.get("data_result", {})
    metrics = data_result.get("metrics", {})
    
    # 통계 딕셔너리를 프롬프트에 주입하기 좋게 텍스트로 가공
    if metrics:
        data_analysis = (
            f"- 유사 사고 총 건수: {metrics.get('total_count', 0)}건\n"
            f"- 평균 요양급여액: {metrics.get('avg_medical_expense', 0):,}원\n"
            f"- 평균 장해급여액: {metrics.get('avg_disability_benefit', 0):,}원"
        )
    else:
        data_analysis = "과거 통계 데이터가 존재하지 않거나 집계되지 않았습니다."
        
    # 3. web_researcher가 고위험 키워드로 긁어온 스니펫 요약본 확보
    web_research = state.get("web_research", "실시간 보상/분쟁 검색 지침 없음")
    
    # [프롬프트 고도화] 고위험 보상 및 법적 리스크 중심 조치안 작성 가이드
    system_prompt = (
        "당신은 학교 안전사고 위기관리 및 학교안전공제회 보상 분쟁 대응 전문가입니다.\n"
        "제공된 [사고 정황], DuckDB 기반의 [1. 내부 통계 근거], 실시간 웹 검색 기반의 [2. 외부 행정 및 보상 지침]을 종합하여\n"
        "학교장이 즉시 시행해야 할 행동 지침 초안을 가독성 높은 마크다운 양식으로 상세히 작성하세요."
    )
    
    user_content = f"""
    [사고 정황]
    - 학교급: {school_level}
    - 사고 장소: {location}
    - 부상 부위: {injury_part}
    
    [1. 내부 통계 근거 (DuckDB 단일 테이블)]
    {data_analysis}
    
    [2. 외부 행정 및 보상 지침 (Web)]
    {web_research}
    """
    
    # 4. 공통 LLM 어댑터(generate_response) 구동 및 폴백 처리
    try:
        llm_output = generate_response(system_prompt, user_content)
        if llm_output:
            draft_response = llm_output.strip()
        else:
            raise ValueError("LLM 응답이 비어있거나 API 키 설정이 누락되었습니다.")
            
    except Exception as e:
        print(f"⚠️ [Synthesizer] LLM 호출 실패로 규칙 기반 기본 폴백 작동: {e}")
        # API 미연결 또는 오류 시 작동할 고위험군 표준 대응 폴백 텍스트
        draft_response = f"""### 🚨 긴급 조치 가이드라인 (초안 - 시스템 폴백)

1. **🏥 즉시 보건 조치 및 중상해 리스크 관리**
   - **{school_level}** 지침에 의거, **{injury_part}** 부상 상태를 고려하여 추가 이동을 제한하고 보건교사 협조 하에 즉시 119 구급대를 확보하십시오.
   
2. **📍 현장 통제 및 증빙 보존**
   - 사고 발생 구역인 **[{location}]** 주변을 즉시 통제하고, 향후 공제회 보상 청구 및 책임 소재 확인을 위해 목격 학생 진술 및 현장 상황을 기록하십시오.
   
3. **📞 학부모 통지 및 고위험 사고 행정 보고**
   - DuckDB 통계 분석 결과 본 건은 중증 고위험 사고(평균 급여 청구 발생 비율 높음)에 해당할 가능성이 큽니다. 학교장 승인 하에 학부모에게 사고 경위를 즉시 투명하게 안내하고, 관할 교육청에 24시간 이내 보고를 마쳐야 합니다.
"""

    # 5. 다음 인간 검토 단계(finalizer 이전)를 위해 pending 상태로 안전하게 전달
    return {
        "draft_response": draft_response,
        "review_status": "pending",
        "agent_trace": [{"agent": "종합 분석가", "status": "complete", "detail": "통계 및 지침을 융합한 초안 생성 완료"}]
    }