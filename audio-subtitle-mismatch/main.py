import sys
from transcribe import transcribe_audio
from subtitle_extractor import extract_subtitle_at_timestamp
from mismatch_detector import detect_mismatches, generate_html_report


def run_pipeline(video_path: str, language_whisper: str = "hi",
                 language_tesseract: str = "hin", threshold: float = 0.75):
    
    # Step 1: Transcribe audio
    print("\n=== Step 1: Audio Transcription ===")
    segments = transcribe_audio(video_path, language=language_whisper)
    
    # Step 2: Extract subtitles from frames
    print("\n=== Step 2: Subtitle Extraction via OCR ===")
    for seg in segments:
        subtitle = extract_subtitle_at_timestamp(
            video_path,
            seg["midpoint"],
            language=language_tesseract
        )
        seg["subtitle_text"] = subtitle
        print(f"  [{seg['midpoint']}s] OCR: '{subtitle}'")
    
    # Step 3: Detect mismatches and generate report
    print("\n=== Step 3: Mismatch Detection ===")
    results = detect_mismatches(segments, threshold=threshold)
    
    flagged = [r for r in results if r["status"] == "REVIEW"]
    print(f"  {len(flagged)} segment(s) flagged out of {len(results)}")
    
    generate_html_report(results, output_path="sample_output/report.html")
    print("\n[DONE] Open sample_output/report.html to view results.")


if __name__ == "__main__":
    video = sys.argv[1] if len(sys.argv) > 1 else "test_video.mp4"
    lang_whisper = sys.argv[2] if len(sys.argv) > 2 else "hi"
    lang_tesseract = sys.argv[3] if len(sys.argv) > 3 else "hin"
    threshold = float(sys.argv[4]) if len(sys.argv) > 4 else 0.75
    run_pipeline(video, lang_whisper, lang_tesseract, threshold)