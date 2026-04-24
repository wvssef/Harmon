#!/usr/bin/env python3
"""
Extract all PDFs from Harmon Brothers 14 Day Script Challenge.
Saves to /home/wassef/courses/harmon-brothers/02-intel/script-challenge/
"""

import os
import subprocess

SOURCE_DIR = "/home/wassef/courses/harmon-brothers/01-14 DAY SCRIPT CHALLENGE"
OUTPUT_DIR = "/home/wassef/courses/harmon-brothers/02-intel/script-challenge"

# PDF files with their mapping
PDFS = [
    {"file": "01-INTRODUCTION.pdf", "output": "00-introduction.md", "title": "Introduction"},
    {"file": "02-1_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-1.md", "title": "Day 1 Workbook"},
    {"file": "03-2_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-2.md", "title": "Day 2 Workbook"},
    {"file": "03-Getting to Know Your Customer.pdf", "output": "getting-to-know-your-customer.md", "title": "Getting to Know Your Customer"},
    {"file": "04-3_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-3.md", "title": "Day 3 Workbook"},
    {"file": "05-4_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-4.md", "title": "Day 4 Workbook"},
    {"file": "06-5-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-5.md", "title": "Day 5 Workbook"},
    {"file": "07-6_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-6.md", "title": "Day 6 Workbook"},
    {"file": "08-7_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-7.md", "title": "Day 7 Workbook"},
    {"file": "09-8_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-8.md", "title": "Day 8 Workbook"},
    {"file": "10-9_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-9.md", "title": "Day 9 Workbook"},
    {"file": "11-10_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-10.md", "title": "Day 10 Workbook"},
    {"file": "12-11_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-11.md", "title": "Day 11 Workbook"},
    {"file": "13-12_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-12.md", "title": "Day 12 Workbook"},
    {"file": "14-13_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-13.md", "title": "Day 13 Workbook"},
    {"file": "15-14_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf", "output": "workbook-day-14.md", "title": "Day 14 Workbook"},
    {"file": "15-LEARN MORE ABOUT THE SUPER BUNDLE.pdf", "output": "super-bundle-info.md", "title": "Learn More About The Super Bundle"},
]

def extract_pdf(filepath):
    """Extract text from PDF using pdftotext or pymupdf"""
    try:
        # Try pdftotext first
        result = subprocess.run(
            ["pdftotext", "-layout", filepath, "-"],
            capture_output=True, text=True
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout
    except FileNotFoundError:
        pass
    
    # Try pymupdf
    try:
        import fitz  # pymupdf
        doc = fitz.open(filepath)
        text = ""
        for page in doc:
            text += page.get_text() + "\n\n---\n\n"
        return text
    except ImportError:
        pass
    
    # Try pdfminer
    try:
        from pdfminer.high_level import extract_text
        return extract_text(filepath)
    except ImportError:
        pass
    
    return None

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print(f"Extracting {len(PDFS)} PDFs...")
    
    for i, pdf_info in enumerate(PDFS):
        filepath = os.path.join(SOURCE_DIR, pdf_info["file"])
        output_path = os.path.join(OUTPUT_DIR, pdf_info["output"])
        
        if not os.path.exists(filepath):
            print(f"  [{i+1}/{len(PDFS)}] MISSING: {pdf_info['file']}")
            continue
        
        print(f"  [{i+1}/{len(PDFS)}] Extracting: {pdf_info['file']}")
        
        text = extract_pdf(filepath)
        
        if text:
            md_content = f"# {pdf_info['title']}\n\n"
            md_content += f"**Source:** `{pdf_info['file']}`\n\n---\n\n"
            md_content += text
            
            with open(output_path, 'w') as f:
                f.write(md_content)
            
            print(f"    → {output_path} ({len(text):,} chars)")
        else:
            print(f"    ❌ Failed to extract text")

if __name__ == "__main__":
    main()
