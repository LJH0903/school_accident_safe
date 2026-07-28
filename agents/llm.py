"""OpenAI 종합 응답을 선택적으로 제공하는 어댑터."""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from agents.config import get_settings


def generate_response(system_prompt: str, user_prompt: str) -> str | None:
    """API 키가 설정된 경우에만 LLM 응답을 생성하고, 아니면 ``None``을 반환한다."""
    settings = get_settings()
    if not settings.openai_api_key:
        return None
    model = ChatOpenAI(model=settings.openai_model, temperature=0.2)
    response = model.invoke([SystemMessage(system_prompt), HumanMessage(user_prompt)])
    return str(response.content)


# TODO: [Prompt Engineer] 운영 전에는 역할별 프롬프트, Few-shot 사례, 출력 JSON 스키마를 검토·고도화해야 합니다.

