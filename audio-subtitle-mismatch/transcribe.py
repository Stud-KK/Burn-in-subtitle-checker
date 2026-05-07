import whisper
import json
import sys

def transcribe_audio(video_path: str, language: str = "hi") -> list[dict]:
    """
    Transcribes audio from a video file using OpenAI Whisper.
    Forces language detection to avoid misidentification with Indic audio.
    
    Args:
        video_path: Path to the input video file
        language: Language code ('hi' for Hindi, 'kn' for Kannada)
    
    Returns:
        List of segments with start, end, and text fields
    """
    print(f"[INFO] Loading Whisper model...")
    # Using 'medium' for better Indic language accuracy vs 'base'
    model = whisper.load_model("small")
    
    print(f"[INFO] Transcribing: {video_path}")
    result = model.transcribe(
        video_path,
        language=language,        # Force language — don't auto-detect
        task="transcribe",
        verbose=False
    )
    
    segments = []
    for seg in result["segments"]:
        segments.append({
            "start": round(seg["start"], 2),
            "end": round(seg["end"], 2),
            "midpoint": round((seg["start"] + seg["end"]) / 2, 2),
            "audio_text": seg["text"].strip()
        })
    
    print(f"[INFO] Found {len(segments)} segments")
    return segments


if __name__ == "__main__":
    video = sys.argv[1] if len(sys.argv) > 1 else "test_video.mp4"
    segments = transcribe_audio(video)
    print(json.dumps(segments, ensure_ascii=False, indent=2))