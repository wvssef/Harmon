#!/usr/bin/env python3
"""
Batch transcribe all Filming + Editing videos using AssemblyAI.
Processes videos concurrently for speed.
"""

import assemblyai as aai
import os
import re
import time
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

aai.settings.api_key = os.environ.get("ASSEMBLYAI_API_KEY")

OUTPUT_DIR = "/home/wassef/courses/harmon-brothers/01-transcripts/filming-editing"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Define all videos
FILMING_DIR = "/home/wassef/courses/harmon-brothers/03-MAKE YOUR ADS FUNNY - 2 - FILMING/"
EDITING_DIR = "/home/wassef/courses/harmon-brothers/04-MAKE YOUR ADS FUNNY - 3 - EDITING/"

def get_topic_slug(filename, prefix_to_remove):
    """Extract topic from filename and create slug."""
    # Remove number prefix and 'Comedy - ' prefix
    name = filename.replace('.mp4', '')
    # Remove the " from Harmon Brothers on Vimeo" suffix
    name = re.sub(r'\s+from Harmon Brothers on Vimeo$', '', name)
    # Remove leading number
    name = re.sub(r'^\d+-Comedy\s*-\s*', '', name)
    # Create slug
    slug = name.lower().strip()
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return slug

def transcribe_video(video_path, output_path, label):
    """Transcribe a single video using AssemblyAI."""
    if os.path.exists(output_path):
        # Check if file has content
        with open(output_path, 'r') as f:
            content = f.read()
        if len(content) > 100:
            print(f"  SKIP (exists): {label}")
            return True, label, "already exists"
    
    try:
        print(f"  UPLOADING: {label}")
        config = aai.TranscriptionConfig(
            speech_model=aai.SpeechModel.best,
            speaker_labels=True,
        )
        transcriber = aai.Transcriber()
        transcript = transcriber.transcribe(video_path, config=config)
        
        if transcript.status == aai.TranscriptStatus.error:
            print(f"  ERROR: {label} - {transcript.error}")
            return False, label, transcript.error
        
        # Build markdown output
        md_lines = []
        md_lines.append(f"# {label}")
        md_lines.append(f"")
        md_lines.append(f"**Source:** `{os.path.basename(video_path)}`")
        md_lines.append(f"")
        md_lines.append(f"---")
        md_lines.append(f"")
        
        # Full text
        md_lines.append(f"## Full Transcript")
        md_lines.append(f"")
        md_lines.append(transcript.text)
        md_lines.append(f"")
        
        # Speaker-labeled version if available
        if transcript.utterances:
            md_lines.append(f"## Speaker-Labeled Transcript")
            md_lines.append(f"")
            for utterance in transcript.utterances:
                md_lines.append(f"**Speaker {utterance.speaker}:** {utterance.text}")
                md_lines.append(f"")
        
        with open(output_path, 'w') as f:
            f.write('\n'.join(md_lines))
        
        word_count = len(transcript.text.split()) if transcript.text else 0
        print(f"  DONE: {label} ({word_count} words)")
        return True, label, f"{word_count} words"
    
    except Exception as e:
        print(f"  EXCEPTION: {label} - {str(e)}")
        return False, label, str(e)

def build_job_list():
    """Build list of all transcription jobs."""
    jobs = []
    
    # Filming videos
    filming_files = sorted([f for f in os.listdir(FILMING_DIR) if f.endswith('.mp4')])
    for f in filming_files:
        num = f[:2]
        topic = get_topic_slug(f, 'Comedy - ')
        output_name = f"filming-{num}-{topic}.md"
        label = f"Filming {num}: {topic}"
        jobs.append({
            'video_path': os.path.join(FILMING_DIR, f),
            'output_path': os.path.join(OUTPUT_DIR, output_name),
            'label': label,
            'section': 'filming',
            'num': num,
            'topic': topic,
            'original_file': f
        })
    
    # Editing videos
    editing_files = sorted([f for f in os.listdir(EDITING_DIR) if f.endswith('.mp4')])
    for f in editing_files:
        num = f[:2]
        topic = get_topic_slug(f, 'Comedy - ')
        output_name = f"editing-{num}-{topic}.md"
        label = f"Editing {num}: {topic}"
        jobs.append({
            'video_path': os.path.join(EDITING_DIR, f),
            'output_path': os.path.join(OUTPUT_DIR, output_name),
            'label': label,
            'section': 'editing',
            'num': num,
            'topic': topic,
            'original_file': f
        })
    
    return jobs

def main():
    jobs = build_job_list()
    print(f"Total jobs: {len(jobs)}")
    print(f"Output dir: {OUTPUT_DIR}")
    print()
    
    results = []
    successes = 0
    failures = 0
    
    # Process 5 at a time (AssemblyAI handles concurrency well)
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {}
        for job in jobs:
            future = executor.submit(
                transcribe_video,
                job['video_path'],
                job['output_path'],
                job['label']
            )
            futures[future] = job
        
        for future in as_completed(futures):
            job = futures[future]
            success, label, detail = future.result()
            results.append({
                'job': job,
                'success': success,
                'detail': detail
            })
            if success:
                successes += 1
            else:
                failures += 1
    
    print(f"\n{'='*60}")
    print(f"COMPLETE: {successes} succeeded, {failures} failed out of {len(jobs)}")
    
    if failures > 0:
        print("\nFAILED:")
        for r in results:
            if not r['success']:
                print(f"  - {r['job']['label']}: {r['detail']}")
    
    # Save results summary
    summary_path = os.path.join(OUTPUT_DIR, "transcription-results.json")
    with open(summary_path, 'w') as f:
        json.dump({
            'total': len(jobs),
            'successes': successes,
            'failures': failures,
            'results': [{
                'label': r['job']['label'],
                'output': r['job']['output_path'],
                'success': r['success'],
                'detail': r['detail'],
                'original_file': r['job']['original_file']
            } for r in sorted(results, key=lambda x: x['job']['label'])]
        }, f, indent=2)
    
    return failures == 0

if __name__ == "__main__":
    start = time.time()
    success = main()
    elapsed = time.time() - start
    print(f"\nTotal time: {elapsed:.1f}s ({elapsed/60:.1f}m)")
    exit(0 if success else 1)
