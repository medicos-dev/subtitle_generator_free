import sys
import os
import traceback
import zipfile
import platform
import datetime

def handle_exception(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
        
    logs_dir = os.path.join(base_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    crash_log_path = os.path.join(logs_dir, "crash.log")
    
    with open(crash_log_path, "a") as f:
        f.write(f"\n--- CRASH REPORT: {datetime.datetime.now()} ---\n")
        traceback.print_exception(exc_type, exc_value, exc_traceback, file=f)
        
    print(f"\n[CRITICAL ERROR] An unexpected error occurred. Details written to {crash_log_path}")
    sys.__excepthook__(exc_type, exc_value, exc_traceback)

def setup_logging():
    sys.excepthook = handle_exception

def export_diagnostics():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
        
    outputs_dir = os.path.join(base_dir, "outputs")
    os.makedirs(outputs_dir, exist_ok=True)
    
    diag_zip = os.path.join(outputs_dir, f"diagnostics_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.zip")
    
    with zipfile.ZipFile(diag_zip, 'w') as zf:
        # Write sys info
        sys_info = f"OS: {platform.system()} {platform.release()}\nPython: {sys.version}\n"
        zf.writestr("system_info.txt", sys_info)
        
        # Add crash log if exists
        crash_log = os.path.join(base_dir, "logs", "crash.log")
        if os.path.exists(crash_log):
            zf.write(crash_log, arcname="crash.log")
            
    return diag_zip
