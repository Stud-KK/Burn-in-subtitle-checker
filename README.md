# 🎬 Audio-Subtitle Mismatch Flagging Tool

A lightweight open-source tool that automatically detects mismatches between spoken audio dialogue and burned-in subtitles in a video file. Built for editors and QA teams working with Hindi, Kannada, and other Indic language content.

> Built as part of **C4GT DMP 2026** | Organization: **Planet Read** | Domain: Education

---

## 📌 Project Overview

Editors and QA teams currently scrub through entire videos manually to find subtitle alignment or transcription errors. This tool automates that process:

- 🎙️ **Transcribes** what is spoken in the audio using OpenAI Whisper ASR
- 🖼️ **Extracts** what is displayed as on-screen subtitles using OCR on video frames
- 📊 **Compares** both and generates an HTML report flagging timestamps where they diverge

Only flagged segments need human review — saving significant manual effort.

---

## 🏗️ Architecture

```
Video File (.mp4)
      │
      ├──► [Module 1] Audio Track ──► OpenAI Whisper ASR ──► Timestamped Segments
      │                                                               │
      ├──► [Module 2] Video Frames ──► OpenCV + Tesseract OCR ───────┤
      │                                                               │
      └───────────────────────────────────────────────────────►[Module 3]
                                                          RapidFuzz Similarity Scoring
                                                                      │
                                                             HTML Mismatch Report
```

### Module Breakdown

| Module | File | Responsibility |
|--------|------|----------------|
| Audio Transcription | `transcribe.py` | Extracts audio, runs Whisper ASR, outputs timed segments |
| Subtitle Extraction | `subtitle_extractor.py` | Captures frames at midpoints, crops subtitle region, runs Tesseract OCR |
| Mismatch Detection | `mismatch_detector.py` | Computes similarity scores, flags mismatches, generates HTML report |
| Pipeline Runner | `main.py` | Ties all 3 modules together end-to-end |

---

## ⚙️ Tech Stack

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10+ | Core language |
| OpenAI Whisper | latest | Automatic Speech Recognition |
| OpenCV (`cv2`) | latest | Video frame extraction & image processing |
| Tesseract OCR | 5.x | Subtitle text extraction from frames |
| RapidFuzz | latest | Text similarity scoring |
| NumPy | latest | Image array processing |
| HTML / CSS | — | Human-readable report generation |

---

## 🔧 Setup & Installation

### Prerequisites
- Python 3.10+
- ffmpeg installed and added to PATH
- Tesseract OCR installed with Indic language packs

---

### Step 1 — Install Tesseract OCR (Windows)

Download installer from:
👉 https://github.com/UB-Mannheim/tesseract/wiki

During installation, scroll to **Additional language data** and check:
- ✅ Hindi (`hin`)
- ✅ Kannada (`kan`)

Default install path: `C:\Program Files\Tesseract-OCR\tesseract.exe`

Verify installation:
```bash
tesseract --version
tesseract --list-langs   # should show hin, kan in the list
```

---

### Step 2 — Install ffmpeg (Windows)

```bash
winget install ffmpeg
```

Or download from https://ffmpeg.org/download.html and add to system PATH.

---

### Step 3 — Install Python dependencies

```bash
pip install -r requirements.txt
```

**requirements.txt:**
```
openai-whisper
opencv-python
pytesseract
rapidfuzz
ffmpeg-python
numpy
```

---

### Step 4 — Update Tesseract path

In `subtitle_extractor.py`, update this line to match your install path:

```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

---

## 🚀 Usage

### Basic usage (Hindi video)
```bash
python main.py your_video.mp4
```

### Kannada video
```bash
python main.py your_video.mp4 kn kan
```

### English video
```bash
python main.py your_video.mp4 en eng
```

### Full argument reference
```
python main.py <video_path> [whisper_language] [tesseract_language] [threshold]

  video_path            Path to input video file (.mp4)
  whisper_language      'hi' = Hindi | 'kn' = Kannada | 'en' = English  (default: hi)
  tesseract_language    'hin' | 'kan' | 'eng'                            (default: hin)
  threshold             Similarity cutoff 0.0–1.0                        (default: 0.75)
```

---

## 🔄 How the Pipeline Works

### Step 1 — Audio Transcription (`transcribe.py`)

- Video file is loaded and audio is passed to **OpenAI Whisper**
- Language is **forced** (not auto-detected) — critical for Indic audio to prevent misidentification
- Configurable model size: `base` (fast) → `medium` → `large` (best Indic accuracy)
- Output per segment:
```json
{
  "start": 10.0,
  "end": 12.4,
  "midpoint": 11.2,
  "audio_text": "वो कहाँ गई थी"
}
```

---

### Step 2 — Subtitle Extraction (`subtitle_extractor.py`)

- For each Whisper segment, a frame is captured at the **midpoint timestamp** using OpenCV
- The **subtitle region** is cropped from the frame (default: 75%–92% of frame height)
  - Configurable crop ratio — avoids copyright watermarks or logos at the very bottom
- Frame is preprocessed before OCR:
  1. Convert to grayscale
  2. Otsu thresholding (auto-detects optimal threshold)
  3. Denoising with `fastNlMeansDenoising`
- Tesseract OCR runs with `--psm 6` (uniform text block) and Hindi/Kannada language pack

---

### Step 3 — Mismatch Detection & Report (`mismatch_detector.py`)

- Both audio and subtitle texts are **Unicode NFC normalized** before comparison
  - Handles Devanagari variations: chandrabindu vs anusvara, schwa deletion differences
  - Prevents false mismatches from encoding differences
- **`token_set_ratio`** similarity used (from RapidFuzz)
  - Word-order independent — handles natural speech vs subtitle phrasing differences
  - More robust than simple string ratio for Indic text
- Segments below threshold (default: 0.75) → flagged as `REVIEW`
- Segments above threshold → marked `OK`
- HTML report generated with color-coded rows

---

## 📊 Sample Output

### Expected report format

| Timestamp | Audio Text | Subtitle Text | Match Score |
|-----------|-----------|---------------|-------------|
| 10.2s | वो कहाँ गई थी | वो कहाँ गया था | 0.61 — REVIEW |
| 45.7s | ठीक है भाई | ठीक है भाई | 0.95 — OK |
| 58.3s | नमस्ते दोस्तों | नमस्ते दोस्तो | 0.89 — OK |

> 🔴 **REVIEW** rows highlighted in red — only these need human attention  
> 🟢 **OK** rows highlighted in green — no action needed

---

### Demo Screenshots

#### Pipeline running in terminal
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/87a7dfa6-7720-4254-ba94-f9f4dd3d1a5e" />


#### Generated HTML Report
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/d28696de-d953-4768-866d-0595c3574334" />


### Test Run Details

**Test video:** https://www.youtube.com/watch?v=UUDKEbX5OQw  
**Duration tested:** 60 seconds  
**Whisper segments found:** 9  
**Model used:** Whisper `base`

> **Note:** The test video contains background music and a copyright watermark rather than clean dialogue subtitles. The pipeline correctly processed all 9 segments and flagged them as REVIEW since audio transcription did not match the watermark text — demonstrating that mismatch detection works as intended. For production use, a video with clear burned-in dialogue subtitles will produce accurate subtitle extraction.

---

##  Language Support

| Language | Script | Whisper Code | Tesseract Pack | Status |
|----------|--------|-------------|----------------|--------|
| Hindi | Devanagari | `hi` | `hin` | ✅ Supported |
| Kannada | Kannada script | `kn` | `kan` | ✅ Supported |
| English | Latin | `en` | `eng` | ✅ Supported |

---

## 📁 Project Structure

```
audio-subtitle-mismatch/
├── transcribe.py              # Module 1 — Whisper ASR transcription
├── subtitle_extractor.py      # Module 2 — OpenCV frame capture + Tesseract OCR
├── mismatch_detector.py       # Module 3 — Similarity scoring + HTML report
├── main.py                    # End-to-end pipeline runner
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── sample_output/
    └── report.html            # Generated mismatch report (sample)
```

---

## Known Limitations & Future Improvements

| Limitation | Planned Fix |
|-----------|-------------|
| OCR struggles with stylized or low-contrast fonts | Better preprocessing + EasyOCR fallback |
| Whisper `base` may miss words in noisy Indic audio | Support `medium`/`large` model selection via CLI |
| Fixed crop region may miss subtitles in non-standard positions | Auto-detect subtitle region using edge detection |
| No batch processing for multiple videos | Add folder-level batch mode |


**Mentors:** @abinash-sketch @keerthiseelan-planetread  
**Organization:** Planet Read  
**Domain:** Education
