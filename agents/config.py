"""환경변수 기반 애플리케이션 설정."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    data_path: str | None
    openai_api_key: str | None
    openai_model: str
    web_max_results: int
    web_timeout_seconds: int


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """`.env`를 읽고 애플리케이션 전반에서 공유할 설정을 반환한다."""
    load_dotenv()
    return Settings(
        data_path=os.getenv("SCHOOL_SAFETY_DATA_PATH") or None,
        openai_api_key=os.getenv("OPENAI_API_KEY") or None,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        web_max_results=int(os.getenv("WEB_MAX_RESULTS", "5")),
        web_timeout_seconds=int(os.getenv("WEB_TIMEOUT_SECONDS", "10")),
    )


# TODO: [DevOps] 운영 환경에서는 .env 대신 비밀 관리 서비스와 역할 기반 접근 제어를 연결해야 합니다.

