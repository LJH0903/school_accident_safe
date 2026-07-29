from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

embedding = OpenAIEmbeddings()

db = FAISS.load_local(
    "data/faiss_index",
    embedding,
    allow_dangerous_deserialization=True
)

retriever = db.as_retriever(
    search_kwargs={"k": 3}
)

def manual_data_retriever(state):
    # 💡 1.쿼리 최적화: 공백, 줄바꿈, 라벨(학교급:)을 제거하고 핵심 키워드만 띄어쓰기로 연결합니다.
    # 이렇게 해야 임베딩 모델이 PDF 내의 유사한 문단을 정확하게 찾아낼 수 있습니다.
    school_level = state.get('school_level', '')
    location = state.get('location', '')
    injury_part = state.get('injury_part', '')
    
    query = f"{school_level} {location} {injury_part}"

    # 💡 2. 터미널 디버깅 로그 추가 (출력 버퍼 강제 밀어내기)
    print(f"\n🔍 [FAISS RAG 실행 쿼리]: '{query}'", flush=True)

    # 매뉴얼 검색 수행
    docs = retriever.invoke(query)

    # 💡 3. 검색 결과 개수 및 유효성 체크 로그
    print(f"📊 [FAISS 검색된 문서 개수]: {len(docs)}개", flush=True)

    if docs:
        manual = "\n\n".join(
            doc.page_content
            for doc in docs
        )
        # 검색된 첫 번째 청크의 앞부분 출력해서 확인
        print(f"📋 [FAISS 첫 번째 문단 샘플]: {docs[0].page_content[:100]}...", flush=True)
    else:
        # 검색 결과가 하나도 없을 때를 대비한 방어 코드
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