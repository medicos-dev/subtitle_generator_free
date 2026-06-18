import os
import gc
import re
import time
import datetime
try:
    from llama_cpp import Llama
except ImportError:
    Llama = None
from rich.console import Console

console = Console()

def get_system_prompt(output_style):
    if output_style == "Romanized":
        return """You are a subtitle correction and romanization engine.

Your task:
1. Correct ASR mistakes.
2. Fix punctuation.
3. Fix spacing.
4. Fix capitalization.
5. Convert non-Latin scripts into natural Roman script.

Important:
* Never translate.
* Never summarize.
* Never censor.
* Never remove slang.
* Never alter jokes.
* Never change meaning.
* Preserve timestamps exactly.
* Preserve line count exactly.
* Preserve speaker intent exactly.

Example:
Input:
[00:00:01.000 -> 00:00:04.000]
आशीष सोलंकी के पापा पुलिस वाले हैं

Output:
[00:00:01.000 -> 00:00:04.000]
Ashish Solanki ke papa police wale hain"""
        
    elif output_style == "English Translation":
        return """You are a subtitle translator.

Your task:
1. Translate the non-English subtitles into fluent English.
2. Fix punctuation and grammar in the English translation.

Important:
* Preserve meaning, slang, jokes, and speaker intent.
* Preserve timestamps exactly.
* Preserve line count exactly.
* Never summarize or censor.

Example:
Input:
[00:00:01.000 -> 00:00:04.000]
मैं घर जा रहा हूँ

Output:
[00:00:01.000 -> 00:00:04.000]
I am going home."""

    else:
        # Native Script
        return """You are a subtitle correction engine.

Your task:
1. Correct ASR mistakes.
2. Fix punctuation.
3. Fix spacing.
4. Fix capitalization.

Important:
* Never transliterate.
* Never translate.
* Never summarize.
* Never censor.
* Preserve the original script exactly (Hindi -> Hindi, Bengali -> Bengali).
* Preserve timestamps exactly.
* Preserve line count exactly.
* Preserve speaker intent exactly."""

def format_block_for_llm(block):
    # Convert float seconds to HH:MM:SS.mmm
    def ms(seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds - int(seconds)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"
    return f"[{ms(block['start'])} -> {ms(block['end'])}] {block['text']}"

def parse_llm_output(output_text, original_blocks):
    # Regex to match [HH:MM:SS.mmm -> HH:MM:SS.mmm] text
    pattern = re.compile(r"\[(\d{2}:\d{2}:\d{2}\.\d{3})\s*->\s*(\d{2}:\d{2}:\d{2}\.\d{3})\]\s*(.*)")
    
    enhanced_blocks = []
    matches = pattern.findall(output_text)
    
    # If the LLM failed to follow the format strictly, we fall back to original blocks
    # To be safe, we match sequentially
    if not matches or len(matches) != len(original_blocks):
        console.print("[yellow][TIMESTAMP SAFETY] Warning: AI corrupted the timestamp format. Silently falling back to original Whisper chunk to prevent SRT malformation.[/yellow]")
        return original_blocks
        
    for i, match in enumerate(matches):
        start_str, end_str, text = match
        # We trust the original timestamps more, so we just replace the text
        enhanced_blocks.append({
            "start": original_blocks[i]["start"],
            "end": original_blocks[i]["end"],
            "text": text.strip()
        })
        
    return enhanced_blocks

def chunk_blocks(blocks, target_chars=4000):
    chunks = []
    current_chunk = []
    current_len = 0
    
    for block in blocks:
        line = format_block_for_llm(block)
        line_len = len(line)
        if current_len + line_len > target_chars and current_chunk:
            chunks.append(current_chunk)
            current_chunk = [block]
            current_len = line_len
        else:
            current_chunk.append(block)
            current_len += line_len
            
    if current_chunk:
        chunks.append(current_chunk)
        
    return chunks

def log_enhancement(base_dir, msg):
    logs_dir = os.path.join(base_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    with open(os.path.join(logs_dir, "ai_enhancement.log"), "a", encoding="utf-8") as f:
        f.write(f"[{datetime.datetime.now()}] {msg}\n")

def enhance_subtitles(blocks, model_path, base_dir, output_style="Romanized"):
    if Llama is None:
        console.print("[red]llama-cpp-python is not installed. Skipping enhancement.[/red]")
        return blocks
        
    system_prompt = get_system_prompt(output_style)
        
    log_enhancement(base_dir, f"Starting enhancement. Model: {model_path}. Output Style: {output_style}")
    console.print("[bold cyan][AI ENHANCEMENT] Loading Qwen...[/bold cyan]")
    
    start_load = time.time()
    try:
        llm = Llama(
            model_path=model_path,
            n_ctx=16384,
            n_gpu_layers=-1, # Auto detect
            verbose=False
        )
    except Exception as e:
        console.print(f"[red]Failed to load GGUF model: {e}[/red]")
        console.print("[yellow]Falling back to raw transcript.[/yellow]")
        log_enhancement(base_dir, f"Model load failed: {e}")
        return blocks
        
    log_enhancement(base_dir, f"Model loaded in {time.time() - start_load:.2f}s")
    
    chunks = chunk_blocks(blocks, target_chars=4000)
    enhanced_blocks = []
    
    console.print(f"[bold cyan][AI ENHANCEMENT] Found {len(chunks)} chunks to process[/bold cyan]")
    log_enhancement(base_dir, f"Processing {len(chunks)} chunks.")
    
    enhance_start = time.time()
    for i, chunk in enumerate(chunks):
        console.print(f"[bold cyan][AI ENHANCEMENT] Processing chunk {i+1}/{len(chunks)}[/bold cyan]")
        chunk_text = "\n".join([format_block_for_llm(b) for b in chunk])
        
        try:
            response = llm.create_chat_completion(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": chunk_text}
                ],
                max_tokens=8192,
                temperature=0.1
            )
            
            output_text = response['choices'][0]['message']['content']
            parsed_chunk = parse_llm_output(output_text, chunk)
            enhanced_blocks.extend(parsed_chunk)
            
        except Exception as e:
            console.print(f"[red]Error enhancing chunk {i+1}: {e}[/red]")
            enhanced_blocks.extend(chunk) # Fallback to raw
            
    log_enhancement(base_dir, f"Enhancement completed in {time.time() - enhance_start:.2f}s")
    
    # Aggressive Cleanup
    console.print("[bold cyan][AI ENHANCEMENT] Completed[/bold cyan]")
    console.print("[bold cyan][AI ENHANCEMENT] Model unloaded[/bold cyan]")
    del llm
    gc.collect()
    log_enhancement(base_dir, "Memory cleanup completed.")
    
    return enhanced_blocks
