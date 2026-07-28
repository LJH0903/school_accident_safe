# agents/finalizer.py (또는 해당 노드가 정의된 파일)
from agents.state import CrisisResponseState

def finalize_response(state: CrisisResponseState) -> dict:
    """승인된 보상 데이터 및 지침 초안을 최종 대응안으로 포맷팅하거나, 반려 사유를 남깁니다."""
    feedback = state.get("review_feedback", "").strip()
    review_status = state.get("review_status", "pending")
    
    # DuckDB에서 분석된 단일 테이블 기반 보상 통계 및 웹 리서치 결과 확보
    data_result = state.get("data_result", {})
    metrics = data_result.get("metrics", {})
    web_research = state.get("web_research", "")
    draft_response = state.get("draft_response", "")
    
    # 1. 승인(approved) 상태일 때: 데이터와 지침을 엮어 마스터 대응안 빌드
    if review_status == "approved":
        # DuckDB 통계 지표가 존재할 경우 가독성 좋은 마크다운 템플릿 주입
        metrics_summary = ""
        if metrics:
            metrics_summary = (
                "### 📊 관련 고위험 사고 보상 통계 (DuckDB)\n"
                f"- 총 유사 사고 건수: {metrics.get('total_count', 0)}건\n"
                f"- 평균 요양급여액: {metrics.get('avg_medical_expense', 0):,}원\n"
                f"- 평균 장해급여액: {metrics.get('avg_disability_benefit', 0):,}원\n"
                "\n"
            )
            
        # 최종 리포트 조립
        final_report = (
            "==================================================\n"
            "🚨 [최종 승인] 고위험 학교안전사고 위기대응 마스터 플랜\n"
            "==================================================\n\n"
            f"{metrics_summary}"
            f"### 🌐 웹 실시간 조사 및 분쟁 지침\n{web_research}\n\n"
            f"### 📝 종합 대응 가이드라인 초안\n{draft_response}\n\n"
            "--------------------------------------------------\n"
            f"📢 검토 메모: {feedback or '특이사항 없음'}\n"
            "=================================================="
        )
        status = "approved"
        detail_msg = "고위험 보상 데이터 및 대응 지침을 포함한 최종 마스터 플랜이 승인되었습니다."
        
    # 2. 반려(rejected) 또는 미승인 상태일 때
    else:
        final_report = (
            "❌ [검토 반려] 대응안 보완 요청\n"
            "--------------------------------------------------\n"
            f"⚠️ 수정 요청 사유: {feedback or '수정 사유를 확인하고 데이터를 재검토하세요.'}\n"
            "--------------------------------------------------"
        )
        status = "rejected"
        detail_msg = "사람 검토 결과 반려되어 수정 요청이 기록되었습니다."
        
    # State 규격에 맞춰 안전하게 반환
    return {
        "final_response": final_report,
        "agent_trace": [{
            "agent": "최종 검토 처리", 
            "status": status, 
            "detail": detail_msg
        }],
    }