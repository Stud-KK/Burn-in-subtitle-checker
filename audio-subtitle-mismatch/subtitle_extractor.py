import cv2
import pytesseract
import numpy as np
import os

# Windows path — update this to match your Tesseract install location
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
os.environ["TESSDATA_PREFIX"] = r"C:\Program Files\Tesseract-OCR\tessdata"

def crop_subtitle_region(frame: np.ndarray) -> np.ndarray:
    """
    Crop subtitle area only.
    Avoids bottom copyright/logo region.
    """
    if frame is None or frame.size == 0:
        raise ValueError("Invalid frame")

    h, w = frame.shape[:2]

    # Capture lower-middle subtitle area
    return frame[int(h * 0.75):int(h * 0.92), 0:w]

def preprocess_for_ocr(region: np.ndarray) -> np.ndarray:
    """
    Preprocesses subtitle region to improve OCR accuracy.
    Grayscale + thresholding helps with low-contrast burned-in text.
    """
    gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
    # Otsu thresholding automatically finds optimal threshold value
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    denoised = cv2.fastNlMeansDenoising(thresh, h=10)
    return denoised


def extract_subtitle_at_timestamp(
    video_path: str,
    timestamp_sec: float,
    language: str = "eng",          # Tesseract language code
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
    config = f"--psm 6 -l {language}"
    text = pytesseract.image_to_string(processed, config=config)
    
    return text.strip()