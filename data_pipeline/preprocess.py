# data_pipeline/preprocess.py
import pandas as pd
import duckdb
import os

def create_high_risk_db():
    print("고위험 학교 안전사고 보상 데이터 적재시작")
    
    comp_path = "data/★2021-2025 학교안전사고 보상 데이터.xlsx"
    db_output = "data/high_risk_accidents.duckdb"
    years = ['2021', '2022', '2023', '2024', '2025']
    
    comp_list = []
    
    # 1. 5개년 데이터 통합 및 고위험군 필터링
    for year in years:
        df_c = pd.read_excel(comp_path, sheet_name=year)
        
        # 중증 사고 정의 (장해/간병/유족/위로금 지급 건 또는 요양급여 상위 5%)
        q_limit = df_c['요양급여'].quantile(0.95) if '요양급여' in df_c.columns else 5000000
        
        high_risk_cond = (
            (df_c.get('장해급여', 0) > 0) | 
            (df_c.get('간병급여', 0) > 0) | 
            (df_c.get('유족급여', 0) > 0) | 
            (df_c.get('위로금', 0) > 0) | 
            (df_c.get('요양급여', 0) >= q_limit)
        )
        comp_list.append(df_c[high_risk_cond])
        
    df_final = pd.concat(comp_list, ignore_index=True)
    
    # 공백 제거 및 문자열 정형화
    for col in ['학교급', '사고장소', '사고부위', '사고형태']:
        if col in df_final.columns:
            df_final[col] = df_final[col].astype(str).str.strip()
            
    print(f"   => 고위험 보상 데이터 필터링 완료: {len(df_final)}건")

    # 2. DuckDB 적재
    if not os.path.exists('data'):
        os.makedirs('data')
        
    conn = duckdb.connect(db_output)
    # 단일 마스터 테이블로 저장
    conn.execute("CREATE OR REPLACE TABLE high_risk_accidents AS SELECT * FROM df_final")
    # 조회 성능 최적화를 위한 인덱스 생성
    conn.execute("CREATE INDEX IF NOT EXISTS idx_lookup ON high_risk_accidents (학교급, 사고장소, 사고부위)")
    
    print(f"✅ [성공] 단일 테이블 아키텍처 구축 완료! DB 경로: {db_output}")
    conn.close()

if __name__ == "__main__":
    create_high_risk_db()