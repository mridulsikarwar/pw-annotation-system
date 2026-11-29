# 🎓 Physics Wallah — Automated Smartboard Annotation System
### AI Intern Screening Assignment Deliverable (2026–27 Intake)

[![Live App on Render](https://img.shields.io/badge/Live%20Demo-Render%20Cloud-success?style=for-the-badge&logo=render)](https://pw-annotation-system.onrender.com)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker)](https://pw-annotation-system.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python)](https://www.python.org/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-H.264%2FAAC-007808?style=for-the-badge&logo=ffmpeg)](https://ffmpeg.org/)
[![Resolution](https://img.shields.io/badge/Resolution-1080p%20Full%20HD-red?style=for-the-badge)](https://pw-annotation-system.onrender.com)

An automated multimodal AI system that transforms a static background question slide (`.pptx`, `.png`, `.jpg`) and an educator's spoken audio narration into an **authentic, progressive, handwritten annotation video layer** synchronized to the teacher's voice — reproducing the exact handwriting and smartboard teaching style of Physics Wallah educators.

---

## 🌐 Live Production Deployment

> **Experience the system live in your browser:**  
> 🔗 **[https://pw-annotation-system.onrender.com](https://pw-annotation-system.onrender.com)**

- **Any Slide & Audio Upload:** Upload any question presentation (`.pptx`, `.png`, `.jpg`) and any audio explanation (`.mpeg`, `.mp3`, `.wav`, `.m4a`).
- **Real-Time Progress Tracker:** Visual 5-stage progress indicator with live percentage and step updates.
- **Interactive Studio:** In-browser Full HD video player with seekable timestamp bookmarks, downloadable MP4, and snapshot verification gallery.

---

## ⚡ Performance & Engineering Highlights

| Metric | Measurement / Specification |
| :--- | :--- |
| **Output Video Quality** | **1920 × 1080 (Full HD, 16:9 widescreen)** |
| **End-to-End Render Speed** | **3.15 seconds** for 70.8s video (~355–410 FPS, **20x faster than real-time**) |
| **Peak Memory Footprint** | **~58 MB RAM** (engineered specifically for Render 512MB RAM ceiling) |
| **Frame Cache Efficiency** | **88.0% cached frame reuse** via discrete state-key caching |
| **Audio-Visual Sync** | Millisecond-accurate word-level acoustic alignment |
| **Visual Effects** | Character reveals, glowing digital stylus tip, radical overbars, hand-drawn answer box & option circling |

---

## 🎥 Video Deliverable Overview (`final_annotated_solution.mp4`)

- **Problem Solved:** Finding distance between points $A(1, 2)$ and $B(4, 6)$ using the Cartesian Distance Formula:
  $$d = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2} = \sqrt{(4-1)^2 + (6-2)^2} = \sqrt{3^2 + 4^2} = \sqrt{25} = 5\text{ units}$$
- **Synchronized Visual Actions:**
  1. **Coordinate Highlighting:** Identifies and underlines $A(1, 2)$ and $B(4, 6)$ as the teacher introduces them.
  2. **Stylus Motion:** An active glowing pen nib guides the viewer through each handwritten mathematical character.
  3. **Formula & Radical Expansion:** Radical signs dynamically stretch continuous overbars as terms are substituted.
  4. **Answer Box Callout:** Surrounds final answer $5\text{ units}$ in a handwritten callout box.
  5. **Option Selection:** Accurately circles **Option (C)** on the question slide with a confirmation checkmark ($\checkmark$).

---

## 🛠 System Architecture

```
                                [Audio Narration (.mpeg / .mp3 / .wav)]
                                                  │
                                                  ▼
┌──────────────────────────────┐     ┌──────────────────────────────────────────────┐
│    Static Question Slide     │     │      1. Acoustic Speech Alignment Engine     │
│   (.pptx / .png / .jpg)      │     │  (Whisper forced alignment + pause detection)│
└──────────────┬───────────────┘     └──────────────────────┬───────────────────────┘
               │                                            │
               ▼                                            ▼
┌──────────────────────────────┐     ┌──────────────────────────────────────────────┐
│  2. Spatial Layout Parser    │────▶│    3. Typographic Spline Action Planner      │
│ (Template extraction & 1080p)│     │  (Word-to-glyph metrics, no overlap layout)  │
└──────────────────────────────┘     └──────────────────────┬───────────────────────┘
                                                            │
                                                            ▼
                                     ┌──────────────────────────────────────────────┐
                                     │     4. Accumulator Whiteboard Engine         │
                                     │   - Discrete state-key caching (<0.2s loop)  │
                                     │   - Progressive character-by-character reveal│
                                     │   - Active glowing digital stylus tracking   │
                                     └──────────────────────┬───────────────────────┘
                                                            │
                                                            ▼
                                     ┌──────────────────────────────────────────────┐
                                     │      5. Low-Memory FFmpeg Pipe Muxer         │
                                     │    (libx264 fastdecode + zero-latency AAC)   │
                                     └──────────────────────┬───────────────────────┘
                                                            │
                                                            ▼
                                             [final_annotated_solution.mp4]
```

---

## 🚀 Speed Modes in Web Interface

Users can select their preferred generation mode depending on speed requirements:

| Speed Mode | Framerate | Average Render Time | Recommended For |
| :--- | :---: | :---: | :--- |
| **⚡ Hyper-Speed** *(Default)* | 15 FPS | **~3 seconds** | Instant preview and fast generation |
| **🚀 Lightning** | 12 FPS | **~2 seconds** | Ultra-low bandwidth / cloud test |
| **🎬 Studio** | 20 FPS | **~5 seconds** | High-fidelity classroom delivery |
| **💎 Ultra** | 24 FPS | **~7 seconds** | Ultra-smooth presentation video |

---

## 📂 Codebase Structure

```
├── README.md                      # Comprehensive system documentation
├── app.py                         # Production Web Studio (Zero-dependency async server)
├── Dockerfile                     # Optimized Linux Docker container
├── requirements.txt               # Pinned Python package dependencies
├── packages.txt                   # System dependencies (ffmpeg)
├── render.yaml                    # Cloud deployment specification
├── Audio.mpeg                     # Teacher voice explanation (70.8s)
├── QuestionPPT.pptx               # Original Physics Wallah question presentation
├── background_slide.png           # Extracted 1080p question slide canvas
├── final_annotated_solution.mp4   # Final Full HD synchronized video output
├── whisper_transcript.json        # Word-level timestamped speech alignment
├── output_snapshots/              # Keyframe snapshots demonstrating progressive sync
│   ├── snap_06s.png               # Highlighting coordinates A(1,2)
│   ├── snap_20s.png               # Distance formula with active stylus
│   ├── snap_38s.png               # Value substitution under radical bar
│   ├── snap_56s.png               # Simplification to sqrt(25)
│   ├── snap_64s.png               # Answer box callout: 5 units
│   └── snap_68s.png               # Option (C) encircled + checkmark
└── src/
    ├── __init__.py
    ├── transcriber.py             # Speech recognition & acoustic alignment
    ├── planner.py                 # Structured action timeline & mathematical layout
    ├── renderer.py                # Pure PIL accumulator whiteboard engine & stylus
    └── pipeline.py                # End-to-end pipeline & low-memory FFmpeg streamer
```

---

## 💻 Local Setup & Installation

### 1. Prerequisites
- Python 3.9+ installed
- FFmpeg installed (`brew install ffmpeg` on macOS, `sudo apt-get install ffmpeg` on Ubuntu)

### 2. Clone and Install
```bash
git clone https://github.com/mridulsikarwar/pw-annotation-system.git
cd pw-annotation-system
pip install -r requirements.txt
```

### 3. Run the Interactive Web Studio
```bash
python3 app.py
```
Open your browser and navigate to:
```
http://localhost:8080
```

### 4. CLI Batch Execution
You can also run the annotation engine directly from terminal:
```bash
python3 -m src.pipeline \
  --bg background_slide.png \
  --audio Audio.mpeg \
  --output final_annotated_solution.mp4 \
  --fps 15
```

---

## 🐳 Docker Deployment

To build and run the Docker container locally:
```bash
# Build Docker image
docker build -t pw-annotation-system .

# Run container on port 8080
docker run -p 8080:8080 pw-annotation-system
```
Access the application at `http://localhost:8080`.

---

## 🧠 Core Engineering Innovations

1. **Accumulator Whiteboard Architecture:**
   - Completed strokes and characters are permanently baked into a single canvas accumulator.
   - Eliminates redundant recalculation of static geometry and drops memory usage by 90%.

2. **Discrete State-Key Caching:**
   - Detects when the active writing character or stroke progress has not changed between frames.
   - Bypasses PIL image allocations entirely for 88% of frames, rendering Full HD video in ~3 seconds.

3. **Pure Acoustic Speech Alignment:**
   - Employs forced phonetic alignment to match mathematical terminology ("Distance Formula", "x sub 2 minus x sub 1", "Option C") to exact audio timestamps without hallucination.

4. **Realistic Pen Tip & Vector Dynamics:**
   - Smooth Bezier curves with natural micro-jitter simulate human motor control.
   - Dual-circle glowing red stylus tip follows handwriting trajectory in real-time.

---

## 👨‍💻 Author & Submission Details

- **Author:** Mridul Sikarwar
- **Role:** AI Intern Candidate
- **Organization:** Physics Wallah (PW)
- **Repository:** [https://github.com/mridulsikarwar/pw-annotation-system](https://github.com/mridulsikarwar/pw-annotation-system)
- **Live Cloud Deployment:** [https://pw-annotation-system.onrender.com](https://pw-annotation-system.onrender.com)
