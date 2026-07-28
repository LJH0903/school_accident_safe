"""학교 안전 위기대응 시스템의 Streamlit 사용자 화면."""

from __future__ import annotations

import sys
from pathlib import Path
from uuid import uuid4

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.config import get_settings
from agents.graph import build_crisis_response_graph

from dotenv import load_dotenv
load_dotenv(override=True)

st.set_page_config(page_title="학교 안전 위기대응", page_icon="🛡️", layout="wide")


def _init_session() -> None:
    if "workflow" not in st.session_state:
        st.session_state.workflow = build_crisis_response_graph()
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = str(uuid4())
    if "result" not in st.session_state:
        st.session_state.result = {}


def _config() -> dict:
    return {"configurable": {"thread_id": st.session_state.thread_id}}


def _snapshot() -> dict:
    return dict(st.session_state.workflow.get_state(_config()).values)


# 1. _start_analysis 함수 내부 수정 (새로운 분석 시작 시 state 초기화 규격 명시)
def _start_analysis(school_level: str, location: str, injury_part: str) -> None:
    st.session_state.thread_id = str(uuid4())
    st.session_state.workflow.invoke(
        {
            "school_level": school_level,
            "location": location,
            "injury_part": injury_part,
            "data_result": {},       # 💡 과거 데이터 잔여물 초기화
            "web_results": [],       # 💡 이전 웹 결과 초기화
            "web_research": "",
            "draft_response": "",
            "final_response": "",
            "review_status": "pending",
            "errors": [],            # 💡 operator.add 작동 전 깨끗하게 비움
            "agent_trace": [],
            "source_urls": [],
        },
        config=_config(),
    )
    st.session_state.result = _snapshot()


def _apply_review(decision: str, feedback: str) -> None:
    st.session_state.workflow.update_state(
        _config(), {"review_status": decision, "review_feedback": feedback}
    )
    st.session_state.workflow.invoke(None, config=_config())
    st.session_state.result = _snapshot()


def _reset() -> None:
    st.session_state.thread_id = str(uuid4())
    st.session_state.result = {}


_init_session()
settings = get_settings()

# app/main.py (사이드바 영역 리팩토링)
with st.sidebar:
    st.header("🛠️ 시스템 제어")
    st.caption("새로운 위기 상황을 분석하거나 현재 세션을 초기화할 수 있습니다.")
    st.write("")
    
    # 사용자가 이해하기 쉬운 직관적인 문구로 변경 및 시각적 강조
    if st.button("🔄 새로운 사고 분석 시작하기", type="secondary", use_container_width=True):
        _reset()
        st.rerun()
        
    st.divider()

st.title("🛡️ 학교 안전사고 위기대응 솔루션")
st.caption("대용량 보상 데이터 OLAP 통계 분석 · 실시간 교육청 지침 검색 매핑 Multi-Agent 시스템")
st.divider()

# [고도화] 사고 정황 입력을 3대 핵심 변수로 정밀 매핑하는 입력 UI
st.subheader("📝 1단계: 발생 사고 정황 입력")
with st.form("incident_form"):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        school_level = st.selectbox(
            "🏫 학교급 선택",
            options=["유치원", "초등학교", "중학교", "고등학교", "특수학교","기타학교"],
            index=1  # 기본값 초등학교
        )

    with col2:
        location = st.selectbox(
            "📍 사고 장소 입력",
            options=["일반(교과)교실","특별교실(과학실)","특별교실(과학실 외)","학습지원공간","교무실",
            "행정실/방송실","기타 관리·행정공간","강당(체육관)","운동장",'놀이터',"기타 체육·집회공간","보건실",
            "탈의실/샤워실",'화장실',"기타 보건·위생공간",'복도','계단',"현관","승강기","기타 공용공간","급식실",
            "기숙사","기타 교내","영화관, 공연장","문화유적지","전시관, 체험관","실·내외 체육시설","어린이 놀이시설",
            "청소년 수련 시설","공원, 유원 시설","기타 문화·체육공간","교통구역(스쿨존 내)-차도","교통구역(스쿨존 내)-인도","교통구역(스쿨존 내)-자전거도로",
            "교통구역(스쿨존 내)-교통수단 안","교통구역(스쿨존 내)-기타 교통구역","교통구역(스쿨존 외)-차도","교통구역(스쿨존 외)-인도","교통구역(스쿨존 외)-자전거도로",
            "교통구역(스쿨존 외)-교통수단 안","교통구역(스쿨존 외)-기타 교통구역","강·바다·하천","산림·계곡", "기타 자연","가정","현장실습/근로지(직업계고)","숙박시설/식당","기타 교외"],
            index=1
        )
    with col3:
        injury_part = st.selectbox(
            "🤕 부상 부위 입력",
            # value="뇌(두개내)",
            options=["두피","뇌(두개내)","이마","눈","코","귀","볼","턱","입술 및 구강","치아","목구멍","목","흉부",
            "복부","내장기관","등","허리","어깨","위팔","팔꿈치","아래팔","손목","손","손가락","골반/엉덩이","넓적다리(허벅지)",
            "무릎","아래다리(종아리)","발목","발","발가락","기타"],
            index=1
        )
        
    submitted = st.form_submit_button("🚨 실데이터 기반 위기분석 시작", type="primary", use_container_width=True)

if submitted:
    if not location.strip() or not injury_part.strip():
        st.error("사고 장소와 부상 부위를 모두 명확히 입력해 주세요.")
    else:
        with st.spinner("🤖 Multi-Agent가 과거 데이터 분석 및 최신 지침을 탐색 중입니다..."):
            _start_analysis(school_level, location.strip(), injury_part.strip())

result = st.session_state.result
if not result:
    st.info("💡 위의 사고 정황을 입력하고 분석 버튼을 누르면 AI 협업 워크플로우가 즉시 기동됩니다.")
    st.stop()

# 2. 메트릭 지표 시각화 영역 수정 (73번 라인 부근)
st.divider()
st.subheader("📊 2단계: 에이전트 다차원 통합 분석 결과")
metrics_cols = st.columns(4)
status_map = {"pending": "🧑‍⚖️ 인간 승인 대기", "approved": "🟢 최종 승인 완료", "rejected": "🔴 반려 및 재분석"}

# DuckDB 새 스키마 규격에서 총 건수 안전하게 추출
current_data_res = result.get("data_result", {})
current_metrics = current_data_res.get("metrics", {})
total_incidents = current_metrics.get("total_count", 0)

metrics_cols[0].metric("진행 상태", status_map.get(result.get("review_status"), "진행 중"))
metrics_cols[1].metric("매핑된 과거 고위험군 규모", f"{total_incidents:,} 건")  # 💡 새 규격 반영
metrics_cols[2].metric("연동된 실시간 검색 출처", len(result.get("source_urls", [])))
metrics_cols[3].metric("감지된 시스템 에러", len(result.get("errors", [])))

# 분석 탭 레이아웃 구성
tab_draft, tab_evidence, tab_trace = st.tabs(["📋 위기대응 조치안 초안", "📚 데이터 및 분석 근거 데이터", "⛓️ 에이전트 실행 추적"])

with tab_draft:
    if result.get("final_response"):
        st.success("🏆 승인 및 확정된 최종 위기관리 가이드라인입니다.")
        st.markdown(result["final_response"])
        st.download_button(
            "💾 최종 대응 가이드라인 다운로드 (.md)",
            result["final_response"],
            file_name=f"GoldenTime_Final_Response_{school_level}_{location}.md",
            mime="text/markdown",
            use_container_width=True
        )
    else:
        st.warning("⚠️ 현재 최종 관리자의 검토 및 수정을 기다리고 있는 초안 상태입니다.")
        st.markdown(result.get("draft_response", "종합 대응 지침을 생성하는 중이거나 실패했습니다."))

with tab_evidence:
    st.markdown("### 💾 1. 과거 유사 중증 사고 통계 데이터 (DuckDB OLAP)")
    data_res = result.get("data_result", {})
    metrics = data_res.get("metrics", {})  # 💡 새로운 통합 단일 테이블 통계 구조 바인딩
    
    if data_res.get("status") == "ok" and metrics:
        # 새로운 영문 키값 규격에 맞게 카드형 UI 맵핑
        c1, c2, c3 = st.columns(3)
        c1.metric("과거 유사 조건 중증 사고율", f"{metrics.get('total_count', 0)}건 발생")
        c2.metric("과거 평균 지급 요양급여", f"{metrics.get('avg_medical_expense', 0):,} 원")
        c3.metric("과거 평균 지급 장해급여", f"{metrics.get('avg_disability_benefit', 0):,} 원")
        
        # 💡 만약 데이터 애널리스트가 추가 통계(인사이트나 표본)를 고도화했다면 출력하도록 방어벽 구성
        if metrics.get('most_frequent_type') or metrics.get('top_activity'):
            st.info(f"💡 **분석 인사이트:** 해당 정황은 과거 통계상 주로 **[{metrics.get('most_frequent_type', '미집계')}]** 형태로 사고가 발생했으며, 사고 당시 학생들은 주로 **[{metrics.get('top_activity', '미집계')}]** 활동을 하고 있었습니다.")
        
        if data_res.get("sample_rows"):
            st.markdown("#### 🔍 최상위 중상해 보상 지급 실제 표본 (Top 3)")
            st.dataframe(pd.DataFrame(data_res["sample_rows"]), use_container_width=True)
    else:
        # 데이터가 비어있거나 에러 메시지가 있을 경우 대응
        st.caption(data_res.get("message", "데이터 근거를 불러올 수 없거나 조건에 맞는 고위험 통계가 없습니다."))

    st.markdown("---")
    st.markdown("### 🌐 2. 교육부/교육청 실시간 행정 조치 매뉴얼 (Web Search)")
    web_res = result.get("web_results", [])
    if web_res:
        for item in web_res:
            if item.get("url"):
                st.markdown(f"📌 **[{item.get('title', '제목 없음')}]({item['url']})**")
                # 기존 item['body'] 대신 툴 규격(snippet)에 맞춰 안전하게 파싱하도록 튜닝
                st.write(f"*{item.get('snippet', item.get('body', '내용 요약 없음'))}*")
                st.caption(f"출처 링크: {item['url']}")
                st.write("")
    else:
        st.info("웹 검색 정보가 존재하지 않거나, 기본 표준 안전 대응 프로토콜로 폴백되었습니다.")

with tab_trace:
    st.markdown("### 🐾 에이전트별 추적 로그 (Agent Trace Log)")
    for trace in result.get("agent_trace", []):
        st.write(f"🤖 **[{trace['agent']}]** → 상태: `{trace['status']}` | 세부 활동 요약: {trace['detail']}")
    
    for error in result.get("errors", []):
        st.error(f"🚨 시스템 예외 감지: {error}")

# Human-in-the-loop 검토 영역
if result.get("review_status") == "pending":
    st.divider()
    st.subheader("🧑‍⚖️ 3단계: Human-in-the-loop 최종 통제 레이어")
    st.info("법적 리스크 및 행정 보고 매뉴얼 준수 여부를 최종 검토한 후, 조치안을 승인하거나 보완 요청(반려)을 하십시오.")
    
    with st.form("review_form"):
        feedback = st.text_area(
            "✍️ 수정 요구사항 및 행정 지시 사항 피드백 (반려 또는 최종 승인 시 반영할 내용)",
            placeholder="예: 보상금 리스크가 높으니 24시간 이내 교육청 서면 보고 절차를 상단에 강조할 것, 혹은 체육 시설 긴급 안전 점검 지시 포함 요망."
        )
        approve, reject = st.columns(2)
        approved = approve.form_submit_button("🟢 조치 가이드라인 최종 승인", type="primary", use_container_width=True)
        rejected = reject.form_submit_button("🔴 반려 및 AI 보완 분석 지시", use_container_width=True)
        
    if approved:
        _apply_review("approved", feedback)
        st.success("최종 가이드라인이 성공적으로 승인되었습니다.")
        st.rerun()
        
    if rejected:
        _apply_review("rejected", feedback)
        st.warning("초안이 반려되었습니다. AI가 피드백을 기반으로 재분석을 수행합니다.")
        st.rerun()