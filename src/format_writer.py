import json
import os
from rich.console import Console

console = Console()

def format_time_srt(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millisecs = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"

def format_time_vtt(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millisecs = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:03d}"

def group_words_into_blocks(segments, max_duration=6.0, max_chars=80):
    blocks = []
    current_words = []
    current_start = 0.0
    
    for segment in segments:
        for word in segment.words:
            if not current_words:
                current_start = word.start
                current_words.append(word)
                continue
                
            duration = word.end - current_start
            text_length = sum(len(w.word) for w in current_words) + len(word.word)
            
            if duration > max_duration or text_length > max_chars:
                blocks.append({
                    "start": current_start,
                    "end": current_words[-1].end,
                    "text": "".join([w.word for w in current_words]).strip()
                })
                current_start = word.start
                current_words = [word]
            else:
                current_words.append(word)
                
    if current_words:
        blocks.append({
            "start": current_start,
            "end": current_words[-1].end,
            "text": "".join([w.word for w in current_words]).strip()
        })
        
    return blocks

def write_srt(blocks, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        for i, block in enumerate(blocks, start=1):
            start_str = format_time_srt(block["start"])
            end_str = format_time_srt(block["end"])
            text = block["text"]
            f.write(f"{i}\n{start_str} --> {end_str}\n{text}\n\n")

def write_vtt(blocks, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("WEBVTT\n\n")
        for block in blocks:
            start_str = format_time_vtt(block["start"])
            end_str = format_time_vtt(block["end"])
            text = block["text"]
            f.write(f"{start_str} --> {end_str}\n{text}\n\n")

def write_txt(blocks, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        for block in blocks:
            f.write(f'{block["text"]}\n')

def write_json(blocks, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(blocks, f, indent=4, ensure_ascii=False)

def write_subtitles_from_blocks(blocks, base_output_path, formats=None):
    if formats is None:
        formats = ["srt"]
        
    output_files = []
    try:
        for fmt in formats:
            fmt = fmt.lower()
            output_path = f"{base_output_path}.{fmt}"
            
            if fmt == "srt":
                write_srt(blocks, output_path)
            elif fmt == "vtt":
                write_vtt(blocks, output_path)
            elif fmt == "txt":
                write_txt(blocks, output_path)
            elif fmt == "json":
                write_json(blocks, output_path)
            else:
                console.print(f"[yellow]Unsupported format: {fmt}[/yellow]")
                continue
                
            console.print(f"[green]Saved {fmt.upper()} to:[/green] {output_path}")
            output_files.append(output_path)
            
        return output_files
    except Exception as e:
        console.print(f"[red]Error writing subtitle files: {e}[/red]")
        return []

def write_subtitles(segments, base_output_path, formats=None, max_duration=6.0, max_chars=80):
    console.print("[cyan]Generating optimal subtitle blocks...[/cyan]")
    blocks = group_words_into_blocks(segments, max_duration=max_duration, max_chars=max_chars)
    return write_subtitles_from_blocks(blocks, base_output_path, formats=formats)
