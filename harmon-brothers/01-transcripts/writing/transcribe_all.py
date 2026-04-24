#!/usr/bin/env python3
"""
Batch transcribe all 49 Harmon Brothers Writing course videos using AssemblyAI.
Handles rate limits with retries and saves transcripts as markdown files.
"""

import os
import sys
import time
import re
import assemblyai as aai

# Config
SOURCE_DIR = "/home/wassef/courses/harmon-brothers/02-MAKE YOUR ADS FUNNY - 1 - WRITING/"
OUTPUT_DIR = "/home/wassef/courses/harmon-brothers/01-transcripts/writing/"
aai.settings.api_key = os.environ.get("ASSEMBLYAI_API_KEY")

# All files to transcribe with their output names
FILES = [
    # Teaching Lessons (31)
    ("01-Comedy - Welcome from Harmon Brothers on Vimeo.mp4", "writing-01-welcome.md"),
    ("03-Comedy - Course Introduction from Harmon Brothers on Vimeo.mp4", "writing-03-course-introduction.md"),
    ("04-Comedy - What This Course Is & Is Not from Harmon Brothers on Vimeo.mp4", "writing-04-what-this-course-is-and-is-not.md"),
    ("05-Comedy - Can You Learn To Be Funny- from Harmon Brothers on Vimeo.mp4", "writing-05-can-you-learn-to-be-funny.md"),
    ("06-Comedy - General Comedy Principles from Harmon Brothers on Vimeo.mp4", "writing-06-general-comedy-principles.md"),
    ("07-Comedy - Writing For Comedy from Harmon Brothers on Vimeo.mp4", "writing-07-writing-for-comedy.md"),
    ("08-Comedy - Predictable Jokes Are Not Funny from Harmon Brothers on Vimeo.mp4", "writing-08-predictable-jokes-are-not-funny.md"),
    ("09-Comedy - Unclear Jokes Are Not Funny from Harmon Brothers on Vimeo.mp4", "writing-09-unclear-jokes-are-not-funny.md"),
    ("10-Comedy - Jokes That Try Too Hard Are Not Funny from Harmon Brothers on Vimeo.mp4", "writing-10-jokes-that-try-too-hard-are-not-funny.md"),
    ("11-Comedy - Bad Rhythm Is Not Funny from Harmon Brothers on Vimeo.mp4", "writing-11-bad-rhythm-is-not-funny.md"),
    ("12-Comedy - Be Ready When Inspiration Strikes from Harmon Brothers on Vimeo.mp4", "writing-12-be-ready-when-inspiration-strikes.md"),
    ("13-Comedy - Write Consistently from Harmon Brothers on Vimeo.mp4", "writing-13-write-consistently.md"),
    ("14-Comedy - Collaborate With Other People from Harmon Brothers on Vimeo.mp4", "writing-14-collaborate-with-other-people.md"),
    ("15-Comedy - Test from Harmon Brothers on Vimeo.mp4", "writing-15-test.md"),
    ("16-Comedy - Refine Endlessly from Harmon Brothers on Vimeo.mp4", "writing-16-refine-endlessly.md"),
    ("17-Comedy - Experiment from Harmon Brothers on Vimeo.mp4", "writing-17-experiment.md"),
    ("18-Comedy - Juxtaposition In Writing from Harmon Brothers on Vimeo.mp4", "writing-18-juxtaposition-in-writing.md"),
    ("19-Comedy - The Comparison Joke from Harmon Brothers on Vimeo.mp4", "writing-19-the-comparison-joke.md"),
    ("20-Comedy - The Runner Joke from Harmon Brothers on Vimeo.mp4", "writing-20-the-runner-joke.md"),
    ("21-Comedy - The Whipping Boy Joke from Harmon Brothers on Vimeo.mp4", "writing-21-the-whipping-boy-joke.md"),
    ("22-Comedy - Straight Character and Foil from Harmon Brothers on Vimeo.mp4", "writing-22-straight-character-and-foil.md"),
    ("23-Comedy - Satire from Harmon Brothers on Vimeo.mp4", "writing-23-satire.md"),
    ("24-Comedy - Parody from Harmon Brothers on Vimeo.mp4", "writing-24-parody.md"),
    ("25-Comedy - Pun Jokes from Harmon Brothers on Vimeo.mp4", "writing-25-pun-jokes.md"),
    ("26-Comedy - Alliteration from Harmon Brothers on Vimeo.mp4", "writing-26-alliteration.md"),
    ("27-Comedy - Shock Joke from Harmon Brothers on Vimeo.mp4", "writing-27-shock-joke.md"),
    ("28-Comedy - 1-2 Punch Joke from Harmon Brothers on Vimeo.mp4", "writing-28-1-2-punch-joke.md"),
    ("29-Comedy - The Way Too Specific Joke from Harmon Brothers on Vimeo.mp4", "writing-29-the-way-too-specific-joke.md"),
    ("30-Comedy - The Broken List Joke from Harmon Brothers on Vimeo.mp4", "writing-30-the-broken-list-joke.md"),
    ("31-Comedy - Conclusion from Harmon Brothers on Vimeo.mp4", "writing-31-conclusion.md"),
    # Example Ad Breakdowns (18) - note 02.01 has trailing space in name
    ("02.01-Harmon Brothers University - .mp4", "example-01-harmon-brothers-university.md"),
    ("02.02-Girls Don't Poop - PooPourri.com.mp4", "example-02-girls-dont-poop-poopourri.md"),
    ("02.03-This Unicorn Changed the Way I Poop - #SquattyPotty.mp4", "example-03-squatty-potty-unicorn.md"),
    ("02.04-Slay Your Poo-Stink with the Golden Fart of a Mystic Unicorn.mkv", "example-04-poopourri-golden-fart-unicorn.md"),
    ("02.05-Discover the Most Pleasurable Way to Poop..mp4", "example-05-discover-pleasurable-poop.md"),
    ("02.06-How to Use a Raw Egg to Determine if Your Mattress is Awful - Purple Mattress.mp4", "example-06-purple-mattress-raw-egg.md"),
    ("02.07-Redneck Drives a Duct Taped Car Off a Cliff!.mp4", "example-07-fiber-fix-redneck-duct-tape.md"),
    ("02.08-Create Photo Books from Your Phone.mp4", "example-08-chatbooks-photo-books.md"),
    ("02.09-If you're a good parent or want to pretend to be one, you need this app! \U0001f602.mp4", "example-09-good-parent-app.md"),
    ("02.10-Camp Chef Woodwind- The Secret Weapon of BBQ Perfection.mp4", "example-10-camp-chef-woodwind-bbq.md"),
    ("02.11-You'll Never Use Soap To Clean Your Carpets Again.mp4", "example-11-zerorez-no-soap-carpets.md"),
    ("02.12-With Zerorez, Your Carpets ACTUALLY ARE Cleaner....mp4", "example-12-zerorez-actually-cleaner.md"),
    ("02.13-This Gold Digger Got Rich Painting Nude Squirrels \U0001f43fClickFunnels Ad.mp4", "example-13-clickfunnels-gold-digger.md"),
    ("02.14-ClickFunnels VS Your Website - What Happens Next Changed Everything.mp4", "example-14-clickfunnels-vs-website.md"),
    ("02.15-This Video Changed the Way I Feel About Robots Taking Over The World.mp4", "example-15-lume-robots.md"),
    ("02.16-See How a Device Called BedJet is Helping Couples Fight Less, Rest More, and Enjoy Bedtime Again..mp4", "example-16-bedjet-couples.md"),
    ("02.17-Unfold Magic With Tomo The Tiger.mp4", "example-17-tomo-tiger.md"),
    ("02.18-Wild Adventures With Pimm & Kali.mp4", "example-18-pimm-kali.md"),
    ("02.19-Lumē - Live Elegantly- Deodorant Musical.mp4", "example-19-lume-deodorant-musical.md"),
]

# Note: file 02.16 has a longer name on disk
# Let's verify existence first

def find_file(filename):
    """Find file, handling slight name variations."""
    full_path = os.path.join(SOURCE_DIR, filename)
    if os.path.exists(full_path):
        return full_path
    # Try partial match
    base = filename[:20]
    for f in os.listdir(SOURCE_DIR):
        if f.startswith(base):
            return os.path.join(SOURCE_DIR, f)
    return None

def transcribe_file(source_path, output_name, index, total):
    """Transcribe a single file using AssemblyAI."""
    output_path = os.path.join(OUTPUT_DIR, output_name)
    
    # Skip if already transcribed
    if os.path.exists(output_path) and os.path.getsize(output_path) > 100:
        print(f"[{index}/{total}] SKIP (exists): {output_name}")
        return True
    
    print(f"[{index}/{total}] Transcribing: {os.path.basename(source_path)}")
    print(f"  -> {output_name}")
    
    config = aai.TranscriptionConfig(
        speech_model=aai.SpeechModel.best,
        speaker_labels=True,
        language_code="en",
    )
    
    transcriber = aai.Transcriber(config=config)
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            transcript = transcriber.transcribe(source_path)
            
            if transcript.status == aai.TranscriptStatus.error:
                print(f"  ERROR: {transcript.error}")
                if attempt < max_retries - 1:
                    wait = 30 * (attempt + 1)
                    print(f"  Retrying in {wait}s...")
                    time.sleep(wait)
                    continue
                return False
            
            # Build markdown output
            source_basename = os.path.basename(source_path)
            md_lines = [
                f"# {output_name.replace('.md', '').replace('-', ' ').title()}",
                f"",
                f"**Source:** `{source_basename}`",
                f"**Duration:** {transcript.audio_duration}s",
                f"",
                f"---",
                f"",
                f"## Full Transcript",
                f"",
            ]
            
            # Add speaker-labeled transcript if available
            if transcript.utterances:
                for utt in transcript.utterances:
                    start_min = int(utt.start // 60000)
                    start_sec = int((utt.start % 60000) // 1000)
                    md_lines.append(f"**Speaker {utt.speaker}** [{start_min}:{start_sec:02d}]: {utt.text}")
                    md_lines.append("")
            else:
                # Fall back to plain text
                md_lines.append(transcript.text or "(No text detected)")
                md_lines.append("")
            
            # Write file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(md_lines))
            
            print(f"  OK ({transcript.audio_duration}s audio)")
            return True
            
        except Exception as e:
            print(f"  Exception: {e}")
            if attempt < max_retries - 1:
                wait = 30 * (attempt + 1)
                print(f"  Retrying in {wait}s...")
                time.sleep(wait)
            else:
                return False
    
    return False

def main():
    print(f"=== Harmon Brothers Writing Course Transcription ===")
    print(f"Total files: {len(FILES)}")
    print(f"Source: {SOURCE_DIR}")
    print(f"Output: {OUTPUT_DIR}")
    print()
    
    # Verify all files exist first
    missing = []
    for filename, output_name in FILES:
        path = find_file(filename)
        if not path:
            missing.append(filename)
    
    if missing:
        print(f"WARNING: {len(missing)} files not found:")
        for m in missing:
            print(f"  - {m}")
        print()
    
    # Transcribe all
    results = {"success": [], "failed": [], "skipped": []}
    
    for i, (filename, output_name) in enumerate(FILES, 1):
        source_path = find_file(filename)
        if not source_path:
            print(f"[{i}/{len(FILES)}] MISSING: {filename}")
            results["failed"].append(filename)
            continue
        
        output_path = os.path.join(OUTPUT_DIR, output_name)
        if os.path.exists(output_path) and os.path.getsize(output_path) > 100:
            print(f"[{i}/{len(FILES)}] SKIP (exists): {output_name}")
            results["skipped"].append(output_name)
            continue
        
        success = transcribe_file(source_path, output_name, i, len(FILES))
        if success:
            results["success"].append(output_name)
        else:
            results["failed"].append(filename)
        
        # Small delay between uploads to avoid rate limits
        if i < len(FILES):
            time.sleep(2)
    
    # Summary
    print()
    print("=== SUMMARY ===")
    print(f"Success: {len(results['success'])}")
    print(f"Skipped (already done): {len(results['skipped'])}")
    print(f"Failed: {len(results['failed'])}")
    
    if results["failed"]:
        print("\nFailed files:")
        for f in results["failed"]:
            print(f"  - {f}")
    
    # Write manifest
    manifest_path = os.path.join(OUTPUT_DIR, "TRANSCRIPTION-MANIFEST.md")
    with open(manifest_path, 'w') as f:
        f.write("# Transcription Manifest — Writing Course\n\n")
        f.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S UTC')}\n")
        f.write(f"**Method:** AssemblyAI (best model)\n")
        f.write(f"**Total Videos:** {len(FILES)}\n")
        f.write(f"**Transcribed:** {len(results['success']) + len(results['skipped'])}\n")
        f.write(f"**Failed:** {len(results['failed'])}\n\n")
        
        f.write("## Teaching Lessons\n\n")
        f.write("| # | File | Status |\n|---|------|--------|\n")
        for filename, output_name in FILES:
            if not output_name.startswith("example-"):
                status = "✅" if output_name in results['success'] or output_name in results['skipped'] else "❌"
                f.write(f"| {output_name.split('-')[1]} | {output_name} | {status} |\n")
        
        f.write("\n## Example Ads\n\n")
        f.write("| # | File | Status |\n|---|------|--------|\n")
        for filename, output_name in FILES:
            if output_name.startswith("example-"):
                status = "✅" if output_name in results['success'] or output_name in results['skipped'] else "❌"
                f.write(f"| {output_name.split('-')[1]} | {output_name} | {status} |\n")
        
        if results["failed"]:
            f.write("\n## Failed\n\n")
            for fail in results["failed"]:
                f.write(f"- {fail}\n")
    
    print(f"\nManifest written to: {manifest_path}")
    return len(results["failed"]) == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
