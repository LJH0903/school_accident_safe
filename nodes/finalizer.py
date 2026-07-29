from agents.state import CrisisResponseState


def finalize_response(state: CrisisResponseState) -> dict:
    """
    Human Review 이후 최종 결과를 사용자에게 전달하는 노드
    """
    feedback = state.get("review_feedback", "").strip()
    review_status = state.get("review_status", "pending")
    draft_response = state.get("draft_response", "")
    manual_context = state.get("manual_context", "")  # 💡 기존 매뉴얼 가져오기

    data_result = state.get("data_result", {})
    metrics = data_result.get("metrics", {})

    # DuckDB 통계 요약
    metrics_summary = ""
    if metrics:
        metrics_summary = (
            "### 📊 과거 유사 사고 통계 (DuckDB)\n"
            f"- 총 유사 사고 건수 : {metrics.get('total_count', 0)}건\n"
            f"- 평균 요양급여액 : {metrics.get('avg_medical_expense', 0):,}원\n"
            f"- 평균 장해급여액 : {metrics.get('avg_disability_benefit', 0):,}원\n\n"
        )

    # 승인된 경우
    if review_status == "approved":
        final_report = (
            "==================================================\n"
            "🚨 학교 안전사고 대응 가이드\n"
            "==================================================\n\n"
            f"{metrics_summary}"
            "### 📚 대응 근거\n"
            "- 학생안전 매뉴얼(RAG)\n"
            "- DuckDB 사고 통계 분석\n\n"
            "### 📝 AI 종합 대응안\n"
            f"{draft_response}\n\n"
            "--------------------------------------------------\n"
            f"📢 검토 메모 : {feedback or '특이사항 없음'}\n"
            "=================================================="
        )
        status = "approved"
        detail_msg = "DuckDB 통계와 학생안전 매뉴얼을 기반으로 최종 대응 가이드 생성 완료"

    # 반려된 경우
    else:
        final_report = (
            "❌ 검토 반려\n"
            "--------------------------------------------------\n"
            f"수정 요청 : {feedback or '검토 의견을 확인하세요.'}\n"
            "--------------------------------------------------"
        )
        status = "rejected"
        detail_msg = "사람 검토 결과 반려"

    # 💡 상태 유실 방지를 위해 manual_context를 반환 사전에 반드시 포함시킵니다.
    return {
        "final_response": final_report,
        "manual_context": manual_context,
        "agent_trace": [
            {
                "agent": "최종 결과 생성",
                "status": status,
                "detail": detail_msg,
            }
        ],
    }