#!/usr/bin/env python3
"""
Extract content from all 12 PDF workbooks and the XLSX file.
"""
import fitz  # PyMuPDF
import openpyxl
from pathlib import Path
from datetime import datetime

COURSE_DIR = Path("/home/wassef/courses/harmon-brothers-v2")
INTEL_DIR = COURSE_DIR / "02-intel"
INTEL_DIR.mkdir(exist_ok=True)

MODULE_NAMES = {
    1: "The Harmon Brothers Structure",
    2: "Getting to Know Your Customer",
    3: "The Pitch",
    4: "Getting To Know Your Competition",
    5: "Identifying The Problem",
    6: "Presenting The Problem",
    7: "Presenting The Solution Part 1",
    8: "Presenting The Solution Part 2",
    9: "Selling People On Your Solution",
    10: "Writing Your Hook",
    11: "Establishing Credibility & Authority",
    12: "Call To Action",
}

PDF_FILES = {
    1: "1. The Harmon Brothers Structure/1_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    2: "2. Getting to Know Your Customer/2_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    3: "3. The Pitch/3_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    4: "4. Getting To Know Your Competition/4_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    5: "5. Identifying The Problem/5-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    6: "6. Presenting The Problem/6_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    7: "7. Presenting The Solution Part 1/7_-_14_Day_Scriptt_Challengve_Workbook_-_Editable.pdf",
    8: "8. Presenting The Solution Part 2/8_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    9: "9. Selling People On Your Solution/9_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    10: "10. Writing Your Hook/10_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    11: "11. Establishing Credibility & Authority/11_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
    12: "12. Call To Action/12_-_14_Day_Script_Challenge_Workbook_-_Editable.pdf",
}

XLSX_FILE = "2. Getting to Know Your Customer/Key Phrase Review.xlsx"

def extract_pdf(mod_num, rel_path):
    """Extract text from a PDF workbook."""
    filepath = COURSE_DIR / rel_path
    if not filepath.exists():
        print(f"  ⚠️ Not found: {filepath}")
        return None
    
    doc = fitz.open(str(filepath))
    pages = []
    
    for i, page in enumerate(doc):
        text = page.get_text("text")
        if text.strip():
            pages.append(f"### Page {i+1}\n\n{text.strip()}")
    
    doc.close()
    
    # Also try to extract form fields
    doc2 = fitz.open(str(filepath))
    form_fields = []
    for page in doc2:
        widgets = page.widgets()
        if widgets:
            for widget in widgets:
                field_name = widget.field_name or "unnamed"
                field_value = widget.field_value or ""
                field_type = widget.field_type_string
                form_fields.append(f"- **{field_name}** ({field_type}): {field_value if field_value else '[empty field]'}")
    doc2.close()
    
    md = f"""# Workbook {mod_num}: {MODULE_NAMES[mod_num]}
## 14 Day Script Challenge Workbook

**Source:** `{rel_path}`
**Module:** {mod_num}. {MODULE_NAMES[mod_num]}
**Type:** PDF Workbook (Editable)
**Extracted:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}

---

## Content

{chr(10).join(pages)}
"""
    
    if form_fields:
        md += f"""
---

## Form Fields / Fillable Areas

These are the interactive workbook fields students fill in:

{chr(10).join(form_fields)}
"""
    
    return md

def extract_xlsx(rel_path):
    """Extract content from the Key Phrase Review XLSX."""
    filepath = COURSE_DIR / rel_path
    if not filepath.exists():
        print(f"  ⚠️ Not found: {filepath}")
        return None
    
    wb = openpyxl.load_workbook(str(filepath), data_only=True)
    
    md = f"""# Key Phrase Review — Spreadsheet Extraction

**Source:** `{rel_path}`
**Type:** XLSX Workbook
**Extracted:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}

---

"""
    
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        md += f"## Sheet: {sheet_name}\n\n"
        
        # Get all rows
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            md += "*Empty sheet*\n\n"
            continue
        
        # Find header row (first non-empty)
        header = rows[0]
        header_strs = [str(h) if h is not None else "" for h in header]
        
        # Build table
        md += "| " + " | ".join(header_strs) + " |\n"
        md += "| " + " | ".join(["---"] * len(header_strs)) + " |\n"
        
        for row in rows[1:]:
            cells = [str(c) if c is not None else "" for c in row]
            if any(c.strip() for c in cells):  # Skip fully empty rows
                md += "| " + " | ".join(cells) + " |\n"
        
        md += "\n"
    
    wb.close()
    return md

def main():
    print("=" * 60)
    print("PHASE 3: PDF/XLSX EXTRACTION")
    print("=" * 60)
    
    # Extract PDFs
    for mod_num in sorted(PDF_FILES.keys()):
        print(f"\n📄 Extracting workbook {mod_num}: {MODULE_NAMES[mod_num]}...")
        content = extract_pdf(mod_num, PDF_FILES[mod_num])
        if content:
            out_path = INTEL_DIR / f"workbook-{mod_num:02d}-{MODULE_NAMES[mod_num].lower().replace(' ', '-').replace('&', 'and')}.md"
            out_path.write_text(content)
            print(f"  ✅ Saved: {out_path.name} ({len(content):,} chars)")
    
    # Extract XLSX
    print(f"\n📊 Extracting Key Phrase Review.xlsx...")
    xlsx_content = extract_xlsx(XLSX_FILE)
    if xlsx_content:
        out_path = INTEL_DIR / "workbook-key-phrase-review.md"
        out_path.write_text(xlsx_content)
        print(f"  ✅ Saved: {out_path.name} ({len(xlsx_content):,} chars)")
    
    print(f"\n{'=' * 60}")
    print("PDF/XLSX EXTRACTION COMPLETE")
    print(f"{'=' * 60}")

if __name__ == "__main__":
    main()
