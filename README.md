# Local SRT Generator

A standalone desktop CLI tool to automatically extract audio from videos, transcribe it locally using Faster-Whisper, detect languages automatically, and generate a high-quality `.srt` file.

## Features
- **Fully Local**: Transcription runs entirely on your machine.
- **Auto Model Download**: Downloads the `faster-whisper-large-v3-turbo` model automatically on the first run, directly into the `models/whisper/` directory.
- **GPU Acceleration**: Automatically detects NVIDIA GPUs for faster transcription (CUDA float16). Falls back to CPU (int8) if no GPU is found.
- **High-Quality Subtitles**: Subtitles are optimized for readability (1-2 lines, 3-7 seconds) using word-level timestamps and VAD filtering.
- **Multilingual & Mixed-Language**: Automatically detects language and maintains mixed-language speech (e.g., Hinglish) perfectly.

## Requirements
- Python 3.10+
- FFmpeg installed and accessible in the system PATH.

## Installation
1. Clone or download this project.
2. Install FFmpeg if not already installed.
3. Run `launch_srt.bat`. It will automatically install all Python dependencies from `requirements.txt`.

## Usage
1. Double click `launch_srt.bat`.
2. Paste the absolute path to your video file when prompted.
3. Wait for the processing to finish. The generated `.srt` file will be saved in the exact same directory as your input video.

## Roadmap (Future Ready)
The architecture supports future enhancements without major rewrites:
- ASS subtitle export
- Karaoke-style subtitles
- Translation
- Speaker Diarization
- Burned-in subtitles
