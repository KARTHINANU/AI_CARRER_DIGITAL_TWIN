import json
import pymupdf
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app.services.resume_parser import extract_text_from_pdf
from app.services.resume_features import extract_features

sys.stdout.reconfigure(encoding='utf-8')
pdf_path = r"app\storage\resumes\d6a61802-ea14-4837-b987-031b07a2f282\2629c990-77ed-4a5a-b64d-0f1126c7c0b1.pdf"

print("============================================================")
print("BLOCK EXTRACTION (Showing Projects Page)")
print("============================================================")
try:
    doc = pymupdf.open(pdf_path)
    for page_num, page in enumerate(doc):
        blocks = page.get_text("blocks", sort=True)
        # Check if Projects is on this page
        page_text = " ".join([b[4] for b in blocks])
        if "PROJECTS" in page_text.upper() or "IntelliSQL" in page_text:
            print(f"--- PAGE {page_num+1} ---")
            for b in blocks:
                x0, y0, x1, y1, text, block_no, block_type = b
                if block_type == 0:
                    text_clean = text.replace('\n', ' | ')
                    print(f"Block {block_no} [{x0:.1f}, {y0:.1f}, {x1:.1f}, {y1:.1f}]: {text_clean}")
except Exception as e:
    print("Error reading blocks:", e)

print("\n============================================================")
print("PROJECT EXTRACTION OUTPUT")
print("============================================================")
try:
    text = extract_text_from_pdf(pdf_path)
    feats = extract_features(text)
    projects = feats.get("projects", [])
    print(f"PROJECT COUNT: {len(projects)}")
    for i, p in enumerate(projects):
        print(f"\nPROJECT {i+1}")
        print(f"Name: {p.get('name')}")
        print(f"Description: {p.get('description')}")
        print(f"Technologies: {', '.join(p.get('technologies', []))}")
except Exception as e:
    print("Error extracting:", e)
