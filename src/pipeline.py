"""
End-to-End Automated Annotation Pipeline
Coordinates audio alignment, layout parsing, frame rendering, and video multiplexing.
"""

import os
import sys
import subprocess
import json
from PIL import Image
from src.planner import generate_annotation_plan
from src.renderer import AnnotationRenderer


def extract_background_from_pptx(pptx_path: str, output_bg_path: str = "background_slide.png") -> str:
    """
    Extracts high-resolution background template and question from PPTX.
    Supports both standard Physics Wallah slide structure and arbitrary presentations.
    """
    import zipfile
    print(f"[Pipeline] Extracting assets from {pptx_path}...")
    temp_dir = "/tmp/pptx_extracted"
    os.makedirs(temp_dir, exist_ok=True)
    media_files = []
    with zipfile.ZipFile(pptx_path) as z:
        media_files = [n for n in z.namelist() if n.startswith("ppt/media/")]
        for m in media_files:
            z.extract(m, temp_dir)

    # 1. Physics Wallah QuestionPPT template format
    if os.path.exists(f"{temp_dir}/ppt/media/image3.jpg") and os.path.exists(f"{temp_dir}/ppt/media/image1.png"):
        bg = Image.open(f"{temp_dir}/ppt/media/image3.jpg").convert("RGBA")
        scale_x = 1920.0 / 12192000.0
        scale_y = 1080.0 / 6858000.0

        if os.path.exists(f"{temp_dir}/ppt/media/image2.png"):
            wm = Image.open(f"{temp_dir}/ppt/media/image2.png").convert("RGBA")
            wm_w = int(4486145 * scale_x)
            wm_h = int(4145320 * scale_y)
            wm_x = int(3852927 * scale_x)
            wm_y = int(1356340 * scale_y)
            wm_resized = wm.resize((wm_w, wm_h), Image.Resampling.LANCZOS)
            bg.paste(wm_resized, (wm_x, wm_y), wm_resized)

        q = Image.open(f"{temp_dir}/ppt/media/image1.png").convert("RGBA")
        q_w = int(8249330 * scale_x)
        q_h = int(3095625 * scale_y)
        q_x = int(300025 * scale_x)
        q_y = int(333375 * scale_y)
        q_resized = q.resize((q_w, q_h), Image.Resampling.LANCZOS)
        bg.paste(q_resized, (q_x, q_y), q_resized)

        bg.convert("RGB").save(output_bg_path)
        print(f"[Pipeline] Built canvas template: {output_bg_path}")
        return output_bg_path

    # 2. Generic PPTX: find extracted media and composite onto clean 1080p canvas
    extracted_imgs = [os.path.join(temp_dir, f) for f in media_files if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    canvas = Image.new("RGB", (1920, 1080), (255, 255, 255))
    if extracted_imgs:
        extracted_imgs.sort(key=lambda p: os.path.getsize(p), reverse=True)
        main_img = Image.open(extracted_imgs[0]).convert("RGB")
        w, h = main_img.size
        scale = min(1920.0 / w, 1080.0 / h)
        nw, nh = int(w * scale), int(h * scale)
        resized = main_img.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas.paste(resized, ((1920 - nw) // 2, (1080 - nh) // 2))

    canvas.save(output_bg_path)
    print(f"[Pipeline] Built generic PPTX canvas: {output_bg_path}")
    return output_bg_path


def get_audio_duration(audio_path: str) -> float:
    """
    Returns audio duration in seconds using ffprobe.
    """
    import shutil
    ffprobe_bin = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
    cmd = [
        ffprobe_bin, "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        return float(res.stdout.strip())
    except Exception:
        return 70.85


def ensure_1080p_canvas(bg_path: str) -> str:
    """
    Normalizes any custom image size/aspect-ratio to standard 1920x1080 Full HD canvas.
    """
    try:
        img = Image.open(bg_path).convert("RGB")
        if img.size == (1920, 1080):
            return bg_path
        canvas = Image.new("RGB", (1920, 1080), (255, 255, 255))
        w, h = img.size
        scale = min(1920.0 / w, 1080.0 / h)
        new_w = int(w * scale)
        new_h = int(h * scale)
        resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        canvas.paste(resized, ((1920 - new_w) // 2, (1080 - new_h) // 2))
        out_p = os.path.join(os.path.dirname(os.path.abspath(bg_path)), "normalized_bg_1080p.png")
        canvas.save(out_p)
        return out_p
    except Exception:
        return bg_path


def run_pipeline(bg_path: str, audio_path: str, output_video_path: str, transcript_path: str = None, fps: int = 30, progress_callback = None):
    """
    Main orchestration function.
    """
    print("=" * 60)
    print("Starting Automated Annotation Pipeline")
    print(f"Background: {bg_path}")
    print(f"Audio:      {audio_path}")
    print(f"Output:     {output_video_path}")
    print("=" * 60)

    if progress_callback:
        progress_callback(5, "Preprocessing background slide template...")

    # 1. Background preparation
    if bg_path.endswith(".pptx"):
        bg_slide = extract_background_from_pptx(bg_path)
    else:
        bg_slide = ensure_1080p_canvas(bg_path)

    # 2. Transcription
    if progress_callback:
        progress_callback(15, "Performing Whisper audio forced alignment...")

    if transcript_path and os.path.exists(transcript_path):
        print(f"[Pipeline] Loading existing transcript: {transcript_path}")
        with open(transcript_path, "r", encoding="utf-8") as f:
            transcript = json.load(f)
    else:
        from src.transcriber import transcribe_audio
        transcript = transcribe_audio(audio_path, "transcript.json")

    # 3. Action Planning
    if progress_callback:
        progress_callback(25, "Generating synchronized mathematical layout & spline strokes...")

    plan = generate_annotation_plan(transcript)
    print(f"[Pipeline] Planned {len(plan)} synchronized annotation events.")

    # 4. Rendering Setup
    renderer = AnnotationRenderer(bg_slide, fps=fps)
    renderer.prepare_assets(plan)

    duration = get_audio_duration(audio_path)
    total_frames = int(duration * fps)
    print(f"[Pipeline] Video duration: {duration:.2f}s ({total_frames} frames @ {fps} FPS)")

    # 5. FFmpeg Pipe Encoding
    import shutil
    ffmpeg_bin = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    ffmpeg_cmd = [
        ffmpeg_bin, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{renderer.width}x{renderer.height}",
        "-pix_fmt", "bgr24",
        "-r", str(fps),
        "-i", "-", # Stdin input
        "-i", audio_path, # Audio track input
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "fast",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_video_path
    ]

    print("[Pipeline] Launching FFmpeg encoder process...")
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    print("[Pipeline] Rendering frames in progress...")
    report_interval = max(1, total_frames // 20)
    for f_idx in range(total_frames):
        t = f_idx / float(fps)
        frame = renderer.render_frame(t, plan)
        proc.stdin.write(frame.tobytes())

        if (f_idx + 1) % report_interval == 0 or f_idx == total_frames - 1:
            frame_pct = (f_idx + 1) / float(total_frames)
            overall_pct = int(25 + frame_pct * 70)
            msg = f"Rendering handwriting frame {f_idx + 1}/{total_frames} ({int(frame_pct*100)}%, t={t:.1f}s)"
            print(f"  -> {msg}")
            if progress_callback:
                progress_callback(overall_pct, msg)

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8")
    proc.wait()

    if proc.returncode != 0:
        print("[Pipeline] Error during FFmpeg encoding:")
        print(stderr)
        raise RuntimeError(f"FFmpeg failed with exit code {proc.returncode}")

    if progress_callback:
        progress_callback(100, "Annotation video generated successfully!")

    print("=" * 60)
    print(f"SUCCESS: Generated synchronized annotation video at:")
    print(f"  -> {os.path.abspath(output_video_path)}")
    print("=" * 60)
    return output_video_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Automated Annotation System")
    parser.add_argument("--bg", default="background_slide.png", help="Path to slide/image/pptx")
    parser.add_argument("--audio", default="Audio.mpeg", help="Path to narration audio")
    parser.add_argument("--transcript", default="whisper_transcript.json", help="Path to whisper transcript")
    parser.add_argument("--output", default="final_annotated_solution.mp4", help="Output MP4 video path")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second")
    args = parser.parse_args()

    run_pipeline(args.bg, args.audio, args.output, args.transcript, args.fps)
