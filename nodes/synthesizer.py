"""분석 결과 종합 노드."""

from agents.state import CrisisResponseState


def synthesize_response(state: CrisisResponseState) -> CrisisResponseState:
    """분석 및 조사 결과를 검토용 대응 초안으로 결합한다."""
    # TODO: [Prompt Engineer] 세부 페르소나 및 Few-shot 프롬프트 고도화 필요
    draft = (
        "[검토용 위기 대응 초안]\n"
        f"- 데이터 분석: {state.get('data_analysis', '분석 결과 없음')}\n"
        f"- 외부 조사: {state.get('web_research', '조사 결과 없음')}"
    )
    return {"draft_response": draft, "review_status": "pending"}

