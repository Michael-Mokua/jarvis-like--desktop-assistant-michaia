"""
Main Window for Michaia Assistant
"""
import customtkinter as ctk
import threading
import time
import math
from datetime import datetime
from typing import Optional

from ..config import Config
from .styles import Styles
from ..voice_engine import VoiceEngine
from ..ai_engine import AIEngine
from ..command_processor import CommandProcessor

class MainWindow(ctk.CTk):
    """Main GUI Window"""
    
    def __init__(self, voice_engine: VoiceEngine, ai_engine: AIEngine, command_processor: CommandProcessor, executor=None, behavior_tracker=None):
        super().__init__()
        
        self.voice_engine = voice_engine
        self.ai_engine = ai_engine
        self.command_processor = command_processor
        self.executor = executor
        self.behavior_tracker = behavior_tracker
        
        # Configure window
        self.title("MICHAIA SYSTEM")
        self.geometry(f"{Styles.WINDOW_WIDTH}x{Styles.WINDOW_HEIGHT}")
        self.configure(fg_color=Styles.BACKGROUND)
        
        # Animation state
        self.reactor_active = False
        self.pulse_phase = 0
        self.circles = []
        
        # Setup UI
        self._setup_ui()
        
        # Start update loops
        self._start_updates()
        
        # Connect callbacks
        self._connect_callbacks()
        
        # Start animation
        self._animate_reactor()

    def _setup_ui(self):
        """Initialize UI components"""
        # Grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Sidebar (Control Panel)
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color="#05081c")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)
        
        # Arc Reactor Canvas
        self.reactor_canvas = ctk.CTkCanvas(
            self.sidebar, 
            width=200, 
            height=200, 
            bg="#05081c", 
            highlightthickness=0
        )
        self.reactor_canvas.grid(row=0, column=0, padx=25, pady=30)
        
        # Status Indicator
        self.status_label = ctk.CTkLabel(
            self.sidebar,
            text="SYSTEM ONLINE",
            font=("Orbitron", 14, "bold"), # Futuristic font if available, else fallback
            text_color=Styles.PRIMARY
        )
        self.status_label.grid(row=1, column=0, padx=20, pady=10)
        
        # System Stats (Placeholder)
        self.cpu_label = ctk.CTkLabel(self.sidebar, text="CPU: --%", font=Styles.MONO_FONT, text_color=Styles.TEXT_DIM)
        self.cpu_label.grid(row=2, column=0, padx=20, pady=5)
        
        self.mem_label = ctk.CTkLabel(self.sidebar, text="MEM: --%", font=Styles.MONO_FONT, text_color=Styles.TEXT_DIM)
        self.mem_label.grid(row=3, column=0, padx=20, pady=5)
        
        # Controls
        self.mic_btn = ctk.CTkButton(
            self.sidebar,
            text="VOICE INPUT",
            command=self._toggle_mic,
            fg_color=Styles.PRIMARY,
            hover_color=Styles.SECONDARY,
            font=("Roboto", 12, "bold"),
            corner_radius=20
        )
        self.mic_btn.grid(row=4, column=0, padx=20, pady=30)
        
        # Main Content Area
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_area.grid_rowconfigure(0, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)
        
        # Conversation Log
        self.chat_box = ctk.CTkTextbox(
            self.main_area,
            font=("Consolas", 12),
            fg_color="#0f1429",
            text_color=Styles.TEXT_MAIN,
            border_color=Styles.SECONDARY,
            border_width=1,
            corner_radius=10
        )
        self.chat_box.grid(row=0, column=0, sticky="nsew", pady=(0, 20))
        self.chat_box.insert("0.0", "MICHAIA PROTOCOL INITIATED...\nWaiting for input.\n")
        self.chat_box.configure(state="disabled")
        
        # Input Area
        self.input_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.input_frame.grid(row=1, column=0, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)
        
        self.input_entry = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Enter command override...",
            font=("Consolas", 12),
            fg_color="#0f1429",
            border_color=Styles.PRIMARY,
            height=40
        )
        self.input_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.input_entry.bind("<Return>", self._handle_text_input)
        
        self.send_btn = ctk.CTkButton(
            self.input_frame,
            text="EXECUTE",
            width=100,
            height=40,
            command=self._handle_send_click,
            fg_color=Styles.PRIMARY,
            hover_color=Styles.SECONDARY,
            font=("Roboto", 12, "bold")
        )
        self.send_btn.grid(row=0, column=1)

    def _draw_reactor(self, intensity=0):
        """Draw the Arc Reactor on canvas"""
        self.reactor_canvas.delete("all")
        cx, cy = 100, 100
        
        # Base color
        color = Styles.PRIMARY
        if intensity > 0.5:
            color = "#FFFFFF" # Flash white on high intensity
            
        # Outer ring
        self.reactor_canvas.create_oval(cx-80, cy-80, cx+80, cy+80, outline=Styles.SECONDARY, width=2)
        
        # Pulsing core
        pulse = 10 * math.sin(self.pulse_phase)
        r = 40 + pulse + (intensity * 20)
        
        # Core glow
        self.reactor_canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill=color, outline="")
        
        # Inner details
        self.reactor_canvas.create_oval(cx-30, cy-30, cx+30, cy+30, outline="#000000", width=3)
        self.reactor_canvas.create_polygon(cx, cy-70, cx+10, cy-50, cx-10, cy-50, fill=Styles.SECONDARY)
        self.reactor_canvas.create_polygon(cx, cy+70, cx+10, cy+50, cx-10, cy+50, fill=Styles.SECONDARY)
        self.reactor_canvas.create_polygon(cx-70, cy, cx-50, cy+10, cx-50, cy-10, fill=Styles.SECONDARY)
        self.reactor_canvas.create_polygon(cx+70, cy, cx+50, cy+10, cx+50, cy-10, fill=Styles.SECONDARY)

    def _animate_reactor(self):
        """Animation loop"""
        self.pulse_phase += 0.1
        
        # Determine intensity based on state
        intensity = 0
        if self.voice_engine.is_listening:
            intensity = 0.2 + (math.sin(self.pulse_phase * 2) * 0.1)
        elif self.voice_engine.is_speaking:
            intensity = 0.5 + (math.sin(self.pulse_phase * 5) * 0.3) # Fast flicker
            
        self._draw_reactor(intensity)
        self.after(50, self._animate_reactor)

    def _connect_callbacks(self):
        """Connect engine callbacks to UI updates"""
        # Voice Engine Callbacks
        self.voice_engine.on_listening_start = lambda: self._update_status("LISTENING...", Styles.SUCCESS)
        self.voice_engine.on_listening_end = lambda: self._update_status("PROCESSING...", Styles.SECONDARY)
        self.voice_engine.on_wake_word = lambda: self._add_log("Wake word detected!", "system")
        
        # We need to wrap the command processing to update UI
        original_on_command = self.voice_engine.on_command
        
        def on_command_wrapper(text):
            self._add_log(f"User: {text}", "user")
            
            # 1. Process Intent
            cmd_type, params, response = self.command_processor.process_command(text)
            
            # 2. Execute Command
            if self.executor:
                result = self.executor.execute(cmd_type, params)
                if result.get("success"):
                    self._add_log(f"System: {result.get('message')}", "system")
                    # Track successful command
                    if self.behavior_tracker:
                        self.behavior_tracker.track_command(cmd_type, params, True)
                else:
                    self._add_log(f"Error: {result.get('message')}", "error")
                    if self.behavior_tracker:
                        self.behavior_tracker.track_command(cmd_type, params, False)
            
            # 3. Respond
            if response:
                self._add_log(f"Michaia: {response}", "bot")
                self.voice_engine.speak(response)
            
            self._update_status("SYSTEM ONLINE", Styles.PRIMARY)
            
            if original_on_command:
                original_on_command(text)
                
        self.voice_engine.on_command = on_command_wrapper

    def _start_updates(self):
        """Start periodic UI updates"""
        self._update_stats()
        
    def _update_stats(self):
        """Update system stats"""
        # This would ideally come from SystemControl, but for UI speed we do it here or cache it
        # For now, just a placeholder update loop
        self.after(2000, self._update_stats)

    def _update_status(self, text, color):
        """Update status label safely"""
        self.status_label.configure(text=text, text_color=color)
        self.update_idletasks()

    def _add_log(self, text, source="system"):
        """Add text to chat box"""
        self.chat_box.configure(state="normal")
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = f"[{timestamp}] "
        
        tag = "text"
        if source == "user":
            prefix = f"\n> "
        elif source == "bot":
            prefix = f"\n[MICHAIA] "
        
        self.chat_box.insert("end", f"{prefix}{text}\n")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

    def _toggle_mic(self):
        """Toggle microphone state"""
        if self.voice_engine.wake_word_active:
            self.voice_engine.stop_wake_word_detection()
            self.mic_btn.configure(text="MIC OFFLINE", fg_color=Styles.ERROR)
            self._update_status("SYSTEM STANDBY", Styles.ERROR)
        else:
            self.voice_engine.start_wake_word_detection()
            self.mic_btn.configure(text="VOICE ACTIVE", fg_color=Styles.PRIMARY)
            self._update_status("SYSTEM ONLINE", Styles.PRIMARY)

    def _handle_text_input(self, event=None):
        """Handle text input submission"""
        text = self.input_entry.get()
        if text:
            self.input_entry.delete(0, "end")
            self.voice_engine.on_command(text) # Use the wrapper we defined

    def _handle_send_click(self):
        self._handle_text_input()

    def on_closing(self):
        """Cleanup on close"""
        self.voice_engine.shutdown()
        self.destroy()
