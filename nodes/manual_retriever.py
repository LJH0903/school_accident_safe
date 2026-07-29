# nodes/manual_retriever.py
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

# 💡 수정: 파일 임포트 시점에 즉시 로드하지 않고, db 로드를 함수나 지연(lazy) 구조로 방어합니다.
def _get_vector_db():
    embedding = OpenAIEmbeddings()  # 함수가 실행되는 시점에 비로소 환경 변수에서 API 키를 읽음
    return FAISS.load_local(
        "data/faiss_index",
        embedding,
        allow_dangerous_deserialization=True
    )

def manual_data_retriever(state):
    # 💡 런타임에 안전하게 DB와 리트리버를 빌드하여 환경 변수 꼬임 문제를 원천 차단
    db = _get_vector_db()
    retriever = db.as_retriever(search_kwargs={"k": 3})

    school_level = state.get('school_level', '')
    location = state.get('location', '')
    injury_part = state.get('injury_part', '')
    
    query = f"{school_level} {location} {injury_part}"

    print(f"\n🔍 [FAISS RAG 실행 쿼리]: '{query}'", flush=True)

    docs = retriever.invoke(query)

    print(f"📊 [FAISS 검색된 문서 개수]: {len(docs)}개", flush=True)

    if docs:
        manual = "\n\n".join(doc.page_content for doc in docs)
        print(f"📋 [FAISS 첫 번째 문단 샘플]: {docs[0].page_content[:100]}...", flush=True)
    else:
        manual = "관련 학생안전 매뉴얼의 근거 문단을 찾지 못했습니다."
        print("⚠️ FAISS에서 일치하는 문단을 전혀 찾지 못했습니다.", flush=True)

    return {
        "manual_context": manual,
        "agent_trace": [
            {
                "agent": "매뉴얼 검색",
                "status": "complete",
                "detail": f"FAISS 검색 완료 (검색된 문서: {len(docs)}개)"
            }
        ]
    }