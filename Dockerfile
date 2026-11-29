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

# Pre-download Whisper tiny model during Docker build so it is permanently cached in the image
RUN python3 -c "import whisper; whisper.load_model('tiny')"

# Copy project files
COPY . .

# Expose ports
EXPOSE 8080
EXPOSE 7860

# Run web app
CMD ["python3", "app.py"]
