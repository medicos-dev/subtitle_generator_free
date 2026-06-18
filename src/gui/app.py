import os
import gradio as gr
import torch
import psutil
import importlib.util
from src.utils import ensure_directories, check_ffmpeg, get_device_info, clear_temp_folder
from src.audio_extractor import extract_audio
from src.transcriber import transcribe_audio
from src.format_writer import group_words_into_blocks, write_txt, write_subtitles_from_blocks
from src.utils_logging import export_diagnostics
from src.ai.model_manager import setup_llm, get_model_status
from src.ai.subtitle_enhancer import enhance_subtitles

def process_video(video_path, formats, target_lang, output_style, beam_size, vad_filter, word_timestamps, max_duration, max_chars, enable_ai, whisper_model, progress=gr.Progress()):
    if not video_path:
        return "Please upload a video file.", None
        
    if not formats:
        formats = ["srt"]

    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    models_dir = os.path.join(base_dir, "models", "whisper")
    temp_dir = os.path.join(base_dir, "temp")
    
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)
    
    progress(0.1, desc="Checking FFmpeg...")
    if not check_ffmpeg():
        return "Error: FFmpeg is not installed or accessible. Please install FFmpeg.", None
        
    device, compute_type = get_device_info()
    
    video_dir = os.path.dirname(video_path)
    video_basename = os.path.basename(video_path)
    video_name, _ = os.path.splitext(video_basename)
    
    temp_audio_path = os.path.join(temp_dir, f"{video_name}.wav")
    base_output_path = os.path.join(video_dir, video_name)
    
    progress(0.2, desc="Extracting Audio...")
    success = extract_audio(video_path, temp_audio_path)
    if not success:
        return "Error: Failed to extract audio from the video.", None
        
    progress(0.4, desc="Loading Model...")
    
    lang_code = None
    if target_lang == "Hindi": lang_code = "hi"
    elif target_lang == "Bengali": lang_code = "bn"
    elif target_lang == "Urdu": lang_code = "ur"
    elif target_lang == "English": lang_code = "en"
    elif target_lang == "Spanish": lang_code = "es"
    elif target_lang == "French": lang_code = "fr"
    
    segments, info = transcribe_audio(
        temp_audio_path, 
        models_dir, 
        device, 
        compute_type,
        whisper_model_size=whisper_model,
        language=lang_code,
        beam_size=beam_size,
        vad_filter=vad_filter,
        word_timestamps=word_timestamps
    )
    if segments is None:
        clear_temp_folder(temp_dir)
        return "Error: Transcription failed.", None
        
    progress(0.5, desc=f"Transcribing... (Detected: {info.language})")
    
    blocks = group_words_into_blocks(segments, max_duration=max_duration, max_chars=max_chars)
    output_files = []
    
    if enable_ai:
        progress(0.7, desc="Enhancing Subtitles with AI...")
        
        raw_txt_path = f"{base_output_path}_raw.txt"
        write_txt(blocks, raw_txt_path)
        output_files.append(raw_txt_path)
        
        model_path = setup_llm(base_dir, progress=progress)
        if model_path:
            blocks = enhance_subtitles(blocks, model_path, base_dir, output_style=output_style)
            
            enhanced_txt_path = f"{base_output_path}_enhanced.txt"
            write_txt(blocks, enhanced_txt_path)
            output_files.append(enhanced_txt_path)
    
    generated_files = write_subtitles_from_blocks(blocks, base_output_path, formats=formats)
    output_files.extend(generated_files)
    
    clear_temp_folder(temp_dir)
    progress(1.0, desc="Done!")
    
    final_logs = f"Successfully generated {len(output_files)} files.\n"
    for f in output_files:
        final_logs += f"Saved: {f}\n"
    
    return final_logs, output_files

def handle_export_diagnostics():
    zip_path = export_diagnostics()
    return f"Diagnostics exported to: {zip_path}", zip_path

def get_system_stats():
    stats = []
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ai_status = get_model_status(base_dir)
    stats.append(f"AI Enhancement Model (Qwen2.5-7B): {ai_status}")
    stats.append("")
    
    ram = psutil.virtual_memory()
    stats.append(f"System RAM: {ram.total / (1024**3):.2f} GB ({ram.percent}% used)")
    
    if torch.cuda.is_available():
        stats.append(f"CUDA Available: Yes")
        stats.append(f"CUDA Version: {torch.version.cuda}")
        stats.append(f"Active GPU: {torch.cuda.get_device_name(0)}")
        
        t = torch.cuda.get_device_properties(0).total_memory
        r = torch.cuda.memory_reserved(0)
        a = torch.cuda.memory_allocated(0)
        
        stats.append(f"VRAM Total: {t / (1024**3):.2f} GB")
        stats.append(f"VRAM Reserved: {r / (1024**3):.2f} GB")
        stats.append(f"VRAM Allocated: {a / (1024**3):.2f} GB")
        stats.append(f"Transcription Device: cuda (float16)")
    else:
        stats.append("CUDA Available: No")
        stats.append("Transcription Device: cpu (int8)")
        
    return "\n".join(stats)

def create_ui():
    with gr.Blocks(title="OpenSubtitleAI") as demo:
        gr.Markdown(
            """
            # 🎙️ OpenSubtitleAI
            **Fast Local AI Subtitle Generator** | *Works Offline • Supports Hinglish • Free & Open Source*
            """
        )
        
        with gr.Tabs():
            with gr.TabItem("Generator"):
                with gr.Row():
                    with gr.Column(scale=1):
                        video_input = gr.Video(label="Drag & Drop Video", format="mp4")
                        lang_input = gr.Dropdown(
                            choices=["Auto-Detect", "English", "Hindi", "Bengali", "Urdu", "Spanish", "French"], 
                            value="Auto-Detect", 
                            label="Target Language (Leave Auto for Mixed/Regional)"
                        )
                        output_style = gr.Dropdown(
                            choices=["Native Script", "Romanized", "English Translation"],
                            value="Romanized",
                            label="Output Style",
                            info="Native Script: Keeps original language script. Romanized: Converts Hindi/Bengali/Urdu into readable Latin script. English Translation: Converts subtitles into English."
                        )
                        format_checkboxes = gr.CheckboxGroup(
                            choices=["srt", "vtt", "txt", "json"],
                            value=["srt"],
                            label="Export Formats"
                        )
                        
                        with gr.Accordion("AI Subtitle Enhancement", open=True):
                            has_llama = importlib.util.find_spec("llama_cpp") is not None
                            if has_llama:
                                gr.Markdown("Uses Local Qwen2.5-7B GGUF Model to perfectly fix punctuation, grammar, and OCR mistakes without translating the audio.")
                                enable_ai = gr.Checkbox(value=True, label="☑ Enable AI Enhancement")
                            else:
                                gr.Markdown("⚠️ **Qwen enhancement unavailable.** `llama-cpp-python` not installed. Run `install_llama_cpp.py` for instructions.")
                                enable_ai = gr.Checkbox(value=False, label="☑ Enable AI Enhancement (Requires llama-cpp-python)", interactive=False)
                        
                        with gr.Accordion("Advanced Settings", open=False):
                            whisper_model = gr.Dropdown(
                                choices=["tiny", "base", "small", "medium", "large-v3", "large-v3-turbo"],
                                value="large-v3-turbo",
                                label="Whisper Model"
                            )
                            beam_size = gr.Slider(minimum=1, maximum=10, value=5, step=1, label="Beam Size (Accuracy)")
                            vad_filter = gr.Checkbox(value=True, label="Enable VAD Filter (Removes silence)")
                            word_timestamps = gr.Checkbox(value=True, label="Enable Word-level Timestamps")
                            max_duration = gr.Slider(minimum=1.0, maximum=15.0, value=6.0, step=0.5, label="Max Subtitle Duration (s)")
                            max_chars = gr.Slider(minimum=20, maximum=120, value=80, step=1, label="Max Characters Per Line")

                        generate_btn = gr.Button("🚀 Generate Subtitles", variant="primary")
                        
                    with gr.Column(scale=2):
                        status_output = gr.TextArea(label="Status & Logs", interactive=False, lines=10)
                        file_output = gr.File(label="Download Subtitles")
                        
                generate_btn.click(
                    fn=process_video,
                    inputs=[video_input, format_checkboxes, lang_input, output_style, beam_size, vad_filter, word_timestamps, max_duration, max_chars, enable_ai, whisper_model],
                    outputs=[status_output, file_output]
                )
                
            with gr.TabItem("Diagnostics & Settings"):
                gr.Markdown("### Hardware Diagnostics")
                
                sys_stats = gr.TextArea(value=get_system_stats(), label="Live System Info", interactive=False, lines=10)
                refresh_btn = gr.Button("Refresh Hardware Stats")
                refresh_btn.click(fn=get_system_stats, outputs=[sys_stats])
                
                gr.Markdown("### Application Health")
                export_diag_btn = gr.Button("Export Diagnostics (Crash Logs & Sys Info)")
                diag_status = gr.Textbox(label="Status Logs", interactive=False)
                diag_file = gr.File(label="Diagnostics Zip")
                
                export_diag_btn.click(
                    fn=handle_export_diagnostics,
                    inputs=[],
                    outputs=[diag_status, diag_file]
                )
                
    return demo
