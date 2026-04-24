#!/usr/bin/env python3
"""
Batch transcription of Harmon Brothers 14 Day Script Challenge videos.
Uses AssemblyAI API for transcription.
Processes videos in order, saves transcripts as markdown.
"""

import os
import sys
import json
import time
import subprocess
import assemblyai as aai

# Configuration
SOURCE_DIR = "/home/wassef/courses/harmon-brothers/01-14 DAY SCRIPT CHALLENGE"
OUTPUT_DIR = "/home/wassef/courses/harmon-brothers/01-transcripts/script-challenge"
MANIFEST_PATH = os.path.join(OUTPUT_DIR, "TRANSCRIPTION-MANIFEST.md")

aai.settings.api_key = os.environ.get("ASSEMBLYAI_API_KEY")

# Ordered list of all 38 mp4 files with metadata
VIDEOS = [
    {"file": "02-Day 1 from Harmon Brothers on Vimeo.mp4", "day": 1, "lesson": "day-1-main", "title": "Day 1 - Introduction & Framework Overview"},
    {"file": "02.01-Day 1 Homework from Harmon Brothers on Vimeo.mp4", "day": 1, "lesson": "day-1-homework", "title": "Day 1 - Homework"},
    {"file": "03-Day 2 from Harmon Brothers on Vimeo.mp4", "day": 2, "lesson": "day-2-main", "title": "Day 2 - Know Your Customer"},
    {"file": "04-Day 3 - Activity 1 from Harmon Brothers on Vimeo.mp4", "day": 3, "lesson": "day-3-activity-1", "title": "Day 3 - Activity 1"},
    {"file": "04.01-Day 3 - Activity 2 from Harmon Brothers on Vimeo.mp4", "day": 3, "lesson": "day-3-activity-2", "title": "Day 3 - Activity 2"},
    {"file": "04.02-Day 3 Homework from Harmon Brothers on Vimeo.mp4", "day": 3, "lesson": "day-3-homework", "title": "Day 3 - Homework"},
    {"file": "05-Day 4 from Harmon Brothers on Vimeo.mp4", "day": 4, "lesson": "day-4-main", "title": "Day 4 - Competition Research"},
    {"file": "05.01-Competition - View Ad Library from Harmon Brothers on Vimeo.mp4", "day": 4, "lesson": "day-4-ad-library", "title": "Day 4 - View Ad Library"},
    {"file": "06-Day 5 Activity 1 from Harmon Brothers on Vimeo.mp4", "day": 5, "lesson": "day-5-activity-1", "title": "Day 5 - Activity 1"},
    {"file": "06.01-Day 5 Activity 2 from Harmon Brothers on Vimeo.mp4", "day": 5, "lesson": "day-5-activity-2", "title": "Day 5 - Activity 2"},
    {"file": "06.02-Day 5 Homework from Harmon Brothers on Vimeo.mp4", "day": 5, "lesson": "day-5-homework", "title": "Day 5 - Homework"},
    {"file": "07-Day 6 Act 1 from Harmon Brothers on Vimeo.mp4", "day": 6, "lesson": "day-6-act-1", "title": "Day 6 - Act 1"},
    {"file": "07.01-Day 6 Act 2 from Harmon Brothers on Vimeo.mp4", "day": 6, "lesson": "day-6-act-2", "title": "Day 6 - Act 2"},
    {"file": "07.02-Day 6 Homework from Harmon Brothers on Vimeo.mp4", "day": 6, "lesson": "day-6-homework", "title": "Day 6 - Homework"},
    {"file": "08-Day 7 Act 1 from Harmon Brothers on Vimeo.mp4", "day": 7, "lesson": "day-7-act-1", "title": "Day 7 - Act 1"},
    {"file": "08.01-Day 7 Act 2 from Harmon Brothers on Vimeo.mp4", "day": 7, "lesson": "day-7-act-2", "title": "Day 7 - Act 2"},
    {"file": "08.02-Day 7 Homework from Harmon Brothers on Vimeo.mp4", "day": 7, "lesson": "day-7-homework", "title": "Day 7 - Homework"},
    {"file": "09-Day 8 Act 1 from Harmon Brothers on Vimeo.mp4", "day": 8, "lesson": "day-8-act-1", "title": "Day 8 - Act 1"},
    {"file": "09.01-Day 8 Act 2 from Harmon Brothers on Vimeo.mp4", "day": 8, "lesson": "day-8-act-2", "title": "Day 8 - Act 2"},
    {"file": "10-Day 9 Act 1 & 2 from Harmon Brothers on Vimeo.mp4", "day": 9, "lesson": "day-9-act-1-2", "title": "Day 9 - Acts 1 & 2"},
    {"file": "10.01-Day 9 Act 3 from Harmon Brothers on Vimeo.mp4", "day": 9, "lesson": "day-9-act-3", "title": "Day 9 - Act 3"},
    {"file": "10.02-Day 9 Homework from Harmon Brothers on Vimeo.mp4", "day": 9, "lesson": "day-9-homework", "title": "Day 9 - Homework"},
    {"file": "11-Day 10 Act 1 from Harmon Brothers on Vimeo.mp4", "day": 10, "lesson": "day-10-act-1", "title": "Day 10 - Act 1"},
    {"file": "11.01-Day 10 Act 2 from Harmon Brothers on Vimeo.mp4", "day": 10, "lesson": "day-10-act-2", "title": "Day 10 - Act 2"},
    {"file": "11.02-Day 10 Homework from Harmon Brothers on Vimeo.mp4", "day": 10, "lesson": "day-10-homework", "title": "Day 10 - Homework"},
    {"file": "12-Day 11 Act 1 from Harmon Brothers on Vimeo.mp4", "day": 11, "lesson": "day-11-act-1", "title": "Day 11 - Act 1"},
    {"file": "12.01-Day 11 Act 3 from Harmon Brothers on Vimeo.mp4", "day": 11, "lesson": "day-11-act-3", "title": "Day 11 - Act 3"},
    {"file": "12.02-Day 11 Homework from Harmon Brothers on Vimeo.mp4", "day": 11, "lesson": "day-11-homework", "title": "Day 11 - Homework"},
    {"file": "13-Dat 12 Act 1 from Harmon Brothers on Vimeo.mp4", "day": 12, "lesson": "day-12-act-1", "title": "Day 12 - Act 1"},
    {"file": "13.01-Day 12 Act 2 from Harmon Brothers on Vimeo.mp4", "day": 12, "lesson": "day-12-act-2", "title": "Day 12 - Act 2"},
    {"file": "13.02-Day 12 Homework from Harmon Brothers on Vimeo.mp4", "day": 12, "lesson": "day-12-homework", "title": "Day 12 - Homework"},
    {"file": "14-Day 13 Act 1 from Harmon Brothers on Vimeo.mp4", "day": 13, "lesson": "day-13-act-1", "title": "Day 13 - Act 1"},
    {"file": "14.01-Day 13 Act 2 from Harmon Brothers on Vimeo.mp4", "day": 13, "lesson": "day-13-act-2", "title": "Day 13 - Act 2"},
    {"file": "15-Day 14 Act 1 from Harmon Brothers on Vimeo.mp4", "day": 14, "lesson": "day-14-act-1", "title": "Day 14 - Act 1"},
    {"file": "15.01-Day 14 Act 2 from Harmon Brothers on Vimeo.mp4", "day": 14, "lesson": "day-14-act-2", "title": "Day 14 - Act 2"},
    {"file": "15.02-Day 14 CuffedUp Final from Harmon Brothers on Vimeo.mp4", "day": 14, "lesson": "day-14-cuffedup-final", "title": "Day 14 - CuffedUp Final"},
    {"file": "15.03-Super Bundle Upsell from Harmon Brothers on Vimeo.mp4", "day": 14, "lesson": "day-14-super-bundle-upsell", "title": "Day 14 - Super Bundle Upsell"},
    {"file": "15.04-Day 14 Homework from Harmon Brothers on Vimeo.mp4", "day": 14, "lesson": "day-14-homework", "title": "Day 14 - Homework"},
]

def get_duration(filepath):
    """Get video duration using ffprobe"""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", filepath],
            capture_output=True, text=True
        )
        info = json.loads(result.stdout)
        duration = float(info["format"]["duration"])
        mins = int(duration // 60)
        secs = int(duration % 60)
        return f"{mins}m {secs}s", duration
    except:
        return "unknown", 0

def extract_audio(video_path, audio_path):
    """Extract audio from video for faster upload"""
    result = subprocess.run(
        ["ffmpeg", "-i", video_path, "-vn", "-acodec", "libmp3lame", "-ab", "64k", "-ar", "16000", "-ac", "1", "-y", audio_path],
        capture_output=True, text=True
    )
    return result.returncode == 0

def transcribe_video(video_info, index, total):
    """Transcribe a single video using AssemblyAI"""
    filename = video_info["file"]
    filepath = os.path.join(SOURCE_DIR, filename)
    output_name = f"{video_info['day']:02d}-{video_info['lesson']}.md"
    output_path = os.path.join(OUTPUT_DIR, output_name)
    
    # Skip if already transcribed
    if os.path.exists(output_path):
        size = os.path.getsize(output_path)
        if size > 500:  # Not just a stub
            print(f"[{index+1}/{total}] SKIP (exists): {output_name}")
            return {"status": "skipped", "output": output_name, "file": filename}
    
    print(f"\n[{index+1}/{total}] Transcribing: {filename}")
    
    # Get duration
    duration_str, duration_secs = get_duration(filepath)
    file_size = os.path.getsize(filepath)
    file_size_mb = file_size / (1024*1024)
    print(f"  Size: {file_size_mb:.1f}MB | Duration: {duration_str}")
    
    # Extract audio first (much smaller upload)
    audio_path = f"/tmp/hb_audio_{index}.mp3"
    print(f"  Extracting audio...")
    if not extract_audio(filepath, audio_path):
        print(f"  WARNING: Audio extraction failed, using original video")
        audio_path = filepath
    else:
        audio_size = os.path.getsize(audio_path) / (1024*1024)
        print(f"  Audio extracted: {audio_size:.1f}MB")
    
    # Transcribe with AssemblyAI
    try:
        print(f"  Uploading to AssemblyAI...")
        config = aai.TranscriptionConfig(
            speaker_labels=True,
            speakers_expected=5,
            language_code="en",
        )
        transcriber = aai.Transcriber()
        transcript = transcriber.transcribe(audio_path, config=config)
        
        if transcript.status == aai.TranscriptStatus.error:
            print(f"  ERROR: {transcript.error}")
            return {"status": "error", "output": output_name, "file": filename, "error": transcript.error}
        
        # Format transcript as markdown
        text = transcript.text or ""
        word_count = len(text.split())
        
        md_content = f"""# {video_info['title']}

## Metadata
- **Source File:** `{filename}`
- **Module:** 14 Day Script Challenge
- **Day:** {video_info['day']}
- **Duration:** {duration_str}
- **Word Count:** {word_count:,}
- **Transcription Method:** AssemblyAI

---

## Transcript

"""
        # Add speaker-labeled utterances if available
        if transcript.utterances:
            for utt in transcript.utterances:
                start_min = int(utt.start // 60000)
                start_sec = int((utt.start % 60000) // 1000)
                md_content += f"**Speaker {utt.speaker}** [{start_min:02d}:{start_sec:02d}]: {utt.text}\n\n"
        else:
            md_content += text + "\n"
        
        # Write output
        with open(output_path, 'w') as f:
            f.write(md_content)
        
        print(f"  SUCCESS: {word_count:,} words → {output_name}")
        
        # Clean up audio
        if audio_path != filepath and os.path.exists(audio_path):
            os.remove(audio_path)
        
        return {
            "status": "success", 
            "output": output_name, 
            "file": filename,
            "word_count": word_count,
            "duration": duration_str
        }
        
    except Exception as e:
        print(f"  EXCEPTION: {str(e)}")
        return {"status": "error", "output": output_name, "file": filename, "error": str(e)}

def write_manifest(results):
    """Write the transcription manifest"""
    manifest = """# TRANSCRIPTION MANIFEST
## Harmon Brothers - 14 Day Script Challenge

### Summary
"""
    total = len(results)
    success = sum(1 for r in results if r["status"] == "success")
    skipped = sum(1 for r in results if r["status"] == "skipped")
    errors = sum(1 for r in results if r["status"] == "error")
    
    manifest += f"- **Total Videos:** {total}\n"
    manifest += f"- **Transcribed:** {success}\n"
    manifest += f"- **Skipped (existing):** {skipped}\n"
    manifest += f"- **Errors:** {errors}\n"
    manifest += f"- **Transcription Date:** {time.strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
    manifest += f"- **Method:** AssemblyAI (speaker diarization)\n\n"
    
    manifest += "### File Status\n\n"
    manifest += "| # | Source File | Output | Status | Words | Duration |\n"
    manifest += "|---|-----------|--------|--------|-------|----------|\n"
    
    for i, r in enumerate(results):
        status_emoji = {"success": "✅", "skipped": "⏭️", "error": "❌"}.get(r["status"], "❓")
        words = r.get("word_count", "-")
        dur = r.get("duration", "-")
        manifest += f"| {i+1} | {r['file'][:60]} | {r['output']} | {status_emoji} {r['status']} | {words} | {dur} |\n"
    
    if errors > 0:
        manifest += "\n### Errors\n\n"
        for r in results:
            if r["status"] == "error":
                manifest += f"- **{r['file']}**: {r.get('error', 'unknown')}\n"
    
    with open(MANIFEST_PATH, 'w') as f:
        f.write(manifest)
    print(f"\nManifest written to {MANIFEST_PATH}")

def main():
    """Main entry point"""
    # Handle resume from specific index
    start_idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print(f"=" * 60)
    print(f"HARMON BROTHERS - 14 DAY SCRIPT CHALLENGE TRANSCRIPTION")
    print(f"Videos: {len(VIDEOS)} | Starting from: #{start_idx + 1}")
    print(f"=" * 60)
    
    results = []
    
    # For videos before start_idx, mark as skipped
    for i in range(start_idx):
        results.append({"status": "skipped", "output": f"{VIDEOS[i]['day']:02d}-{VIDEOS[i]['lesson']}.md", "file": VIDEOS[i]["file"]})
    
    for i in range(start_idx, len(VIDEOS)):
        try:
            result = transcribe_video(VIDEOS[i], i, len(VIDEOS))
            results.append(result)
            
            # Write manifest after each video (checkpoint)
            write_manifest(results)
            
        except KeyboardInterrupt:
            print(f"\nInterrupted at video {i+1}. Run with argument {i} to resume.")
            break
        except Exception as e:
            print(f"FATAL ERROR on video {i+1}: {e}")
            results.append({"status": "error", "output": "", "file": VIDEOS[i]["file"], "error": str(e)})
    
    write_manifest(results)
    print(f"\n{'=' * 60}")
    print(f"COMPLETE. Check {MANIFEST_PATH}")

if __name__ == "__main__":
    main()
