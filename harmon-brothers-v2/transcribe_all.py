#!/usr/bin/env python3
"""
Harmon Brothers Course 2 — Batch Transcription via AssemblyAI
Processes all 34 videos, saves transcripts, creates manifest.
"""

import os
import sys
import json
import time
import re
import assemblyai as aai
from pathlib import Path
from datetime import datetime

# Config
COURSE_DIR = Path("/home/wassef/courses/harmon-brothers-v2")
TRANSCRIPT_DIR = COURSE_DIR / "01-transcripts"
MANIFEST_PATH = COURSE_DIR / "TRANSCRIPTION-MANIFEST.md"
PROGRESS_PATH = COURSE_DIR / ".transcription_progress.json"

aai.settings.api_key = os.environ["ASSEMBLYAI_API_KEY"]

# All 34 videos in module order
VIDEOS = [
    # Module 1
    ("1. The Harmon Brothers Structure", "1. The Harmon Brothers Structure.mp4", 1, 1, "the-harmon-brothers-structure"),
    ("1. The Harmon Brothers Structure", "2. Homework.mp4", 1, 2, "homework"),
    # Module 2
    ("2. Getting to Know Your Customer", "1. Getting to Know Your Customer.mp4", 2, 1, "getting-to-know-your-customer"),
    # Module 3
    ("3. The Pitch", "1. Testing Your Sales Pitch.mp4", 3, 1, "testing-your-sales-pitch"),
    ("3. The Pitch", "2. Practice Your Pitch.mp4", 3, 2, "practice-your-pitch"),
    ("3. The Pitch", "3. Homework.mp4", 3, 3, "homework"),
    # Module 4
    ("4. Getting To Know Your Competition", "1. Getting To Know Your Competition.mp4", 4, 1, "getting-to-know-your-competition"),
    ("4. Getting To Know Your Competition", "2. Competition - View Ad Library.mp4", 4, 2, "competition-view-ad-library"),
    # Module 5
    ("5. Identifying The Problem", "1. Identifying The Problem.mp4", 5, 1, "identifying-the-problem"),
    ("5. Identifying The Problem", "2. Creating Your Core Message.mp4", 5, 2, "creating-your-core-message"),
    ("5. Identifying The Problem", "3. Homework.mp4", 5, 3, "homework"),
    # Module 6
    ("6. Presenting The Problem", "1. Presenting The Problem.mp4", 6, 1, "presenting-the-problem"),
    ("6. Presenting The Problem", "2. Demonstrate Your Customer's Most Important Problem.mp4", 6, 2, "demonstrate-customers-most-important-problem"),
    ("6. Presenting The Problem", "3. Homework.mp4", 6, 3, "homework"),
    # Module 7
    ("7. Presenting The Solution Part 1", "1. Presenting The Solution Part 1.mp4", 7, 1, "presenting-the-solution-part-1"),
    ("7. Presenting The Solution Part 1", "2. Breaking Down The How.mp4", 7, 2, "breaking-down-the-how"),
    ("7. Presenting The Solution Part 1", "3. Homework.mp4", 7, 3, "homework"),
    # Module 8
    ("8. Presenting The Solution Part 2", "1. Presenting The Solution Part 2.mp4", 8, 1, "presenting-the-solution-part-2"),
    ("8. Presenting The Solution Part 2", "2. Depict The Solution.mp4", 8, 2, "depict-the-solution"),
    # Module 9
    ("9. Selling People On Your Solution", "1. Selling People On Your Solution.mp4", 9, 1, "selling-people-on-your-solution"),
    ("9. Selling People On Your Solution", "2. Features & Benefits.mp4", 9, 2, "features-and-benefits"),
    ("9. Selling People On Your Solution", "3. Homework.mp4", 9, 3, "homework"),
    # Module 10
    ("10. Writing Your Hook", "1. Writing Your Hook.mp4", 10, 1, "writing-your-hook"),
    ("10. Writing Your Hook", "2. 10 Hooks in 10 Minutes.mp4", 10, 2, "10-hooks-in-10-minutes"),
    ("10. Writing Your Hook", "3. Homework.mp4", 10, 3, "homework"),
    # Module 11
    ("11. Establishing Credibility & Authority", "1. Establishing Credibility & Authority.mp4", 11, 1, "establishing-credibility-and-authority"),
    ("11. Establishing Credibility & Authority", "2. Credibility to Reinforce Your Core Message.mp4", 11, 2, "credibility-to-reinforce-your-core-message"),
    ("11. Establishing Credibility & Authority", "3. Dealing With Objections.mp4", 11, 3, "dealing-with-objections"),
    ("11. Establishing Credibility & Authority", "4. Homework.mp4", 11, 4, "homework"),
    # Module 12
    ("12. Call To Action", "1. Call To Action.mp4", 12, 1, "call-to-action"),
    ("12. Call To Action", "2. Giving People Time to Act.mp4", 12, 2, "giving-people-time-to-act"),
    ("12. Call To Action", "3. Writing The Outro.mp4", 12, 3, "writing-the-outro"),
    ("12. Call To Action", "4. Homework.mp4", 12, 4, "homework"),
    # Module 13
    ("13. Writing & Refining Your Script Part 1", "1. Writing & Refining Your Script Part 1.mp4", 13, 1, "writing-and-refining-your-script-part-1"),
]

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
    13: "Writing & Refining Your Script Part 1",
}

def load_progress():
    if PROGRESS_PATH.exists():
        return json.loads(PROGRESS_PATH.read_text())
    return {}

def save_progress(progress):
    PROGRESS_PATH.write_text(json.dumps(progress, indent=2))

def get_output_filename(mod_num, lesson_num, slug):
    return f"{mod_num:02d}-{lesson_num:02d}-{slug}.md"

def format_duration(seconds):
    if not seconds:
        return "Unknown"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}h {m}m {s}s"
    return f"{m}m {s}s"

def transcribe_video(filepath, mod_num, lesson_num, slug, module_folder, video_filename):
    """Transcribe a single video file via AssemblyAI."""
    out_name = get_output_filename(mod_num, lesson_num, slug)
    out_path = TRANSCRIPT_DIR / out_name
    
    config = aai.TranscriptionConfig(
        language_code="en",
        speaker_labels=True,
        auto_highlights=True,
    )
    
    transcriber = aai.Transcriber()
    print(f"  Uploading & transcribing: {video_filename}...")
    
    transcript = transcriber.transcribe(str(filepath), config=config)
    
    if transcript.status == aai.TranscriptStatus.error:
        raise Exception(f"Transcription failed: {transcript.error}")
    
    # Calculate duration
    duration_secs = None
    if transcript.utterances and len(transcript.utterances) > 0:
        last_utt = transcript.utterances[-1]
        duration_secs = last_utt.end / 1000.0
    elif transcript.words and len(transcript.words) > 0:
        last_word = transcript.words[-1]
        duration_secs = last_word.end / 1000.0
    
    # Build transcript markdown
    md = f"""# Module {mod_num}: {MODULE_NAMES[mod_num]} — Lesson {lesson_num}

## Metadata
- **Source File:** `{module_folder}/{video_filename}`
- **Module:** {mod_num}. {MODULE_NAMES[mod_num]}
- **Lesson:** {lesson_num}
- **Duration:** {format_duration(duration_secs)}
- **Transcription:** AssemblyAI (speaker-diarized)
- **Date Processed:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}

---

## Transcript

"""
    
    if transcript.utterances:
        for utt in transcript.utterances:
            ts_start = format_duration(utt.start / 1000.0)
            md += f"**Speaker {utt.speaker}** [{ts_start}]: {utt.text}\n\n"
    else:
        # Fallback to raw text
        md += transcript.text + "\n"
    
    # Add highlights if available
    if transcript.auto_highlights and transcript.auto_highlights.results:
        md += "\n---\n\n## Key Highlights (Auto-detected)\n\n"
        for h in sorted(transcript.auto_highlights.results, key=lambda x: -x.count):
            md += f"- **{h.text}** (mentioned {h.count}x)\n"
    
    out_path.write_text(md)
    print(f"  ✅ Saved: {out_name} ({format_duration(duration_secs)})")
    
    return {
        "status": "success",
        "output_file": out_name,
        "duration_secs": duration_secs,
        "word_count": len(transcript.words) if transcript.words else 0,
        "speaker_count": len(set(u.speaker for u in transcript.utterances)) if transcript.utterances else 0,
    }

def write_manifest(progress):
    """Write the TRANSCRIPTION-MANIFEST.md file."""
    total = len(VIDEOS)
    done = sum(1 for v in VIDEOS if get_output_filename(v[2], v[3], v[4]) in progress and progress[get_output_filename(v[2], v[3], v[4])].get("status") == "success")
    failed = sum(1 for v in VIDEOS if get_output_filename(v[2], v[3], v[4]) in progress and progress[get_output_filename(v[2], v[3], v[4])].get("status") == "error")
    pending = total - done - failed
    
    md = f"""# TRANSCRIPTION MANIFEST — Harmon Brothers Course 2

**Total Videos:** {total}
**Completed:** {done} ✅
**Failed:** {failed} ❌
**Pending:** {pending} ⏳
**Last Updated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}

---

| # | Module | Lesson | File | Status | Duration | Words |
|---|--------|--------|------|--------|----------|-------|
"""
    
    idx = 0
    for folder, filename, mod_num, lesson_num, slug in VIDEOS:
        idx += 1
        key = get_output_filename(mod_num, lesson_num, slug)
        info = progress.get(key, {})
        status = info.get("status", "pending")
        duration = format_duration(info.get("duration_secs")) if info.get("duration_secs") else "—"
        words = info.get("word_count", "—")
        
        status_icon = {"success": "✅", "error": "❌", "pending": "⏳"}.get(status, "⏳")
        error_note = f" ({info.get('error', '')[:50]})" if status == "error" else ""
        
        md += f"| {idx} | {mod_num}. {MODULE_NAMES[mod_num][:30]} | {lesson_num}. {filename.replace('.mp4','')} | `{key}` | {status_icon}{error_note} | {duration} | {words} |\n"
    
    MANIFEST_PATH.write_text(md)

def main():
    progress = load_progress()
    
    print(f"=" * 60)
    print(f"HARMON BROTHERS COURSE 2 — BATCH TRANSCRIPTION")
    print(f"Videos: {len(VIDEOS)} | Already done: {sum(1 for v in VIDEOS if get_output_filename(v[2], v[3], v[4]) in progress and progress[get_output_filename(v[2], v[3], v[4])].get('status') == 'success')}")
    print(f"=" * 60)
    
    for folder, filename, mod_num, lesson_num, slug in VIDEOS:
        key = get_output_filename(mod_num, lesson_num, slug)
        
        # Skip already completed
        if key in progress and progress[key].get("status") == "success":
            print(f"⏭️  Skipping (already done): {key}")
            continue
        
        filepath = COURSE_DIR / folder / filename
        if not filepath.exists():
            print(f"⚠️  File not found: {filepath}")
            progress[key] = {"status": "error", "error": "File not found"}
            save_progress(progress)
            write_manifest(progress)
            continue
        
        print(f"\n📹 [{mod_num}.{lesson_num}] {filename}")
        
        try:
            result = transcribe_video(filepath, mod_num, lesson_num, slug, folder, filename)
            progress[key] = result
        except Exception as e:
            print(f"  ❌ Error: {e}")
            progress[key] = {"status": "error", "error": str(e)}
        
        save_progress(progress)
        write_manifest(progress)
    
    # Final manifest
    write_manifest(progress)
    
    done = sum(1 for v in progress.values() if v.get("status") == "success")
    failed = sum(1 for v in progress.values() if v.get("status") == "error")
    total_words = sum(v.get("word_count", 0) for v in progress.values())
    total_duration = sum(v.get("duration_secs", 0) for v in progress.values() if v.get("duration_secs"))
    
    print(f"\n{'=' * 60}")
    print(f"TRANSCRIPTION COMPLETE")
    print(f"Success: {done}/{len(VIDEOS)} | Failed: {failed}")
    print(f"Total words: {total_words:,} | Total duration: {format_duration(total_duration)}")
    print(f"{'=' * 60}")

if __name__ == "__main__":
    main()
