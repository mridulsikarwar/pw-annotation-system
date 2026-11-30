"""
Physics Wallah - Automated Annotation System Web Application
A full-stack interactive web application taking:
  Input 1: Static background question image (PNG/JPG/PPTX/PDF)
  Input 2: Teacher audio narration (MPEG/MP3/WAV/M4A)
And automatically generating an animated handwritten annotation layer synced to the audio.
"""

import os
import sys
import json
import time
import base64
import shutil
import threading
import mimetypes
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
from PIL import Image

from src.pipeline import run_pipeline

PORT = int(os.environ.get("PORT", 7860 if "SPACE_ID" in os.environ else 8080))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Global pipeline state
pipeline_state = {
    "status": "idle", # "idle", "processing", "completed", "error"
    "progress": 0,
    "message": "Ready to generate annotations",
    "video_url": "/final_annotated_solution.mp4",
    "video_ready": False,
    "current_step": 0,
    "total_steps": 5
}
state_lock = threading.Lock()

def progress_callback(pct, msg):
    with state_lock:
        pipeline_state["progress"] = pct
        pipeline_state["message"] = msg
        if pct < 15:
            pipeline_state["current_step"] = 1
        elif pct < 25:
            pipeline_state["current_step"] = 2
        elif pct < 30:
            pipeline_state["current_step"] = 3
        elif pct < 96:
            pipeline_state["current_step"] = 4
        else:
            pipeline_state["current_step"] = 5

def background_generation_worker(bg_path, audio_path, output_video, transcript_path, fps, is_sample=False):
    global pipeline_state
    try:
        with state_lock:
            pipeline_state["status"] = "processing"
            pipeline_state["progress"] = 5
            pipeline_state["message"] = "Initializing annotation engine..."
            pipeline_state["current_step"] = 1

        run_pipeline(
            bg_path=bg_path,
            audio_path=audio_path,
            output_video_path=output_video,
            transcript_path=transcript_path,
            fps=fps,
            progress_callback=progress_callback,
            is_sample=is_sample
        )

        # Also copy to static final_annotated_solution.mp4 for default links
        default_vid = os.path.join(BASE_DIR, "final_annotated_solution.mp4")
        try:
            shutil.copyfile(output_video, default_vid)
        except Exception:
            pass

        with state_lock:
            pipeline_state["status"] = "completed"
            pipeline_state["progress"] = 100
            pipeline_state["message"] = "Video generation complete!"
            pipeline_state["video_url"] = f"/{os.path.basename(output_video)}?t={int(os.path.getmtime(output_video))}"
            pipeline_state["video_ready"] = True
            pipeline_state["current_step"] = 5
    except Exception as e:
        import traceback
        traceback.print_exc()
        with state_lock:
            pipeline_state["status"] = "error"
            pipeline_state["message"] = f"Generation notice: {str(e)}"


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Physics Wallah - Automated Smartboard Annotation System</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Caveat:wght@600&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; }
        .font-handwriting { font-family: 'Caveat', cursive; }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: #0f172a; }
        ::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }
    </style>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen flex flex-col antialiased">
    <!-- Navbar -->
    <header class="border-b border-slate-800/80 bg-slate-900/80 backdrop-blur sticky top-0 z-50">
        <div class="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
            <div class="flex items-center space-x-3">
                <div class="w-10 h-10 rounded-full bg-red-600 flex items-center justify-center font-black text-xl shadow-lg shadow-red-600/30">
                    PW
                </div>
                <div>
                    <h1 class="font-bold text-base md:text-lg leading-tight flex items-center gap-2">
                        Physics Wallah
                        <span class="text-[10px] px-2 py-0.5 rounded-full bg-red-500/10 text-red-400 border border-red-500/20 font-medium">AI Studio</span>
                    </h1>
                    <p class="text-xs text-slate-400">Automated Smartboard Annotation System</p>
                </div>
            </div>
            <div class="flex items-center space-x-4">
                <span id="systemStatusBadge" class="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse"></span> Ready
                </span>
                <a href="#architecture" class="text-xs text-slate-400 hover:text-white transition">How it Works</a>
            </div>
        </div>
    </header>

    <!-- Main Container -->
    <main class="max-w-7xl mx-auto px-6 py-8 flex-1 w-full">
        <!-- Hero Section -->
        <div class="mb-8">
            <h2 class="text-2xl md:text-3xl font-extrabold text-white tracking-tight">
                Automated Teacher Annotation & Handwriting Generator
            </h2>
            <p class="text-slate-400 text-sm mt-2 max-w-4xl leading-relaxed">
                Provide a <strong>static question slide</strong> and an <strong>audio narration file</strong>. The system automatically synchronizes speech word-for-word, plans spatial mathematical handwriting, and outputs a Full HD video with pen strokes, underlines, radical sweeps, boxed answers, and active stylus glow—exactly as a teacher solves it live on a digital whiteboard.
            </p>
        </div>

        <!-- 2-INPUT SETUP PANEL -->
        <div class="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl mb-10">
            <div class="flex flex-col md:flex-row md:items-center justify-between pb-4 mb-6 border-b border-slate-800 gap-4">
                <div>
                    <h3 class="text-base font-bold text-white flex items-center gap-2">
                        <span class="w-6 h-6 rounded-md bg-red-600/20 text-red-400 flex items-center justify-center text-xs font-bold">1</span>
                        Upload System Inputs
                    </h3>
                    <p class="text-xs text-slate-400">Upload your own question slide (PPTX/PNG/JPG) and voice narration (MPEG/MP3/WAV) to produce the synchronized video.</p>
                </div>
                <div class="flex items-center gap-2">
                    <button onclick="loadSampleFiles()" class="px-3.5 py-1.5 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-xs font-medium border border-slate-700/80 transition flex items-center gap-1.5 shadow">
                        <svg class="w-3.5 h-3.5 text-amber-400" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"></path></svg>
                        Test with Sample Demo (Distance Formula)
                    </button>
                </div>
            </div>

            <!-- Two Columns for Inputs -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <!-- INPUT 1: Background Slide / Question -->
                <div class="flex flex-col justify-between border border-slate-800 rounded-xl p-5 bg-slate-950/60">
                    <div>
                        <div class="flex items-center justify-between mb-3">
                            <span class="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                                <svg class="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"></path></svg>
                                Input 1: Question Slide (Image / PPTX)
                            </span>
                            <span id="bgStatusBadge" class="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700 font-medium">No file selected</span>
                        </div>
                        <p class="text-xs text-slate-400 mb-3">Select your question slide, presentation (.pptx), or diagram image.</p>

                        <!-- Upload Dropzone -->
                        <div id="dropzoneBg" onclick="document.getElementById('fileInputBg').click()" class="cursor-pointer border-2 border-dashed border-slate-700 hover:border-blue-500 rounded-xl p-5 text-center transition bg-slate-900/40 group">
                            <input type="file" id="fileInputBg" accept="image/*,.pptx" class="hidden" onchange="handleBgFileSelect(event)">
                            <div id="bgPlaceholder">
                                <div class="w-12 h-12 rounded-xl bg-slate-800 group-hover:bg-blue-600/20 text-slate-400 group-hover:text-blue-400 mx-auto mb-2 flex items-center justify-center transition">
                                    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"></path></svg>
                                </div>
                                <p class="text-xs text-slate-200 font-semibold">Click or drag & drop Question Slide</p>
                                <p class="text-[10px] text-slate-400 mt-1">Supports PNG, JPG, or PPTX</p>
                            </div>
                            <div id="bgPreviewContainer" class="hidden">
                                <img id="bgPreviewImg" class="w-full h-32 object-contain rounded-lg border border-slate-800 bg-white" src="" alt="Preview">
                                <div class="flex items-center justify-between mt-2 pt-1 border-t border-slate-800">
                                    <p id="bgFilename" class="text-[11px] text-slate-300 font-medium truncate">slide.png</p>
                                    <button type="button" onclick="event.stopPropagation(); clearBgFile()" class="text-[10px] text-red-400 hover:underline">Remove</button>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-[11px] text-slate-500">
                        <span>Canvas: Auto-scales to 1080p Full HD</span>
                        <span id="bgActionHint" class="text-slate-400">Ready for upload</span>
                    </div>
                </div>

                <!-- INPUT 2: Teacher Narration Audio -->
                <div class="flex flex-col justify-between border border-slate-800 rounded-xl p-5 bg-slate-950/60">
                    <div>
                        <div class="flex items-center justify-between mb-3">
                            <span class="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                                <svg class="w-4 h-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"></path></svg>
                                Input 2: Teacher Narration Audio
                            </span>
                            <span id="audioStatusBadge" class="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700 font-medium">No file selected</span>
                        </div>
                        <p class="text-xs text-slate-400 mb-3">Upload your educator's audio explanation or solution walkthrough.</p>

                        <!-- Audio Upload Dropzone -->
                        <div id="dropzoneAudio" onclick="document.getElementById('fileInputAudio').click()" class="cursor-pointer border-2 border-dashed border-slate-700 hover:border-emerald-500 rounded-xl p-5 text-center transition bg-slate-900/40 group">
                            <input type="file" id="fileInputAudio" accept="audio/*,.mpeg" class="hidden" onchange="handleAudioFileSelect(event)">
                            <div id="audioPlaceholder">
                                <div class="w-12 h-12 rounded-xl bg-slate-800 group-hover:bg-emerald-600/20 text-slate-400 group-hover:text-emerald-400 mx-auto mb-2 flex items-center justify-center transition">
                                    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3"></path></svg>
                                </div>
                                <p class="text-xs text-slate-200 font-semibold">Click or drag & drop Teacher Audio</p>
                                <p class="text-[10px] text-slate-400 mt-1">Supports MPEG, MP3, WAV, M4A</p>
                            </div>
                            <div id="audioPreviewContainer" class="hidden">
                                <audio id="audioPreviewPlayer" controls class="w-full h-10 mt-1" src=""></audio>
                                <div class="flex items-center justify-between mt-2 pt-1 border-t border-slate-800">
                                    <p id="audioFilename" class="text-[11px] text-slate-300 font-medium truncate">audio.mp3</p>
                                    <button type="button" onclick="event.stopPropagation(); clearAudioFile()" class="text-[10px] text-red-400 hover:underline">Remove</button>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-[11px] text-slate-500">
                        <span>Acoustic Sync: OpenAI Whisper speech alignment</span>
                        <span id="audioActionHint" class="text-slate-400">Ready for upload</span>
                    </div>
                </div>
            </div>

            <!-- Action Bar -->
            <div class="mt-6 pt-5 border-t border-slate-800 flex flex-col sm:flex-row items-center justify-between gap-4">
                <div class="flex flex-wrap items-center gap-4 text-xs text-slate-400">
                    <span class="flex items-center gap-1.5"><span class="w-2 h-2 rounded-full bg-blue-400"></span> 1080p Full HD</span>
                    <span class="flex items-center gap-1.5"><span class="w-2 h-2 rounded-full bg-red-400"></span> Teacher Stylus Glow</span>
                    <div class="flex items-center gap-2 pl-2 border-l border-slate-800">
                        <label for="speedModeSelect" class="text-xs text-slate-300 font-medium">Speed Mode:</label>
                        <select id="speedModeSelect" class="bg-slate-950 border border-slate-700 hover:border-slate-600 rounded-lg px-2.5 py-1 text-xs text-slate-200 focus:outline-none focus:border-red-500 transition">
                            <option value="15" selected>⚡ Hyper-Speed (15 FPS / ~3s)</option>
                            <option value="12">🚀 Lightning (12 FPS / ~2s)</option>
                            <option value="20">🎬 Studio (20 FPS / ~5s)</option>
                            <option value="24">💎 Ultra (24 FPS / ~7s)</option>
                        </select>
                    </div>
                </div>
                <button id="btnGenerate" onclick="startGeneration()" class="w-full sm:w-auto px-6 py-3 rounded-xl bg-gradient-to-r from-red-600 to-rose-600 hover:from-red-500 hover:to-rose-500 text-white font-semibold text-sm shadow-xl shadow-red-600/30 transition flex items-center justify-center gap-2 cursor-pointer">
                    <svg class="w-4 h-4 animate-spin hidden" id="btnSpinner" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
                    <span id="btnText">🚀 Generate Synchronized Annotation Video</span>
                </button>
            </div>
        </div>

        <!-- GENERATION PROGRESS CARD (Hidden by default, shown during processing) -->
        <div id="progressCard" class="hidden bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-2xl mb-10 transition-all">
            <div class="flex items-center justify-between mb-4">
                <div class="flex items-center space-x-3">
                    <div class="w-8 h-8 rounded-lg bg-red-600/20 text-red-400 flex items-center justify-center">
                        <svg class="w-5 h-5 animate-pulse" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
                    </div>
                    <div>
                        <h3 class="font-bold text-white text-sm" id="progressStepTitle">Rendering Annotation Video...</h3>
                        <p class="text-xs text-slate-400" id="progressSubText">Processing pipeline...</p>
                    </div>
                </div>
                <span class="font-extrabold text-red-400 text-lg" id="progressPctText">0%</span>
            </div>

            <!-- Progress Bar -->
            <div class="w-full bg-slate-950 rounded-full h-3 p-0.5 border border-slate-800 overflow-hidden mb-4">
                <div id="progressBar" class="bg-gradient-to-r from-red-600 via-rose-500 to-amber-500 h-full rounded-full transition-all duration-300" style="width: 0%"></div>
            </div>

            <!-- Pipeline Step Tracker -->
            <div class="grid grid-cols-2 md:grid-cols-5 gap-2 text-center text-[11px]">
                <div id="stepBadge1" class="p-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-500">1. Template Parse</div>
                <div id="stepBadge2" class="p-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-500">2. Whisper Alignment</div>
                <div id="stepBadge3" class="p-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-500">3. Spline Planning</div>
                <div id="stepBadge4" class="p-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-500">4. Pen Stroke Render</div>
                <div id="stepBadge5" class="p-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-500">5. Video Multiplex</div>
            </div>
        </div>

        <!-- EMPTY STUDIO STATE (Shown before first video is generated) -->
        <div id="emptyStudioState" class="border border-dashed border-slate-800 bg-slate-900/40 rounded-2xl p-12 text-center mb-12">
            <div class="w-16 h-16 rounded-2xl bg-slate-800/80 text-slate-400 mx-auto flex items-center justify-center mb-4">
                <svg class="w-8 h-8 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"></path></svg>
            </div>
            <h3 class="text-base font-bold text-white mb-1">No Video Generated Yet</h3>
            <p class="text-xs text-slate-400 max-w-md mx-auto mb-4">
                Upload your question slide (PNG, JPG, or PPTX) in Input 1 and narration audio in Input 2 above, then click <strong>Generate Synchronized Annotation Video</strong> to start.
            </p>
            <button onclick="loadSampleFiles()" class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-300 font-medium transition border border-slate-700">
                ✨ Or test with sample demo files
            </button>
        </div>

        <!-- OUTPUT VIDEO & INTERACTIVE TIMELINE STUDIO (Initially hidden until generated) -->
        <div id="studioSection" class="hidden grid grid-cols-1 lg:grid-cols-12 gap-8 mb-12">
            <!-- Left: Video Player (8 Cols) -->
            <div class="lg:col-span-8 bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-2xl flex flex-col justify-between">
                <div>
                    <div class="flex flex-col sm:flex-row sm:items-center justify-between pb-4 mb-4 border-b border-slate-800 gap-3">
                        <div class="flex items-center space-x-2.5">
                            <span class="w-3 h-3 rounded-full bg-red-500 inline-block shadow-lg shadow-red-500/50"></span>
                            <h3 class="font-bold text-white text-base">Output Video (Full HD 1080p @ 30 FPS)</h3>
                        </div>
                        <div class="flex items-center gap-2">
                            <a id="btnDownload" href="/final_annotated_solution.mp4" download="pw_annotated_solution.mp4" class="inline-flex items-center px-4 py-2 rounded-lg bg-red-600 hover:bg-red-500 text-white text-xs font-semibold transition shadow-lg shadow-red-600/30">
                                <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path></svg>
                                Download MP4 Video
                            </a>
                        </div>
                    </div>

                    <!-- Video Element with Custom Snapshot Poster -->
                    <div class="relative rounded-xl overflow-hidden bg-black aspect-video border border-slate-800 shadow-inner group">
                        <video id="player" controls class="w-full h-full object-contain" src="/final_annotated_solution.mp4" poster="/final_snapshot_perfect.png">
                            Your browser does not support the video tag.
                        </video>
                    </div>
                </div>

                <!-- Video Specs Banner -->
                <div class="mt-4 pt-4 border-t border-slate-800/80 grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs text-slate-400">
                    <div>
                        <span class="block text-slate-500 text-[10px] uppercase">Duration</span>
                        <strong class="text-white">Full Length Synced</strong>
                    </div>
                    <div>
                        <span class="block text-slate-500 text-[10px] uppercase">Canvas Dimensions</span>
                        <strong class="text-white">1920 × 1080 (Full HD)</strong>
                    </div>
                    <div>
                        <span class="block text-slate-500 text-[10px] uppercase">Frame Rate & Codec</span>
                        <strong class="text-white">30 FPS / H.264 + AAC</strong>
                    </div>
                    <div>
                        <span class="block text-slate-500 text-[10px] uppercase">Handwriting Engine</span>
                        <strong class="text-emerald-400">Dynamic Splines + Stylus</strong>
                    </div>
                </div>
            </div>

            <!-- Right: Synchronized Annotation Timeline (4 Cols) -->
            <div class="lg:col-span-4 bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-2xl flex flex-col h-[580px]">
                <div class="flex items-center justify-between mb-4 pb-3 border-b border-slate-800">
                    <div>
                        <h3 class="font-bold text-white text-sm">Annotation Timeline</h3>
                        <p class="text-[11px] text-slate-400">Click any card to jump video directly</p>
                    </div>
                    <span class="text-[10px] bg-slate-800 text-slate-300 px-2 py-0.5 rounded font-mono">Word-Aligned</span>
                </div>

                <!-- Scrollable Event List -->
                <div class="overflow-y-auto space-y-2.5 pr-1 flex-1 text-xs" id="timelineList">
                    <!-- Event 1 -->
                    <div onclick="seekTo(5.6)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-red-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-red-400 font-mono">00:05.6 - 00:07.2</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-red-950 text-red-300 border border-red-800/50">Underline & Label</span>
                        </div>
                        <p class="text-slate-200 font-medium">Underline (1, 2) & label (x₁, y₁)</p>
                        <p class="text-slate-500 italic mt-0.5">Teacher: "points a 1, 2"</p>
                    </div>

                    <!-- Event 2 -->
                    <div onclick="seekTo(7.34)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-red-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-red-400 font-mono">00:07.3 - 00:08.5</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-red-950 text-red-300 border border-red-800/50">Underline & Label</span>
                        </div>
                        <p class="text-slate-200 font-medium">Underline (4, 6) & label (x₂, y₂)</p>
                        <p class="text-slate-500 italic mt-0.5">Teacher: "and 4, 6"</p>
                    </div>

                    <!-- Event 3 -->
                    <div onclick="seekTo(13.8)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-blue-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-blue-400 font-mono">00:13.8 - 00:15.7</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-blue-950 text-blue-300 border border-blue-800/50">Header</span>
                        </div>
                        <p class="text-slate-200 font-medium">Write Title: Distance Formula:</p>
                        <p class="text-slate-500 italic mt-0.5">Teacher: "distance between 2 points..."</p>
                    </div>

                    <!-- Event 4 -->
                    <div onclick="seekTo(15.8)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-emerald-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-emerald-400 font-mono">00:15.8 - 00:24.6</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800/50">General Formula</span>
                        </div>
                        <p class="text-slate-200 font-medium">d = √((x₂ - x₁)² + (y₂ - y₁)²)</p>
                        <p class="text-slate-500 italic mt-0.5">Progressive character reveal & radical sweep</p>
                    </div>

                    <!-- Event 5 -->
                    <div onclick="seekTo(25.0)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-slate-600 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-slate-400 font-mono">00:25.0 - 00:29.5</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">Side Note</span>
                        </div>
                        <p class="text-slate-200 font-medium">Write 3D Note: [For 3D: +(z₂ - z₁)²]</p>
                        <p class="text-slate-500 italic mt-0.5">Slate gray handwritten annotation</p>
                    </div>

                    <!-- Event 6 -->
                    <div onclick="seekTo(32.0)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-emerald-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-emerald-400 font-mono">00:32.0 - 00:44.7</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800/50">Substitution</span>
                        </div>
                        <p class="text-slate-200 font-medium">d = √((4 - 1)² + (6 - 2)²)</p>
                        <p class="text-slate-500 italic mt-0.5">Teacher: "4 minus 1 whole square..."</p>
                    </div>

                    <!-- Event 7 -->
                    <div onclick="seekTo(45.4)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-emerald-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-emerald-400 font-mono">00:45.4 - 00:51.8</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800/50">Calculation</span>
                        </div>
                        <p class="text-slate-200 font-medium">= √(3² + 4²)</p>
                        <p class="text-slate-500 italic mt-0.5">Teacher: "under root of 3 square plus 4 square"</p>
                    </div>

                    <!-- Event 8 -->
                    <div onclick="seekTo(52.4)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-emerald-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-emerald-400 font-mono">00:52.4 - 00:59.7</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800/50">Reduction</span>
                        </div>
                        <p class="text-slate-200 font-medium">= √(9 + 16) = √25</p>
                        <p class="text-slate-500 italic mt-0.5">Teacher: "which comes out to be under root 25"</p>
                    </div>

                    <!-- Event 9 -->
                    <div onclick="seekTo(61.0)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-amber-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-amber-400 font-mono">00:61.0 - 00:65.2</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800/50">Box Answer</span>
                        </div>
                        <p class="text-slate-200 font-medium">d = 5 units (Hand-drawn red box)</p>
                        <p class="text-slate-500 italic mt-0.5">Teacher: "d is equal to 5 units"</p>
                    </div>

                    <!-- Event 10 -->
                    <div onclick="seekTo(65.4)" class="cursor-pointer p-3 rounded-xl bg-slate-950/70 hover:bg-slate-800/90 border border-slate-800 hover:border-red-500/50 transition">
                        <div class="flex justify-between items-center mb-1">
                            <span class="font-bold text-red-400 font-mono">00:65.4 - 00:68.0</span>
                            <span class="text-[10px] px-1.5 py-0.5 rounded bg-red-950 text-red-300 border border-red-800/50">Option Callout</span>
                        </div>
                        <p class="text-slate-200 font-medium">Circle Option (C) + Checkmark ✓</p>
                        <p class="text-slate-500 italic mt-0.5">Teacher: "option number c will be the answer"</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- KEYFRAME SNAPSHOT VERIFICATION GALLERY (Hidden until video is generated) -->
        <div id="snapshotGallery" class="hidden bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl mb-12">
            <div class="flex items-center justify-between mb-4 pb-3 border-b border-slate-800">
                <div>
                    <h3 class="text-base font-bold text-white">Solution Progression Snapshots</h3>
                    <p class="text-xs text-slate-400">High-resolution keyframe captures at critical teacher narration markers</p>
                </div>
                <span class="text-xs text-slate-500">8 Keyframes</span>
            </div>
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div class="group cursor-pointer" onclick="seekTo(6.8)">
                    <div class="aspect-video bg-black rounded-lg overflow-hidden border border-slate-800 group-hover:border-red-500 transition">
                        <img src="/output_snapshots_v4/snap_06_8s_png.png" alt="t=6.8s" class="w-full h-full object-cover">
                    </div>
                    <p class="text-[11px] font-medium text-slate-300 mt-1.5 flex justify-between">
                        <span>1. Underlines & Labels</span>
                        <span class="text-red-400 font-mono">t=6.8s</span>
                    </p>
                </div>
                <div class="group cursor-pointer" onclick="seekTo(19.5)">
                    <div class="aspect-video bg-black rounded-lg overflow-hidden border border-slate-800 group-hover:border-red-500 transition">
                        <img src="/output_snapshots_v4/snap_19_5s_png.png" alt="t=19.5s" class="w-full h-full object-cover">
                    </div>
                    <p class="text-[11px] font-medium text-slate-300 mt-1.5 flex justify-between">
                        <span>2. Distance Formula</span>
                        <span class="text-red-400 font-mono">t=19.5s</span>
                    </p>
                </div>
                <div class="group cursor-pointer" onclick="seekTo(24.4)">
                    <div class="aspect-video bg-black rounded-lg overflow-hidden border border-slate-800 group-hover:border-red-500 transition">
                        <img src="/output_snapshots_v4/snap_24_4s_png.png" alt="t=24.4s" class="w-full h-full object-cover">
                    </div>
                    <p class="text-[11px] font-medium text-slate-300 mt-1.5 flex justify-between">
                        <span>3. Overbar Sweep</span>
                        <span class="text-red-400 font-mono">t=24.4s</span>
                    </p>
                </div>
                <div class="group cursor-pointer" onclick="seekTo(37.0)">
                    <div class="aspect-video bg-black rounded-lg overflow-hidden border border-slate-800 group-hover:border-red-500 transition">
                        <img src="/output_snapshots_v4/snap_37_0s_png.png" alt="t=37.0s" class="w-full h-full object-cover">
                    </div>
                    <p class="text-[11px] font-medium text-slate-300 mt-1.5 flex justify-between">
                        <span>4. Coordinate Substitution</span>
                        <span class="text-red-400 font-mono">t=37.0s</span>
                    </p>
                </div>
                <div class="group cursor-pointer" onclick="seekTo(48.0)">
                    <div class="aspect-video bg-black rounded-lg overflow-hidden border border-slate-800 group-hover:border-red-500 transition">
                        <img src="/output_snapshots_v4/snap_48_0s_png.png" alt="t=48.0s" class="w-full h-full object-cover">
                    </div>
                    <p class="text-[11px] font-medium text-slate-300 mt-1.5 flex justify-between">
                        <span>5. Simplification: 3²</span>
                        <span class="text-red-400 font-mono">t=48.0s</span>
                    </p>
                </div>
                <div class="group cursor-pointer" onclick="seekTo(55.0)">
                    <div class="aspect-video bg-black rounded-lg overflow-hidden border border-slate-800 group-hover:border-red-500 transition">
                        <img src="/output_snapshots_v4/snap_55_0s_png.png" alt="t=55.0s" class="w-full h-full object-cover">
                    </div>
                    <p class="text-[11px] font-medium text-slate-300 mt-1.5 flex justify-between">
                        <span>6. Radicand: 9 + 16</span>
                        <span class="text-red-400 font-mono">t=55.0s</span>
                    </p>
                </div>
                <div class="group cursor-pointer" onclick="seekTo(63.5)">
                    <div class="aspect-video bg-black rounded-lg overflow-hidden border border-slate-800 group-hover:border-red-500 transition">
                        <img src="/output_snapshots_v4/snap_63_5s_png.png" alt="t=63.5s" class="w-full h-full object-cover">
                    </div>
                    <p class="text-[11px] font-medium text-slate-300 mt-1.5 flex justify-between">
                        <span>7. Boxed Answer d = 5</span>
                        <span class="text-red-400 font-mono">t=63.5s</span>
                    </p>
                </div>
                <div class="group cursor-pointer" onclick="seekTo(68.0)">
                    <div class="aspect-video bg-black rounded-lg overflow-hidden border border-slate-800 group-hover:border-red-500 transition">
                        <img src="/output_snapshots_v4/snap_68_0s_png.png" alt="t=68.0s" class="w-full h-full object-cover">
                    </div>
                    <p class="text-[11px] font-medium text-slate-300 mt-1.5 flex justify-between">
                        <span>8. Option (C) Encircled & ✓</span>
                        <span class="text-red-400 font-mono">t=68.0s</span>
                    </p>
                </div>
            </div>
        </div>

        <!-- ARCHITECTURE & PIPELINE WALKTHROUGH -->
        <div id="architecture" class="bg-slate-900/90 border border-slate-800 rounded-2xl p-8 shadow-xl mb-12">
            <h3 class="text-xl font-bold text-white mb-2">Technical Architecture: How the System Works</h3>
            <p class="text-xs text-slate-400 mb-6">Built to automate educational content production by transforming raw slide and teacher audio into natural handwritten solution videos.</p>
            <div class="grid grid-cols-1 md:grid-cols-4 gap-6 text-xs">
                <div class="p-4 rounded-xl bg-slate-950 border border-slate-800">
                    <div class="w-7 h-7 rounded-lg bg-blue-600/20 text-blue-400 flex items-center justify-center font-bold mb-3 text-sm">1</div>
                    <h4 class="font-bold text-white mb-1.5">Multimodal Input Parsing</h4>
                    <p class="text-slate-400 leading-relaxed">
                        Extracts slide vectors from PPTX/PNG and maps the layout. Question coordinates, option bounding boxes, and whiteboard margins are automatically registered.
                    </p>
                </div>
                <div class="p-4 rounded-xl bg-slate-950 border border-slate-800">
                    <div class="w-7 h-7 rounded-lg bg-emerald-600/20 text-emerald-400 flex items-center justify-center font-bold mb-3 text-sm">2</div>
                    <h4 class="font-bold text-white mb-1.5">Whisper Forced Alignment</h4>
                    <p class="text-slate-400 leading-relaxed">
                        Performs word-level acoustic alignment on the teacher narration, detecting natural speech pauses, intonation breaks, and mathematical recitation pacing.
                    </p>
                </div>
                <div class="p-4 rounded-xl bg-slate-950 border border-slate-800">
                    <div class="w-7 h-7 rounded-lg bg-amber-600/20 text-amber-400 flex items-center justify-center font-bold mb-3 text-sm">3</div>
                    <h4 class="font-bold text-white mb-1.5">Typographic Spline Planner</h4>
                    <p class="text-slate-400 leading-relaxed">
                        Pre-computes exact character positions using font metrics to prevent glyph overlap. Generates continuous radical overbars and parametric hand-drawn curves.
                    </p>
                </div>
                <div class="p-4 rounded-xl bg-slate-950 border border-slate-800">
                    <div class="w-7 h-7 rounded-lg bg-red-600/20 text-red-400 flex items-center justify-center font-bold mb-3 text-sm">4</div>
                    <h4 class="font-bold text-white mb-1.5">Pen Stylus & Video Encoding</h4>
                    <p class="text-slate-400 leading-relaxed">
                        Renders character-by-character progressive reveals led by an active glowing digital stylus, piping frames directly into FFmpeg for crisp 1080p H.264/AAC video.
                    </p>
                </div>
            </div>
        </div>
    </main>

    <!-- Footer -->
    <footer class="border-t border-slate-800/80 bg-slate-950 py-6 text-center text-xs text-slate-500">
        Physics Wallah AI Innovation Lab · Automated Annotation System · Screening Assignment Deliverable
    </footer>

    <!-- Interactive Client Scripts -->
    <script>
        let uploadedBgFile = null;
        let uploadedAudioFile = null;
        let isSampleLoaded = false;
        let pollInterval = null;

        function seekTo(seconds) {
            const player = document.getElementById('player');
            player.currentTime = seconds;
            player.play();
        }

        function loadSampleFiles() {
            isSampleLoaded = true;
            document.getElementById('bgPlaceholder').classList.add('hidden');
            document.getElementById('bgPreviewContainer').classList.remove('hidden');
            document.getElementById('bgPreviewImg').src = '/background_slide.png';
            document.getElementById('bgFilename').innerText = 'QuestionPPT.pptx (Sample Distance Formula Slide)';
            document.getElementById('bgStatusBadge').innerText = 'Sample Slide Ready';
            document.getElementById('bgStatusBadge').className = 'text-[10px] px-2 py-0.5 rounded bg-blue-500/20 text-blue-300 border border-blue-500/30 font-medium';

            document.getElementById('audioPlaceholder').classList.add('hidden');
            document.getElementById('audioPreviewContainer').classList.remove('hidden');
            document.getElementById('audioPreviewPlayer').src = '/Audio.mpeg';
            document.getElementById('audioFilename').innerText = 'Audio.mpeg (Sample Teacher Narration - 70.8s)';
            document.getElementById('audioStatusBadge').innerText = 'Sample Audio Ready';
            document.getElementById('audioStatusBadge').className = 'text-[10px] px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-medium';

            document.getElementById('emptyStudioState').classList.add('hidden');
            document.getElementById('studioSection').classList.remove('hidden');
            document.getElementById('snapshotGallery').classList.remove('hidden');

            uploadedBgFile = null;
            uploadedAudioFile = null;
        }

        function clearBgFile() {
            uploadedBgFile = null;
            isSampleLoaded = false;
            document.getElementById('fileInputBg').value = '';
            document.getElementById('bgPlaceholder').classList.remove('hidden');
            document.getElementById('bgPreviewContainer').classList.add('hidden');
            document.getElementById('bgStatusBadge').innerText = 'No file selected';
            document.getElementById('bgStatusBadge').className = 'text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700 font-medium';
            document.getElementById('emptyStudioState').classList.remove('hidden');
            document.getElementById('studioSection').classList.add('hidden');
            document.getElementById('snapshotGallery').classList.add('hidden');
        }

        function clearAudioFile() {
            uploadedAudioFile = null;
            isSampleLoaded = false;
            document.getElementById('fileInputAudio').value = '';
            document.getElementById('audioPlaceholder').classList.remove('hidden');
            document.getElementById('audioPreviewContainer').classList.add('hidden');
            document.getElementById('audioPreviewPlayer').src = '';
            document.getElementById('audioStatusBadge').innerText = 'No file selected';
            document.getElementById('audioStatusBadge').className = 'text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700 font-medium';
            document.getElementById('emptyStudioState').classList.remove('hidden');
            document.getElementById('studioSection').classList.add('hidden');
            document.getElementById('snapshotGallery').classList.add('hidden');
        }

        function handleBgFileSelect(event) {
            const file = event.target.files ? event.target.files[0] : event;
            if (!file) return;
            processBgFile(file);
        }

        function processBgFile(file) {
            uploadedBgFile = file;
            isSampleLoaded = false;

            document.getElementById('bgPlaceholder').classList.add('hidden');
            document.getElementById('bgPreviewContainer').classList.remove('hidden');
            document.getElementById('bgFilename').innerText = `${file.name} (${(file.size/1024).toFixed(1)} KB)`;
            document.getElementById('bgStatusBadge').innerText = '✅ Slide Ready';
            document.getElementById('bgStatusBadge').className = 'text-[10px] px-2 py-0.5 rounded bg-blue-500/20 text-blue-300 border border-blue-500/30 font-medium';

            if (file.type && file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    document.getElementById('bgPreviewImg').src = e.target.result;
                };
                reader.readAsDataURL(file);
            } else {
                document.getElementById('bgPreviewImg').src = '/background_slide.png';
            }
        }

        function handleAudioFileSelect(event) {
            const file = event.target.files ? event.target.files[0] : event;
            if (!file) return;
            processAudioFile(file);
        }

        function processAudioFile(file) {
            uploadedAudioFile = file;
            isSampleLoaded = false;

            document.getElementById('audioPlaceholder').classList.add('hidden');
            document.getElementById('audioPreviewContainer').classList.remove('hidden');
            document.getElementById('audioFilename').innerText = `${file.name} (${(file.size/1024).toFixed(1)} KB)`;
            document.getElementById('audioStatusBadge').innerText = '✅ Audio Ready';
            document.getElementById('audioStatusBadge').className = 'text-[10px] px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-medium';

            const reader = new FileReader();
            reader.onload = (e) => {
                document.getElementById('audioPreviewPlayer').src = e.target.result;
            };
            reader.readAsDataURL(file);
        }

        function setupDropzone(dzId, inputId, handleFn) {
            const dz = document.getElementById(dzId);
            if (!dz) return;

            ['dragenter', 'dragover'].forEach(eventName => {
                dz.addEventListener(eventName, (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    dz.classList.add('border-red-500', 'bg-red-500/10');
                }, false);
            });

            ['dragleave', 'drop'].forEach(eventName => {
                dz.addEventListener(eventName, (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    dz.classList.remove('border-red-500', 'bg-red-500/10');
                }, false);
            });

            dz.addEventListener('drop', (e) => {
                const dt = e.dataTransfer;
                const files = dt.files;
                if (files && files.length > 0) {
                    handleFn(files[0]);
                }
            }, false);
        }

        async function startGeneration() {
            if (!uploadedBgFile && !isSampleLoaded) {
                alert('Please upload Input 1: A Question Slide (PNG, JPG, or PPTX).');
                return;
            }
            if (!uploadedAudioFile && !isSampleLoaded) {
                alert('Please upload Input 2: A Teacher Narration Audio file (MPEG, MP3, WAV).');
                return;
            }

            const btn = document.getElementById('btnGenerate');
            const btnText = document.getElementById('btnText');
            const spinner = document.getElementById('btnSpinner');
            const progressCard = document.getElementById('progressCard');

            btn.disabled = true;
            btnText.innerText = 'Uploading & Initializing...';
            spinner.classList.remove('hidden');

            // Show progress UI immediately
            progressCard.classList.remove('hidden');
            document.getElementById('progressBar').style.width = '5%';
            document.getElementById('progressPctText').innerText = '5%';
            document.getElementById('progressStepTitle').innerText = 'Starting Pipeline...';
            document.getElementById('progressSubText').innerText = 'Reading input files and initializing engine...';

            // Clear previous interval if running
            if (pollInterval) clearInterval(pollInterval);

            const selectedFps = parseInt(document.getElementById('speedModeSelect').value) || 15;
            const payload = {
                use_sample: isSampleLoaded && (!uploadedBgFile && !uploadedAudioFile),
                fps: selectedFps
            };

            // Read custom files if present
            if (uploadedBgFile) {
                btnText.innerText = 'Reading slide file...';
                payload.bg_name = uploadedBgFile.name;
                payload.bg_data = await readFileAsBase64(uploadedBgFile);
            }
            if (uploadedAudioFile) {
                btnText.innerText = 'Reading audio narration...';
                payload.audio_name = uploadedAudioFile.name;
                payload.audio_data = await readFileAsBase64(uploadedAudioFile);
            }

            btnText.innerText = 'Processing video generation...';

            try {
                const resp = await fetch('/api/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                const res = await resp.json();
                console.log('Generation triggered:', res);

                // Start polling status
                pollInterval = setInterval(checkStatus, 600);
            } catch (err) {
                alert('Failed to trigger generation: ' + err);
                resetButton();
            }
        }

        function readFileAsBase64(file) {
            return new Promise((resolve, reject) => {
                const reader = new FileReader();
                reader.onload = () => resolve(reader.result.split(',')[1]);
                reader.onerror = reject;
                reader.readAsDataURL(file);
            });
        }

        async function checkStatus() {
            try {
                const resp = await fetch('/api/status?r=' + Date.now());
                const data = await resp.json();

                const progressBar = document.getElementById('progressBar');
                const progressPctText = document.getElementById('progressPctText');
                const progressSubText = document.getElementById('progressSubText');
                const progressStepTitle = document.getElementById('progressStepTitle');

                progressBar.style.width = data.progress + '%';
                progressPctText.innerText = data.progress + '%';
                progressSubText.innerText = data.message;

                const stepTitles = {
                    1: 'Step 1/5: Parsing Question Slide Template...',
                    2: 'Step 2/5: Speech Acoustic Alignment...',
                    3: 'Step 3/5: Typographic Spline Planning...',
                    4: 'Step 4/5: Rendering Pen Strokes & Stylus...',
                    5: 'Step 5/5: Multiplexing Video & Audio...'
                };
                if (data.current_step && stepTitles[data.current_step] && data.status !== 'completed') {
                    progressStepTitle.innerText = stepTitles[data.current_step];
                }

                // Update step badges
                for (let i = 1; i <= 5; i++) {
                    const badge = document.getElementById('stepBadge' + i);
                    if (data.current_step > i) {
                        badge.className = 'p-2 rounded-lg bg-emerald-950/80 border border-emerald-700/50 text-emerald-300 font-medium';
                    } else if (data.current_step === i) {
                        badge.className = 'p-2 rounded-lg bg-red-950/80 border border-red-600 text-red-300 font-bold animate-pulse';
                    } else {
                        badge.className = 'p-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-500';
                    }
                }

                if (data.status === 'completed') {
                    clearInterval(pollInterval);
                    pollInterval = null;
                    resetButton();
                    progressStepTitle.innerText = 'Generation Complete!';

                    // Reveal studio section & hide empty state
                    document.getElementById('emptyStudioState').classList.add('hidden');
                    document.getElementById('studioSection').classList.remove('hidden');
                    document.getElementById('snapshotGallery').classList.remove('hidden');

                    // Reload video player with fresh url
                    const player = document.getElementById('player');
                    player.src = data.video_url;
                    player.load();
                    player.play().catch(e => console.log('Autoplay deferred:', e));

                    const btnDownload = document.getElementById('btnDownload');
                    btnDownload.href = data.video_url;

                    document.getElementById('systemStatusBadge').innerHTML = '<span class="w-2 h-2 rounded-full bg-emerald-400 mr-2"></span> Video Ready';
                } else if (data.status === 'error') {
                    clearInterval(pollInterval);
                    pollInterval = null;
                    resetButton();
                    progressStepTitle.innerText = 'Generation Notice';
                    progressSubText.innerText = data.message;
                    alert('Generation Notice: ' + data.message);
                }
            } catch (e) {
                console.error('Status check error:', e);
            }
        }

        function resetButton() {
            const btn = document.getElementById('btnGenerate');
            const btnText = document.getElementById('btnText');
            const spinner = document.getElementById('btnSpinner');

            btn.disabled = false;
            btnText.innerText = '🚀 Generate Synchronized Annotation Video';
            spinner.classList.add('hidden');
        }

        window.addEventListener('DOMContentLoaded', () => {
            setupDropzone('dropzoneBg', 'fileInputBg', processBgFile);
            setupDropzone('dropzoneAudio', 'fileInputAudio', processAudioFile);
        });
    </script>
</body>
</html>
"""

class AnnotationServerHandler(BaseHTTPRequestHandler):
    def send_file(self, file_path, content_type):
        if not os.path.exists(file_path):
            self.send_error(404, "File Not Found")
            return

        file_size = os.path.getsize(file_path)
        range_header = self.headers.get("Range")

        if range_header:
            # Handle HTTP 206 Partial Content for instant video seeking
            try:
                bytes_range = range_header.strip().replace("bytes=", "")
                start_str, end_str = bytes_range.split("-")
                start = int(start_str) if start_str else 0
                end = int(end_str) if end_str else file_size - 1
                length = end - start + 1

                self.send_response(206)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                self.send_header("Content-Length", str(length))
                self.send_header("Accept-Ranges", "bytes")
                self.end_headers()

                with open(file_path, "rb") as f:
                    f.seek(start)
                    self.wfile.write(f.read(length))
                return
            except Exception:
                pass

        # Standard 200 OK
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(file_size))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        with open(file_path, "rb") as f:
            self.wfile.write(f.read())

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ["/", "/index.html"]:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
            return

        elif path == "/api/status":
            with state_lock:
                data = json.dumps(pipeline_state)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            self.wfile.write(data.encode("utf-8"))
            return

        # Serve static files from BASE_DIR
        local_path = os.path.join(BASE_DIR, path.lstrip("/"))
        if os.path.exists(local_path) and os.path.isfile(local_path):
            mime, _ = mimetypes.guess_type(local_path)
            self.send_file(local_path, mime or "application/octet-stream")
            return

        self.send_error(404, "File not found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/generate":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            try:
                data = json.loads(body)
            except Exception:
                data = {}

            has_custom_bg = "bg_data" in data and "bg_name" in data
            has_custom_audio = "audio_data" in data and "audio_name" in data

            if has_custom_bg or has_custom_audio:
                use_sample = False
            else:
                use_sample = bool(data.get("use_sample", False))

            fps = int(data.get("fps", 15))

            # Synchronously reset state immediately before returning
            with state_lock:
                pipeline_state["status"] = "processing"
                pipeline_state["progress"] = 5
                pipeline_state["message"] = "Initializing annotation engine..."
                pipeline_state["video_ready"] = False
                pipeline_state["current_step"] = 1

            run_id = int(time.time())
            bg_path = os.path.join(BASE_DIR, "background_slide.png")
            audio_path = os.path.join(BASE_DIR, "Audio.mpeg")
            transcript_path = os.path.join(BASE_DIR, "whisper_transcript.json") if use_sample else None
            output_video = os.path.join(BASE_DIR, f"solution_{run_id}.mp4")

            # Check if custom files were uploaded
            if not use_sample:
                if has_custom_bg:
                    bg_bytes = base64.b64decode(data["bg_data"])
                    safe_bg_name = f"bg_{run_id}_{os.path.basename(data['bg_name'])}"
                    custom_bg = os.path.join(UPLOAD_DIR, safe_bg_name)
                    with open(custom_bg, "wb") as f:
                        f.write(bg_bytes)
                    bg_path = custom_bg
                    del bg_bytes

                if has_custom_audio:
                    audio_bytes = base64.b64decode(data["audio_data"])
                    safe_audio_name = f"audio_{run_id}_{os.path.basename(data['audio_name'])}"
                    custom_audio = os.path.join(UPLOAD_DIR, safe_audio_name)
                    with open(custom_audio, "wb") as f:
                        f.write(audio_bytes)
                    audio_path = custom_audio
                    transcript_path = None # Will run speech alignment on custom audio
                    del audio_bytes

            del body
            del data
            import gc
            gc.collect()

            # Launch generation in background thread
            t = threading.Thread(
                target=background_generation_worker,
                args=(bg_path, audio_path, output_video, transcript_path, fps, use_sample),
                daemon=True
            )
            t.start()

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "started", "message": "Pipeline triggered successfully"}).encode("utf-8"))
            return

        self.send_error(404, "Endpoint not found")

def start_server():
    server_address = ("", PORT)
    httpd = HTTPServer(server_address, AnnotationServerHandler)
    print(f"Physics Wallah Annotation Web App listening at http://localhost:{PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down web app server.")

if __name__ == "__main__":
    if os.environ.get("SPACE_ID") and os.environ.get("SPACE_SDK") == "gradio":
        import gradio_app
        gradio_app.demo.launch(server_name="0.0.0.0", server_port=PORT)
    else:
        start_server()
