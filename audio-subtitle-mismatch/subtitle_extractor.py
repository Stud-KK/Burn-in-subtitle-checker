import cv2
import pytesseract
import numpy as np
import os

# Windows path — update this to match your Tesseract install location
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
os.environ["TESSDATA_PREFIX"] = r"C:\Program Files\Tesseract-OCR\tessdata"

def crop_subtitle_region(frame: np.ndarray) -> np.ndarray:
    """
    Crop bottom 20% of frame where burned-in subtitles sit.
    Based on BookBox AniBook video subtitle placement.
    """
    if frame is None or frame.size == 0:
        raise ValueError("Invalid frame")

    h, w = frame.shape[:2]
    return frame[int(h * 0.80):h, 0:w]  # bottom 20%
def preprocess_for_ocr(region: np.ndarray) -> np.ndarray:
    """
    Better preprocessing for movie subtitles.
    Keeps subtitle edges cleaner for OCR.
    """
    gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)

    # Upscale for better OCR readability
    gray = cv2.resize(gray, None, fx=2, fy=2)

    # Light blur only
    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    return gray
def extract_subtitle_at_timestamp(
    video_path: str,
    timestamp_sec: float,
    language: str = "hin",          # Tesseract language code
    crop_ratio: float = 0.15
) -> str:
    """
    Captures a frame at the given timestamp and extracts subtitle text via OCR.
    
    Args:
        video_path: Path to video file
        timestamp_sec: Timestamp in seconds (use segment midpoint)
        language: Tesseract language pack ('hin', 'kan', 'eng')
        crop_ratio: Fraction of frame height to crop from bottom
    
    Returns:
        Extracted subtitle text, or empty string if nothing found
    """
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {video_path}")
    
    # Seek to timestamp
    cap.set(cv2.CAP_PROP_POS_MSEC, timestamp_sec * 1000)
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print(f"[WARN] Could not read frame at {timestamp_sec}s")
        return ""
    
    subtitle_region = crop_subtitle_region(frame)
    processed = preprocess_for_ocr(subtitle_region)
    
    # PSM 6 = assume uniform block of text — works well for subtitles
    config = f'--oem 3 --psm 7 -l {language}'
    text = pytesseract.image_to_string(processed, config=config)
    
    return text.strip()