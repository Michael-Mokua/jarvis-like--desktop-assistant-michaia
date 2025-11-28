import sys
import os
import traceback
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def log_error(e):
    try:
        with open("z:\\michaia\\launch.log", "w") as log_file:
            log_file.write(f"CRITICAL ERROR: {e}\n")
            traceback.print_exc(file=log_file)
    except:
        pass

try:
    import customtkinter as ctk
    from michaia.config import Config
    from michaia.voice_engine import VoiceEngine
    from michaia.ai_engine import AIEngine
    from michaia.command_processor import CommandProcessor
    from michaia.ui import MainWindow
except Exception as e:
    log_error(e)
    sys.exit(1)

def main():
    # Redirect stdout to log file
    import sys
    log_file = open("z:\\michaia\\michaia.log", "a")
    sys.stdout = log_file
    sys.stderr = log_file
    
    try:
        print(f"\n{'='*50}")
        print(f"Michaia Started: {datetime.now()}")
        print(f"{'='*50}\n")
        
        # Initialize Configuration
        ctk.set_appearance_mode(Config.THEME)
        ctk.set_default_color_theme("blue")
        
        print("Initializing Michaia Engines...")
        
        # Initialize Engines
        ai_engine = AIEngine()
        voice_engine = VoiceEngine()
        command_processor = CommandProcessor(ai_engine)
        
        # Initialize Executor with voice engine for timer callbacks
        from michaia.executor import CommandExecutor
        executor = CommandExecutor(voice_engine)
        
        # Initialize Behavior Tracker
        from michaia.behavior_tracker import BehaviorTracker
        behavior_tracker = BehaviorTracker()
        
        # Start Wake Word Detection
        voice_engine.start_wake_word_detection()
        
        # Initialize UI
        print("Initializing UI...")
        app = MainWindow(voice_engine, ai_engine, command_processor, executor, behavior_tracker)
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        
        print("System Ready.")
        sys.stdout.flush()
        
        # Reset stdout for GUI
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
        
        app.mainloop()
    except Exception as e:
        log_error(e)
    finally:
        if log_file and not log_file.closed:
            log_file.close()


if __name__ == "__main__":
    main()
