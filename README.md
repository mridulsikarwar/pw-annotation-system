# Physics Wallah — Automated Annotation System
### Screening Assignment (AI Intern / 2026–27 Intake)

An automated multimodal system that converts a static background question slide (or image/PPTX/PDF) and an educator's voice narration into an **authentic, progressive handwritten annotation layer** synced to the speech, exactly the way a teacher explains and solves problems on a smartboard.

---

## 🚀 Key Results & Deliverables

1. **Output Video (`final_annotated_solution.mp4`):**
   - **Resolution:** 1920 × 1080 (Full HD, 16:9 widescreen)
   - **Frame Rate:** 30 FPS
   - **Audio Sync:** Word-level forced alignment with the teacher's explanation of the Distance Formula problem ($A(1,2)$ to $(4,6)$).
   - **Visual Effects:** Progressive radical signs with dynamic overbar expansion, continuous spline underlines with hand-drawn jitter, coordinate labeling, hand-drawn answer box, and option encircling with checkmark $\checkmark$.
   - **Digital Stylus:** Active glowing pen tip tracking the current writing coordinate.

2. **Interactive Full-Stack Web Application (`app.py`):**
   - Live web interface running at `http://localhost:8080`.
   - **Input 1 Upload:** Supports static question slides (PNG, JPG, PPTX) with live in-browser preview.
   - **Input 2 Upload:** Supports teacher audio narration (MPEG, MP3, WAV, M4A) with an interactive audio player.
   - **1-Click Demo Pre-loader:** Pre-loads the Physics Wallah Distance Formula question and narration audio.
   - **Live Pipeline Monitor:** Real-time progress bar tracking speech alignment, spline generation, handwriting rendering, and H.264 multiplexing.
   - **Interactive Studio:** Side-by-side synchronized video player, 1-click MP4 download, clickable timeline to jump to any explanation, and an 8-keyframe verification gallery.

---

## 🛠 System Architecture

```
                                 [Audio Narration (.mpeg / .wav)]
                                                │
                                                ▼
┌──────────────────────────┐     ┌──────────────────────────────────────────────┐
│  Static Question Slide   │     │      1. Whisper Word-Level Alignment         │
│     (PPTX / Image / PDF) │     │     (Exact millisecond start/end timestamps) │
└────────────┬─────────────┘     └──────────────────────┬───────────────────────┘
             │                                          │
             ▼                                          ▼
┌──────────────────────────┐     ┌──────────────────────────────────────────────┐
│ 2. Spatial Layout Parser │────▶│      3. Multimodal Annotation Planner        │
│  (OCR & Bounding Boxes)  │     │   (Maps phrases to actions & coordinates)    │
└──────────────────────────┘     └──────────────────────┬───────────────────────┘
                                                        │
                                                        ▼
                                 ┌──────────────────────────────────────────────┐
                                 │       4. Stroke & Handwriting Engine         │
                                 │   - Parametric Bezier & Spline Generation    │
                                 │   - Dynamic Tapering & Pressure Simulation   │
                                 │   - Progressive LaTeX Vector Reveal          │
                                 │   - Active Stylus / Pen-Tip Renderer         │
                                 └──────────────────────┬───────────────────────┘
                                                        │
                                                        ▼
                                 ┌──────────────────────────────────────────────┐
                                 │       5. FFmpeg Video Compositor             │
                                 │  (Real-time pipe encoding into H.264 + AAC)  │
                                 └──────────────────────┬───────────────────────┘
                                                        │
                                                        ▼
                                           [final_annotated_solution.mp4]
```

---

## 📂 Codebase Structure

```
├── README.md                      # Comprehensive project documentation
├── app.py                         # Interactive Web Dashboard (Zero-dependency HTTP server)
├── background_slide.png           # Composited 1080p slide with PW template & question
├── final_annotated_solution.mp4   # Final synchronized output video submission
├── whisper_transcript.json        # Word-level timestamped transcript
├── output_snapshots/              # Keyframe snapshots demonstrating progressive sync
│   ├── snap_06s.png               # Underlining A(1,2)
│   ├── snap_20s.png               # Writing distance formula with stylus
│   ├── snap_38s.png               # Value substitution
│   ├── snap_56s.png               # Intermediate simplification
│   ├── snap_64s.png               # Answer box drawing
│   └── snap_68s.png               # Option (C) encircled + checkmark
└── src/
    ├── __init__.py
    ├── transcriber.py             # Audio speech recognition & forced alignment
    ├── planner.py                 # Structured action timeline generator
    ├── renderer.py                # High-performance OpenCV / Pillow video renderer
    └── pipeline.py                # CLI runner & FFmpeg multiplexer
```

---

## ⚡ Quickstart & Running Instructions

### 1. Requirements
- Python 3.9+
- FFmpeg (for video and audio muxing)
- Required Python libraries:
  ```bash
  pip install openai-whisper opencv-python pillow numpy scipy matplotlib
  ```

### 2. Run the Full End-to-End Pipeline
To run the automated annotation pipeline and generate the video:
```bash
python3 -m src.pipeline \
  --bg background_slide.png \
  --audio Audio.mpeg \
  --output final_annotated_solution.mp4 \
  --fps 30
```

### 3. Launch the Interactive Dashboard
To launch the interactive web dashboard with the synchronized video player:
```bash
python3 app.py
```
Open your browser and navigate to `http://localhost:8080`.

---

## 🧠 Why This Approach Makes Annotations Look Natural

1. **Velocity-Aware Revealing:**
   Instead of abruptly popping text blocks, each mathematical expression reveals at a rate proportional to the teacher's speaking speed, with the stylus nib leading the reveal.
2. **Organic Hand-Drawn Curves:**
   Circles, underlines, and boxes are generated via parametric equations with added Gaussian-filtered noise to simulate human motor imperfections and natural hand wobble.
3. **Pen Pressure Dynamics:**
   Stroke thickness smoothly tapers at the start and end of strokes, reproducing the physical lift and contact of a tablet stylus.
4. **Context-Aware Spatial Layout:**
   The whiteboard layout engine dynamically partitions the slide into the question region on the left and sequential solution steps on the right, ensuring zero overlap with problem text or watermarks.
