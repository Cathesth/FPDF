import fitz  # PyMuPDF

def merge_pdf_pages_vertically(input_pdf_path, output_pdf_path):
    # 입력 PDF 열기
    src_doc = fitz.open(input_pdf_path)
    
    # 각 페이지의 너비와 높이 정보를 저장할 리스트
    width = 0
    total_height = 0
    pages_rects = []
    
    # 모든 페이지의 크기를 측정하여 새 문서의 너비(가장 넓은 페이지 기준)와 총 높이 계산
    for page in src_doc:
        rect = page.rect
        width = max(width, rect.width)
        pages_rects.append((total_height, rect))
        total_height += rect.height
        
    # 새로운 빈 PDF 생성
    dest_doc = fitz.open()
    
    # 계산된 전체 너비와 높이로 새 페이지 생성
    dest_page = dest_doc.new_page(width=width, height=total_height)
    
    # 각 페이지를 새 페이지에 하나씩 이어붙이기
    for i, page in enumerate(src_doc):
        y_offset, rect = pages_rects[i]
        
        # 붙여넣을 위치 지정 (left, top, right, bottom)
        target_rect = fitz.Rect(0, y_offset, rect.width, y_offset + rect.height)
        
        # 새 페이지의 지정된 영역에 원본 페이지 내용(벡터 그대로) 출력
        dest_page.show_pdf_page(target_rect, src_doc, i)
        
        # 하이퍼링크 및 Annotation 복제 (중복 방지 로직 적용)
        seen_links = set()
        for link in page.get_links():
            original_rect = fitz.Rect(link["from"])
            new_rect = fitz.Rect(
                original_rect.x0, original_rect.y0 + y_offset,
                original_rect.x1, original_rect.y1 + y_offset
            )
            
            # 노션 등에서 PDF 변환 시 링크가 여러 겹으로 생성되어 뷰어(크롬 등)가 혼동하는 버그를 막기 위해 중복 좌표 필터링
            link_sig = (round(new_rect.x0, 1), round(new_rect.y0, 1), round(new_rect.x1, 1), round(new_rect.y1, 1), link.get("uri", ""))
            if link_sig in seen_links:
                continue
            seen_links.add(link_sig)
            
            new_link = {"kind": link["kind"], "from": new_rect}
            if "uri" in link:
                new_link["uri"] = link["uri"]
            
            # 내부 이동 링크인 경우
            if link["kind"] == fitz.LINK_GOTO:
                target_page_idx = link.get("page", 0)
                new_link["page"] = 0
                
                target_y_offset = pages_rects[target_page_idx][0] if target_page_idx < len(pages_rects) else 0
                original_to = fitz.Point(link.get("to", (0, 0)))
                new_link["to"] = fitz.Point(original_to.x, original_to.y + target_y_offset)
                
            dest_page.insert_link(new_link)
        
    # 결과 저장 (가비지가 생성되었을 수 있으므로 가비지 컬렉션 옵션 사용 가능, 기본으로도 충분)
    dest_doc.save(output_pdf_path)
    src_doc.close()
    dest_doc.close()
    print(f"완료! 1페이지로 이어붙인 파일이 저장되었습니다: {output_pdf_path}")

if __name__ == "__main__":
    # 사용 예시: 
    import os
    
    # 스크립트가 위치한 폴더(AJH/33_FPDF)의 경로를 자동으로 잡도록 설정
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    input_file = os.path.join(current_dir, "input.pdf")    # 변환할 원본 PDF 파일명
    output_file = os.path.join(current_dir, "output.pdf")  # 저장될 PDF 파일명
    
    try:
        merge_pdf_pages_vertically(input_file, output_file)
    except FileNotFoundError:
        print(f"오류: '{input_file}' 파일을 찾을 수 없습니다. 같은 폴더에 파일이 있는지 확인해주세요.")
    except Exception as e:
        print(f"변환 중 오류가 발생했습니다: {e}")
