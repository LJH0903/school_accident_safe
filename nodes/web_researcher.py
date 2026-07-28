# agents/web_researcher.py
from agents.state import CrisisResponseState
from agents.tools import search_web_safety_information
from agents.llm import generate_response

def research_safety_guidance(state: CrisisResponseState) -> dict:
    """공개 웹에서 실제 사고 정황 및 고위험 보상 분쟁에 부합하는 가이드라인을 수집합니다."""
    school_level = state.get("school_level", "")
    location = state.get("location", "")
    injury_part = state.get("injury_part", "")
    
    # 1. 고위험 보상 예측 목적에 맞춘 정밀 쿼리 생성 프롬프트 조립
    system_prompt = "당신은 학교 안전사고 및 안전공제회 보상 분쟁 전문가입니다."
    user_prompt = f"""
    다음 학교 안전사고 정황을 바탕으로, 공식 교육청 위기대응 매뉴얼이나 행정 지침을 찾기 위한 구글 검색 쿼리 1개를 생성하세요.
    반드시 검색어 뒤에 '교육청 위기대응 매뉴얼' 또는 'site:go.kr 매뉴얼' 문구를 포함하여 공공기관 공식 지침만 나오도록 하세요.
    
    [사고 정황]
    - 학교급: {school_level}
    - 사고장소: {location}
    - 사고부위: {injury_part}
    
    반드시 다른 설명이나 따옴표 없이 검색어만 딱 한 줄 반환하세요. (예: 초등학교 운동장 골절 사고 학교안전공제회 보상 지침)
    """
    
    # 2. 팀의 공통 어댑터(generate_response)를 사용하여 안전하게 검색어 생성
    try:
        llm_query = generate_response(system_prompt, user_prompt)
        search_query = llm_query.strip() if llm_query else f"{school_level} {injury_part} 사고 교육청 위기대응 매뉴얼 지침"
    except Exception as e:
        print(f"⚠️ [Web Researcher] LLM 호출 실패로 폴백 검색어 사용: {e}")
        search_query = f"{school_level} {injury_part} 사고 교육청 위기대응 지침 매뉴얼"
    
    print(f"🔍 [Web Researcher] 최적화된 고위험 검색 쿼리: {search_query}")
    
    # 3. 내장 검색 툴 실행 및 결과 정제
    results = search_web_safety_information.invoke({"query": search_query})
    successful_results = [item for item in results if item.get("url")]
    
    if successful_results:
        # 상위 검색 결과 3개의 핵심 스니펫 정보를 추출하여 다음 노드(synthesizer)가 참고할 수 있게 가공
        # 💡 API 응답 스펙(content 또는 snippet)에 상관없이 매핑되도록 방어 코드 작성
        snippets = "\n".join([
            f"- {item.get('title', '제목 없음')}: {item.get('content', item.get('snippet', '내용 없음'))}" 
            for item in successful_results[:3]
        ])
        summary = f"🌐 고위험 대응 지침 {len(successful_results)}건 검색 완료.\n\n[주요 검색 내용]\n{snippets}"
    else:
        summary = "⚠️ 관련 보상 및 조치 지침 실시간 검색 실패. 내장된 표준 규칙 기반 프로토콜로 폴백합니다."
        
    # 4. State 계약에 정의된 정확한 이름표(키값)로 딕셔너리 반환
    return {
        "web_results": results,
        "web_research": summary,
        "source_urls": [item["url"] for item in successful_results],
        "agent_trace": [{"agent": "웹 조사자", "status": "complete", "detail": f"{len(successful_results)}건 검색 완료"}],
    }