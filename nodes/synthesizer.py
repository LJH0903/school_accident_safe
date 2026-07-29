from agents.state import CrisisResponseState
from agents.llm import generate_response


def synthesize_response(state: CrisisResponseState) -> dict:
    print("--- 🤖 SYNTHESIZER : 통계 + 학생안전 매뉴얼 종합 분석 ---")

    # 사고 정보
    school_level = state.get("school_level", "미지정")
    location = state.get("location", "미지정")
    injury_part = state.get("injury_part", "미지정")

    # DuckDB 분석 결과
    data_result = state.get("data_result", {})
    metrics = data_result.get("metrics", {})

    if metrics:
        data_analysis = (
            f"- 유사 사고 : {metrics.get('total_count',0)}건\n"
            f"- 평균 요양급여 : {metrics.get('avg_medical_expense',0):,}원\n"
            f"- 평균 장해급여 : {metrics.get('avg_disability_benefit',0):,}원"
        )
    else:
        data_analysis = "관련 통계가 없습니다."

    # ⭐ FAISS 검색 결과
    manual_context = state.get(
        "manual_context",
        "관련 학생안전 매뉴얼을 찾지 못했습니다."
    )

    # -------------------------
    # System Prompt
    # -------------------------
    system_prompt = """
당신은 학교 안전사고 대응 전문가입니다.

반드시 아래 규칙을 지키세요.

1. 학생안전 매뉴얼을 가장 중요한 근거로 사용합니다.

2. DuckDB 통계는 위험도 설명에만 사용합니다.

3. 매뉴얼에 없는 내용은 절대로 추측하지 않습니다.

4. 학교장이 바로 실행할 수 있도록 작성합니다.

5. Markdown 형식으로 작성합니다.

출력 형식

## 1. 즉시 응급조치

## 2. 보호자 연락

## 3. 학교 행정조치

## 4. 재발방지

## 5. 사고 위험도 참고
"""

    # -------------------------
    # User Prompt
    # -------------------------
    user_prompt = f"""
[사고 정보]

학교급 : {school_level}

사고장소 : {location}

부상부위 : {injury_part}

----------------------------------------

[학생안전 매뉴얼]

{manual_context}

----------------------------------------

[DuckDB 사고 통계]

{data_analysis}

위 내용을 종합하여
학교장이 즉시 사용할 수 있는
학교 안전사고 대응 가이드를 작성하세요.
"""

    # -------------------------
    # LLM 호출
    # -------------------------
    try:
        draft_response = generate_response(
            system_prompt,
            user_prompt
        )

        if not draft_response:
            raise ValueError("LLM 응답 없음")

    except Exception as e:
        print(e)
        draft_response = f"""
# 학교 안전사고 대응 가이드

## 1. 즉시 응급조치

- 학생의 상태를 확인합니다.
- 필요 시 119에 신고합니다.
- 추가 부상을 방지합니다.

## 2. 보호자 연락

- 보호자에게 즉시 사고 상황을 안내합니다.

## 3. 학교 행정조치

- 사고 발생 사실을 기록합니다.
- 필요한 경우 교육청에 보고합니다.

## 4. 재발방지

- 사고 원인을 확인합니다.
- 위험 시설을 개선합니다.

## 5. 사고 위험도 참고

{data_analysis}
"""

    # 🛠️ 중요: manual_context 키와 값을 명시적으로 포함하여 반환해야 상태가 유지됩니다!
    return {
        "draft_response": draft_response,
        "manual_context": manual_context,  # 💡 이 부분이 추가되었습니다.
        "review_status": "pending",
        "agent_trace": [
            {
                "agent": "Synthesizer",
                "status": "complete",
                "detail": "DuckDB 통계와 학생안전 매뉴얼을 종합하여 대응안 생성"
            }
        ]
    }