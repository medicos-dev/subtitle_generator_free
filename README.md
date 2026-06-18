# OpenSubtitleAI 🎙️

<p align="center">
  <b>The Ultimate Fast Local AI Subtitle Generator</b><br>
  Works Offline • Supports Hinglish • Zero Setup • Free & Open Source
</p>

Are you looking for the best **automatic subtitle generator**? OpenSubtitleAI is a highly optimized, fully local offline AI video transcription tool built on the powerful **Faster-Whisper** engine. Whether you need a YouTube subtitle generator, an offline SRT generator, or a reliable Hinglish subtitle generator, OpenSubtitleAI delivers near real-time results directly on your machine.

![OpenSubtitleAI Banner](assets/banner.png)

## Why OpenSubtitleAI?
Unlike cloud-based subtitle generators, OpenSubtitleAI is 100% local, completely private, and totally free. No subscriptions, no data limits, and no internet required after the first launch.

- **Zero Setup Experience**: Double click `Launch.bat`. The app automatically downloads FFmpeg, sets up virtual environments, and downloads the AI model. No technical knowledge required!
- **Blazing Fast AI Transcription**: Powered by `faster-whisper-large-v3-turbo`. Transcribe videos up to 15x faster than real-time using your GPU.
- **Auto-Language Detection & Hinglish**: Perfect for multilingual content. Flawlessly transcribes mixed-language speech like Hinglish, Hindi, Bengali, Spanish, French, and English.
- **Multiple Formats**: The perfect **SRT generator**, **VTT generator**, **JSON transcript**, and **Plain Text transcript** tool.
- **Modern Gradio GUI**: Beautiful dark-mode interface with drag-and-drop support and a built-in diagnostic panel.

## Screenshots
![App GUI](assets/app_screenshot.png)

## Installation

We built OpenSubtitleAI to be accessible for everyone—from video editors to developers. Choose the method that works best for you:

### Method A: The 1-Click Portable ZIP (Recommended for Non-Technical Users)
1. Go to the [Releases](https://github.com/OpenSubtitleAI/OpenSubtitleAI/releases) tab.
2. Download **`OpenSubtitleAI-v1.0-win64.zip`**.
3. **Extract** the folder anywhere on your computer.
4. Open the extracted folder and double-click `OpenSubtitleAI.exe`. It will open instantly with zero setup required!

### Method B: The Python Bootstrapper (For Developers / Lightweight Download)
1. **Download** the ZIP of this repository source code.
2. **Extract** the folder anywhere on your computer.
3. **Double Click `Launch.bat`**.
4. The application will automatically verify your Python installation, seamlessly download FFmpeg, grab the AI models, and open the UI in your web browser.

## Supported Languages
OpenSubtitleAI natively detects and transcribes over 99 languages.
Top requests include:
- English
- Hindi Subtitles
- Hinglish Subtitle Generation
- Bengali
- Spanish
- French
- German
- Japanese

## Performance Benchmarks
Powered by **Faster-Whisper Large-V3-Turbo**:
- **RTX 2050 (4GB VRAM)**: ~15x Real-time (A 10-minute video transcribes in ~40 seconds)
- **CPU Only**: ~2-3x Real-time depending on your core count.

## Troubleshooting & Diagnostics
Having issues? Open the **Diagnostics & Settings** tab in the UI and click "Export Diagnostics". It will automatically gather your system information and crash logs into a zip file that you can attach to a GitHub Issue.

## Roadmap
OpenSubtitleAI is an actively maintained open-source project. Upcoming features:
- [ ] Speaker Diarization
- [ ] Subtitle Translation
- [ ] Karaoke Subtitles & ASS Styling
- [ ] YouTube Integration
- [ ] Batch Processing
- [ ] Built-in Subtitle Editor
- [ ] Local LLM Summaries

## Community & Contributing
We welcome contributions! Please see `CONTRIBUTING.md` and our `CODE_OF_CONDUCT.md`. Feel free to open a Feature Request or Bug Report using our automated Issue templates.

## License
OpenSubtitleAI is distributed under the MIT License. See `LICENSE` for more information.
