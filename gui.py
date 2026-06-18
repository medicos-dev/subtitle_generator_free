import os
import sys

# Ensure src module is discoverable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.setup.bootstrap import run_bootstrap
from src.utils_logging import setup_logging

if __name__ == "__main__":
    setup_logging()
    
    # Auto-download FFmpeg, models, verify env
    run_bootstrap() 

    # Only import UI after bootstrap ensures dependencies exist
    from src.gui.app import create_ui
    app = create_ui()
    
    # Launch in browser automatically
    import gradio as gr
    app.launch(inbrowser=True, prevent_thread_lock=False, theme=gr.themes.Soft(primary_hue="blue"))
