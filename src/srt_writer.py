import os
from rich.console import Console

console = Console()

def format_time(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millisecs = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"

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
            
            # If adding this word exceeds limits, push current block and start new
            if duration > max_duration or text_length > max_chars:
                # push block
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

def write_srt(segments, output_path):
    try:
        console.print("[cyan]Generating optimal subtitle blocks...[/cyan]")
        blocks = group_words_into_blocks(segments, max_duration=6.0, max_chars=80)
        
        with open(output_path, "w", encoding="utf-8") as f:
            for i, block in enumerate(blocks, start=1):
                start_str = format_time(block["start"])
                end_str = format_time(block["end"])
                text = block["text"]
                
                f.write(f"{i}\n")
                f.write(f"{start_str} --> {end_str}\n")
                f.write(f"{text}\n\n")
                
        console.print(f"[green]SRT successfully saved to:[/green] {output_path}")
        return True
    except Exception as e:
        console.print(f"[red]Error writing SRT file: {e}[/red]")
        return False
