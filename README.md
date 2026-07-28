# 🚨 학교 고위험·중증 안전사고 예방 및 위기대응 AI 솔루션

본 프로젝트는 2021~2025년 학교 안전사고 및 보상 실데이터를 기반으로, 교내 고위험 중증 사고 발생 시 학교 관리자(교장/교감)의 초기 골든타임 대응, 행정 보고서 자동화, 법적/보상 리스크 관리 및 재발 방지 대책을 종합적으로 지원하는 **Streamlit · LangGraph 애플리케이션**입니다.

---

## 🛠️ 1. 제공 기능 및 핵심 메커니즘

*   **DuckDB 기반 데이터 프로파일링:** 대용량 데이터(80만 건)를 별도 서버 세팅 없이 메모리 내에서 초고속으로 분석(OLAP)하고, 조건별 유사 사고 통계 및 표본 조회를 수행합니다.
*   **DuckDuckGo 기반 실시간 웹 검색:** 별도의 API 키 발급 비용 없이 교육부 지침, 교육청 행정 규정 및 긴급 의료 조치 요령을 실시간으로 조사하고 출처를 명시합니다.
*   **하이브리드 엔진 아키텍처:** OpenAI 연결 시 고도화된 LLM 종합 프롬프트를 실행하며, API 미연결 시에도 에러 없이 규칙 기반(Rule-based) 안전 초안을 안전하게 생성합니다.
*   **Human-in-the-loop (인간 참여형 안전장치):** 행정적·법적 민감도를 고려하여 LangGraph `interrupt` 기능을 구현, 인간 관리자의 최종 승인 없이는 다음 단계로 진행되지 않도록 설계했습니다.
*   **통합 다운로드 화면:** AI의 실행 근거(DB 통계 및 웹 검색 출처), 에이전트 생각 프로세스 로그, 그리고 최종 승인된 위기대응안을 원클릭으로 다운로드할 수 있습니다.

---

## 🏗️ 2. 시스템 아키텍처 및 데이터 흐름

솔루션은 사용자가 Streamlit UI에 사고 정황을 입력하는 순간부터 아래와 같은 워크플로우로 유기적으로 작동합니다.

```text
[ 🧑‍🏫 교직원 / 사고 정황 입력 ]
        │
        ▼ (예: "초등학교 운동장에서 야구 중 넘어짐, 의식 혼미")
┌────────────────────────────────────────────────────────┐
│ 🎨 app/main.py (Streamlit UI 레이어)                   │
└───────────────────┬────────────────────────────────────┘
                    │ 1. State 전달 (school_level, location, injury_part 등)
                    ▼
┌────────────────────────────────────────────────────────┐
│ 🔄 agents/graph.py (LangGraph 제어 타워 - 척추 역할)    │
└───────────────────┬────────────────────────────────────┘
                    │ 2. 정황 데이터 분배 및 에이전트 순차 호출
                    ▼
    ┌───────────────────────┬───────────────────────┐
    │ (통계 및 보상금 분석) │ (지침 및 규정 검색)   │
    ▼                       ▼                       ▼
┌──────────────┐        ┌──────────────┐        ┌──────────────┐
│ data_analyst │        │web_researcher│        │ synthesizer  │
└──────┬───────┘        └──────┬───────┘        └──────┬───────┘
       │                       │                       │
       │ (Tool Calling)        │ (Tool Calling)        │ 3. 두 결과를 조합해
       │ DB 쿼리 실행          │ 덕덕고 대응 검색 실행      │    종합 가이드라인 작성
       ▼                       ▼                       ▼
┌──────────────┐        ┌──────────────┐        [ 🛑 INTERRUPT ]
│   DuckDB     │        │  DuckDuckGo  │        (Human-in-the-loop)
│ (80만건 압축)│        │   (Web)      │        최종 검토 및 승인 대기
└──────────────┘        └──────────────┘               │
                                                       │ 4. 관리자 승인(Approve) 시
                                                       ▼
                                                ┌──────────────┐
                                                │  finalizer   │ ──> [ 🟢 최종 대응안]
                                                └──────────────┘
📁 3. 최종 프로젝트 파일 구조
Plaintext
school_accident_safe/
│
├── 📂 data_pipeline/                  # 🛠️ Data 엔지니어 전용 공간
│   └── 📄 preprocess.py               # 80만 건 원본 엑셀 ➡️ DuckDB 변환 및 고위험 필터링
│
├── 📂 data/                           # 📊 데이터 보관 폴더 (Git 권장 제외)
│   ├── 📄 high_risk_accidents.duckdb  # 초고속 OLAP 분석용 파일 DB
│   └── 📄 sample_safety_incidents.csv # 초기 테스트용 샘플 데이터
│
├── 📂 agents/                         # 🧠 LangGraph 및 Core 설정
│   ├── 📄 state.py                    # 에이전트 간 공유 가방 (TypedDict) 정의
│   ├── 📄 graph.py                    # 워크플로우 라우팅 및 Interrupt 컴파일 설정
│   ├── 📄 tools.py                    # AI용 무기 창고 (DuckDB 쿼리 및 덕덕고 검색 함수)
│   ├── 📄 llm.py                      # LLM 모델 초기화 및 API 매핑
│   ├── 📄 config.py                   # 가상환경 및 프로젝트 환경 설정
│   └── 📄 __init__.py
│
├── 📂 nodes/                          # 🧑‍✈️ Multi-Agent 개별 페르소나/프롬프트
│   ├── 📄 data_analyst.py             # 과거 통계 및 보상금 리스크 분석 노드
│   ├── 📄 web_researcher.py           # 교육청 지침 및 대응 매뉴얼 웹 크롤러 노드
│   ├── 📄 synthesizer.py              # 분석+검색 결과 통합 종합 가이드 구성 노드
│   ├── 📄 finalizer.py                # 승인 후 최종 출력 담당 노드
│   └── 📄 __init__.py
│
├── 📂 app/                            # 💻 웹 인터페이스
│   ├── 📄 main.py                     # Streamlit 대시보드 (사고 입력 및 Human-in-the-loop)
│   └── 📄 __init__.py
│
├── 📄 .cursorrules                    # AI 코딩 어시스턴트(Codeium, Windsurf 등) 지침 파일
├── 📄 .gitignore                      # 대용량 DB 파일 및 .venv 보호 설정
├── 📄 .env.example                    # 환경변수 샘플 파일 (API Key 및 데이터 경로 관리)
├── 📄 README.md                       # 본 프로젝트 명세서
└── 📄 requirements.txt                # 필수 오픈소스 라이브러리 목록

🧑‍💻 4. 팀원별 R&R (역할 분담)
마감일까지 유기적인 동시 개발을 위해 파트를 엄격히 격리하여 진행합니다.

-Data / DB 엔지니어-

data_pipeline/preprocess.py 작성 및 실행 (80만 건 대용량 엑셀 ➡️ 중증/고위험군 추출 및 DuckDB 적재).
agents/tools.py에 DuckDB SQL 통계 쿼리 함수 및 DuckDuckGoSearchRun 웹 검색 함수 고도화.

-LangGraph 아키텍트-

agents/state.py 내 상태 스키마 변수 확정.
agents/graph.py 에이전트 순서 설계 및 interrupt_before=["finalizer"]를 활용한 Human-in-the-loop 분기 회로망 구축.

-Prompt 엔지니어-
nodes/ 폴더 내 에이전트별 페르소나 주입 및 역할 맞춤형 프롬프트 엔지니어링 (Few-shot 예시 작성).
합성 에이전트(synthesizer.py)의 종합 가이드라인 서식 가독성 최적화.

-UI 개발자-

app/main.py Streamlit 메인 화면 인터페이스 디자인.
LangGraph의 State Checkpointer와 연동하여 관리자가 화면에서 '승인/반려' 버튼 클릭 시 그래프가 깨어나 다시 흘러가도록 UI 리듀서 바인딩.

🚀 5. 실행 방법
PowerShell
# 1. 가상환경 생성 및 활성화
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # Mac/Linux: source .venv/bin/activate

# 2. 필수 의존성 라이브러리 설치
python -m pip install -r requirements.txt

# 3. 환경 변수 설정
Copy-Item .env.example .env   # Mac/Linux: cp .env.example .env

# 4. Streamlit 애플리케이션 가동
streamlit run app/main.py