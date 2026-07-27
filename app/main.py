"""학교 안전 위기대응 시스템의 최소 Streamlit 화면."""

from uuid import uuid4

import streamlit as st

from agents.graph import build_crisis_response_graph


st.set_page_config(page_title="학교 안전 위기대응", page_icon="🛡️", layout="wide")
st.title("🛡️ 학교 안전 위기대응 시스템")
st.caption("Multi-Agent 최소 동작 스켈레톤")

# TODO: [UI Developer] 에이전트 생각 프로세스 시각화 및 스타일 고도화 필요
if "workflow" not in st.session_state:
    st.session_state.workflow = build_crisis_response_graph()
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())
if "draft_response" not in st.session_state:
    st.session_state.draft_response = None

config = {"configurable": {"thread_id": st.session_state.thread_id}}
query = st.text_area("사고 상황 또는 분석 요청", placeholder="예: 운동장 미끄럼 사고 예방 대책")

if st.button("분석 요청 실행", type="primary", disabled=not query.strip()):
    result = st.session_state.workflow.invoke({"incident_query": query}, config=config)
    st.session_state.draft_response = result.get("draft_response")

if st.session_state.draft_response:
    st.subheader("검토 대기 중인 대응 초안")
    st.text(st.session_state.draft_response)

    approve, reject = st.columns(2)
    if approve.button("승인"):
        st.session_state.workflow.update_state(config, {"review_status": "approved"})
        result = st.session_state.workflow.invoke(None, config=config)
        st.success(result.get("final_response", "승인 처리되었습니다."))
        st.session_state.draft_response = None
    if reject.button("반려"):
        st.session_state.workflow.update_state(config, {"review_status": "rejected"})
        result = st.session_state.workflow.invoke(None, config=config)
        st.warning(result.get("final_response", "반려 처리되었습니다."))
        st.session_state.draft_response = None
