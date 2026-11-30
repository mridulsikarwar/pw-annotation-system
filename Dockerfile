FROM python:3.10-slim

# Install system dependencies including FFmpeg
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    fonts-dejavu-core \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Upgrade pip and install build dependencies
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Install CPU-only PyTorch with --extra-index-url so PyPI remains available for dependencies
RUN pip install --no-cache-dir torch --extra-index-url https://download.pytorch.org/whl/cpu

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download Whisper tiny model directly into cache for fast offline inference
RUN mkdir -p /root/.cache/whisper && \
    curl -sL -A "Mozilla/5.0" "https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9/tiny.pt" -o /root/.cache/whisper/tiny.pt

# Copy project files
COPY . .

# Set environment variables for Render memory safety
ENV RENDER=true
ENV PYTHONUNBUFFERED=1

# Expose ports
EXPOSE 8080
EXPOSE 7860

# Run web app
CMD ["python3", "app.py"]
