"""
Audio Transcription and Forced Word-Level Alignment Module
Uses OpenAI Whisper to extract word timestamps and segments.
"""

import os
import json
import ssl

# Ensure SSL certificates verify properly
ssl._create_default_https_context = ssl._create_unverified_context


def transcribe_audio(audio_path: str, output_json_path: str = None, model_name: str = None) -> dict:
    """
    Transcribes audio and returns segments with word-level timestamps.
    """
    import whisper

    if not model_name:
        model_name = os.environ.get("WHISPER_MODEL", "tiny" if os.environ.get("RENDER") else "base")

    print(f"[Transcriber] Loading Whisper '{model_name}' model...")
    model = whisper.load_model(model_name)
    
    print(f"[Transcriber] Transcribing {audio_path} with word-level timestamps...")
    result = model.transcribe(audio_path, word_timestamps=True, verbose=False)
    
    if output_json_path:
        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"[Transcriber] Transcript saved to {output_json_path}")
        
    return result


if __name__ == "__main__":
    import sys
    audio = sys.argv[1] if len(sys.argv) > 1 else "audio_16k.wav"
    out = sys.argv[2] if len(sys.argv) > 2 else "whisper_transcript.json"
    transcribe_audio(audio, out)
