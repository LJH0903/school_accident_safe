# 학교 안전사고 예방 Multi-Agent 시스템

학교 안전 데이터 기반 위기 대응을 위한 최소 동작 스켈레톤입니다.

## 실행

```powershell
python -m pip install -r requirements.txt
streamlit run app/main.py
```

분석 요청을 실행하면 데이터 분석, 웹 조사, 종합 단계가 진행된 뒤 검토 대기 상태가 됩니다. 화면에서 승인 또는 반려를 선택하면 동일한 LangGraph 실행을 재개합니다.

