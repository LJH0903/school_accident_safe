"""사람의 검토 결정을 반영하는 최종화 노드."""

from agents.state import CrisisResponseState


def finalize_response(state: CrisisResponseState) -> CrisisResponseState:
    """승인 또는 반려 결정을 최종 상태에 기록한다."""
    # TODO: [Prompt Engineer] 세부 페르소나 및 Few-shot 프롬프트 고도화 필요
    decision = state.get("review_status", "rejected")
    if decision == "approved":
        return {"final_response": "승인 완료: " + state.get("draft_response", "")}
    return {"final_response": "반려됨: 초안을 수정한 뒤 다시 검토해 주세요."}

