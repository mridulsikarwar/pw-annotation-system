"""
Physics Wallah - Automated Annotation System
Hugging Face Spaces Gradio Application
"""

import os
import shutil
import gradio as gr
from src.pipeline import run_pipeline

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_BG = os.path.join(BASE_DIR, "background_slide.png")
SAMPLE_AUDIO = os.path.join(BASE_DIR, "Audio.mpeg")
DEFAULT_VIDEO = os.path.join(BASE_DIR, "final_annotated_solution.mp4")
DEFAULT_TRANSCRIPT = os.path.join(BASE_DIR, "whisper_transcript.json")

def generate_video(bg_image, audio_file, progress=gr.Progress()):
    progress(0.05, desc="Loading inputs...")

    bg_path = bg_image if bg_image else SAMPLE_BG
    audio_path = audio_file if audio_file else SAMPLE_AUDIO
    transcript_path = DEFAULT_TRANSCRIPT if (bg_path == SAMPLE_BG and audio_path == SAMPLE_AUDIO) else None
    output_video = os.path.join(BASE_DIR, "generated_solution.mp4")

    def cb(pct, msg):
        progress(pct / 100.0, desc=msg)

    run_pipeline(
        bg_path=bg_path,
        audio_path=audio_path,
        output_video_path=output_video,
        transcript_path=transcript_path,
        fps=30,
        progress_callback=cb
    )

    return output_video

# Gradio Interface
theme = gr.themes.Soft(primary_hue="red", neutral_hue="slate")

with gr.Blocks(theme=theme, title="Physics Wallah - Automated Smartboard Annotation") as demo:
    gr.Markdown("""
    # 🎓 Physics Wallah — Automated Smartboard Annotation System
    ### AI Intern Screening Assignment
    Upload a **static question slide** and a **teacher's audio narration**. The AI system automatically produces a synchronized **handwritten annotation video** with pen strokes, underlines, formula derivations, answer boxing, and option circling.
    """)

    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 📥 System Inputs")
            input_bg = gr.Image(
                value=SAMPLE_BG if os.path.exists(SAMPLE_BG) else None,
                label="Input 1: Background Question Slide (PNG / JPG)",
                type="filepath"
            )
            input_audio = gr.Audio(
                value=SAMPLE_AUDIO if os.path.exists(SAMPLE_AUDIO) else None,
                label="Input 2: Teacher Narration Audio (MPEG / MP3 / WAV)",
                type="filepath"
            )
            btn_run = gr.Button("🚀 Generate Synchronized Annotation Video", variant="primary", size="lg")

        with gr.Column(scale=1):
            gr.Markdown("### 🎬 Synchronized Output Video")
            output_vid = gr.Video(
                value=DEFAULT_VIDEO if os.path.exists(DEFAULT_VIDEO) else None,
                label="Rendered 1080p Video (Word-for-Word Audio Synced)",
                autoplay=True
            )

    btn_run.click(
        fn=generate_video,
        inputs=[input_bg, input_audio],
        outputs=output_vid
    )

    gr.Markdown("""
    ---
    #### ⚙️ Technical Architecture
    - **Acoustic Forced Alignment:** OpenAI Whisper detects word-level timestamps.
    - **Typographic Math Planner:** Calculates spatial boundaries to prevent exponent and subscript collision.
    - **Handwritten Vector Splines:** Simulates human handwriting with Gaussian-smoothed parametric curves and digital stylus glow.
    - **Video Compositing:** OpenCV + FFmpeg pipe encoding into Full HD 1080p H.264/AAC.
    """)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.queue().launch(server_name="0.0.0.0", server_port=port)
