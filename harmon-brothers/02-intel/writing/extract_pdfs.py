#!/usr/bin/env python3
"""Extract both PDFs from the Writing course."""

import os
import sys

SOURCE_DIR = "/home/wassef/courses/harmon-brothers/02-MAKE YOUR ADS FUNNY - 1 - WRITING/"
OUTPUT_DIR = "/home/wassef/courses/harmon-brothers/02-intel/writing/"

def extract_pdf(pdf_path, output_path, title):
    """Extract text from PDF using PyPDF2."""
    try:
        import PyPDF2
        
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            num_pages = len(reader.pages)
            
            lines = [
                f"# {title}",
                f"",
                f"**Source:** `{os.path.basename(pdf_path)}`",
                f"**Pages:** {num_pages}",
                f"",
                f"---",
                f"",
            ]
            
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text and text.strip():
                    lines.append(f"## Page {i+1}")
                    lines.append("")
                    lines.append(text.strip())
                    lines.append("")
                    lines.append("---")
                    lines.append("")
            
            with open(output_path, 'w', encoding='utf-8') as out:
                out.write('\n'.join(lines))
            
            print(f"Extracted {num_pages} pages -> {output_path}")
            return True
            
    except Exception as e:
        print(f"Error extracting {pdf_path}: {e}")
        return False

# Extract joke collection
extract_pdf(
    os.path.join(SOURCE_DIR, "01-A_Massive_Collection_of_Jokes_-_Harmon_Brothers_University.pdf"),
    os.path.join(OUTPUT_DIR, "joke-collection-raw.md"),
    "A Massive Collection of Jokes — Harmon Brothers University"
)

# Extract workbook
extract_pdf(
    os.path.join(SOURCE_DIR, "03-HBU_-_How_to_Make_Your_Ads_Funny_-_Section_1_Workbook.pdf"),
    os.path.join(OUTPUT_DIR, "workbook-section-1-raw.md"),
    "How to Make Your Ads Funny — Section 1 Workbook"
)

print("PDF extraction complete.")
