import os
from agents.graph import build_crisis_response_graph

def export_architecture_image():
    print("⏳ LangGraph 아키텍처 흐름도 컴파일 중...")
    
    # 1. 뼈대 그래프 빌드
    workflow = build_crisis_response_graph()
    
    # 2. 저장할 폴더가 없으면 자동 생성
    os.makedirs("data_pipeline", exist_ok=True)
    output_path = "data_pipeline/graph_architecture.png"
    
    try:
        # 3. Mermaid 기반 PNG 파일 저장 시도
        png_data = workflow.get_graph().draw_mermaid_png()
        
        with open(output_path, "wb") as f:
            f.write(png_data)
            
        print(f"🎉 성공! 최종 그래프 흐름도가 다음 경로에 저장되었습니다: {output_path}")
        
    except Exception as e:
        print(f"\n❌ 이미지 추출 실패: {e}")
        print("💡 [팁] 로컬 환경에 이미지 컴파일러가 없으므로 아래 Mermaid 텍스트 코드를 복사해서")
        print("   https://mermaid.live/ 사이트에 붙여넣으시면 고화질 다이어그램을 바로 볼 수 있습니다!\n")
        print("================== MERMAID CODE START ==================")
        print(workflow.get_graph().draw_mermaid())
        print("=================== MERMAID CODE END ===================")

if __name__ == "__main__":
    export_architecture_image()