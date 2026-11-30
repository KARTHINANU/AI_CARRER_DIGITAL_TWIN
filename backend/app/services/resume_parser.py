import pymupdf  # PyMuPDF
import re

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from a PDF file using PyMuPDF safely.
    Handles empty PDFs, encrypted PDFs, etc.
    Returns the extracted text.
    Raises ValueError if extraction fails completely.
    """
    text_content = []
    
    try:
        doc = pymupdf.open(file_path)
    except Exception as e:
        raise ValueError(f"Could not open PDF file: {e}")
        
    if doc.is_encrypted:
        raise ValueError("PDF is encrypted")
        
    if doc.page_count == 0:
        raise ValueError("PDF has no pages")
        
    for page_num in range(doc.page_count):
        page = doc.load_page(page_num)
        blocks = page.get_text("blocks", sort=True)
        for b in blocks:
            # block structure: (x0, y0, x1, y1, "text", block_no, block_type)
            # block_type == 0 is text
            if len(b) >= 7 and b[6] == 0:
                text = b[4].strip()
                if text:
                    text_content.append(text)
            
    doc.close()
    
    combined_text = "\n\n".join(text_content)
    
    # Normalize excessive whitespace
    combined_text = re.sub(r'\n{3,}', '\n\n', combined_text)
    combined_text = combined_text.strip()
    
    if not combined_text:
        raise ValueError("No extractable text found in PDF")
        
    return combined_text
