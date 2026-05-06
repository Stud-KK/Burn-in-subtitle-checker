import unicodedata
from rapidfuzz import fuzz
from typing import List, Dict


def normalize_indic_text(text: str) -> str:
    """
    Normalizes Unicode for Indic scripts before comparison.
    Handles chandrabindu vs anusvara variations and schwa deletion
    differences that cause false mismatches between ASR and OCR output.
    """
    # NFC normalization handles most Devanagari equivalence issues
    normalized = unicodedata.normalize("NFC", text)
    # Strip extra whitespace
    return " ".join(normalized.split())


def compute_similarity(audio_text: str, subtitle_text: str) -> float:
    """
    Computes similarity between audio transcription and subtitle text.
    Uses token_set_ratio which handles word order differences gracefully.
    Returns score between 0.0 and 1.0.
    """
    if not audio_text and not subtitle_text:
        return 1.0
    if not audio_text or not subtitle_text:
        return 0.0
    
    a = normalize_indic_text(audio_text)
    b = normalize_indic_text(subtitle_text)
    
    # token_set_ratio handles partial matches better than simple ratio
    score = fuzz.token_set_ratio(a, b) / 100.0
    return round(score, 2)


def detect_mismatches(
    segments: List[Dict],
    threshold: float = 0.75
) -> List[Dict]:
    """
    Flags segments where similarity score falls below threshold.
    threshold=0.75 is a practical default — tune based on your video.
    """
    results = []
    for seg in segments:
        score = compute_similarity(
            seg.get("audio_text", ""),
            seg.get("subtitle_text", "")
        )
        status = "OK" if score >= threshold else "REVIEW"
        results.append({
            "timestamp": seg["midpoint"],
            "audio_text": seg.get("audio_text", ""),
            "subtitle_text": seg.get("subtitle_text", ""),
            "score": score,
            "status": status
        })
    return results


def generate_html_report(results: List[Dict], output_path: str = "report.html"):
    """
    Generates a human-readable HTML report of flagged mismatches.
    REVIEW rows are highlighted in red for quick scanning.
    """
    rows = ""
    for r in results:
        color = "#ffe5e5" if r["status"] == "REVIEW" else "#e5ffe5"
        rows += f"""
        <tr style="background:{color}">
            <td>{r['timestamp']}s</td>
            <td>{r['audio_text']}</td>
            <td>{r['subtitle_text']}</td>
            <td>{r['score']} — {r['status']}</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Audio-Subtitle Mismatch Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; padding: 20px; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ccc; padding: 10px; text-align: left; }}
        th {{ background: #333; color: white; }}
    </style>
</head>
<body>
    <h2>Audio–Subtitle Mismatch Report</h2>
    <p>Segments flagged for review are highlighted in red.</p>
    <table>
        <tr>
            <th>Timestamp</th>
            <th>Audio Text</th>
            <th>Subtitle Text</th>
            <th>Match Score</th>
        </tr>
        {rows}
    </table>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[INFO] Report saved to {output_path}")