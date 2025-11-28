"""
Voice Engine for Michaia - Handles speech recognition and text-to-speech
"""
import speech_recognition as sr
import pyttsx3
import threading
import queue
from typing import Optional, Callable
from .config import Config

class VoiceEngine:
    """Manages voice input/output for Michaia"""
    
    def __init__(self):
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Initialize text-to-speech
        self.tts_engine = pyttsx3.init()
        self._configure_tts()
        
        # State management
        self.is_listening = False
        self.is_speaking = False
        self.wake_word_active = False
        
        # Callbacks
        self.on_wake_word: Optional[Callable] = None
        self.on_command: Optional[Callable[[str], None]] = None
        self.on_listening_start: Optional[Callable] = None
        self.on_listening_end: Optional[Callable] = None
        
        # Threading
        self.listen_thread: Optional[threading.Thread] = None
        self.speech_queue = queue.Queue()
        self.tts_thread = threading.Thread(target=self._tts_worker, daemon=True)
        self.tts_thread.start()
        
        # Adjust for ambient noise
        self._calibrate_microphone()
    
    def _configure_tts(self):
        """Configure text-to-speech settings"""
        # Set voice properties
        voices = self.tts_engine.getProperty('voices')
        print(f"Found {len(voices)} voices.")
        
        # Try to find a female voice if preferred
        voice_set = False
        if Config.VOICE_GENDER == "female":
            for voice in voices:
                print(f"Checking voice: {voice.name}")
                if "female" in voice.name.lower() or "zira" in voice.name.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    print(f"Selected voice: {voice.name}")
                    voice_set = True
                    break
        
        if not voice_set:
            print("Using default voice.")
        
        # Set rate and volume
        self.tts_engine.setProperty('rate', Config.VOICE_RATE)
        self.tts_engine.setProperty('volume', Config.VOICE_VOLUME)
    
    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise"""
        try:
            with self.microphone as source:
                print("Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Microphone calibrated.")
        except Exception as e:
            print(f"Microphone calibration failed: {e}")
    
    def _tts_worker(self):
        """Worker thread for text-to-speech"""
        while True:
            text = self.speech_queue.get()
            if text is None:  # Shutdown signal
                break
            
            try:
                self.is_speaking = True
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"TTS error: {e}")
            finally:
                self.is_speaking = False
                self.speech_queue.task_done()
    
    def speak(self, text: str, interrupt: bool = False):
        """
        Speak text using text-to-speech
        
        Args:
            text: Text to speak
            interrupt: If True, clear queue and speak immediately
        """
        if interrupt:
            # Clear the queue
            while not self.speech_queue.empty():
                try:
                    self.speech_queue.get_nowait()
                except queue.Empty:
                    break
        
        self.speech_queue.put(text)
    
    def listen_once(self, timeout: int = 5) -> Optional[str]:
        """
        Listen for a single command
        
        Args:
            timeout: Maximum seconds to wait for speech
        
        Returns:
            Recognized text or None
        """
        try:
            with self.microphone as source:
                if self.on_listening_start:
                    self.on_listening_start()
                
                self.is_listening = True
                print("Listening...")
                
                # Listen for audio
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
                
                self.is_listening = False
                if self.on_listening_end:
                    self.on_listening_end()
                
                # Recognize speech
                print("Processing speech...")
                text = self.recognizer.recognize_google(audio)
                print(f"Recognized: {text}")
                
                return text
        
        except sr.WaitTimeoutError:
            print("Listening timeout")
            self.is_listening = False
            if self.on_listening_end:
                self.on_listening_end()
            return None
        
        except sr.UnknownValueError:
            print("Could not understand audio")
            self.is_listening = False
            if self.on_listening_end:
                self.on_listening_end()
            return None
        
        except Exception as e:
            print(f"Speech recognition error: {e}")
            self.is_listening = False
            if self.on_listening_end:
                self.on_listening_end()
            return None
    
    def _wake_word_listener(self):
        """Continuously listen for wake word"""
        print(f"Wake word detection active. Say '{Config.WAKE_WORD}' to activate.")
        
        while self.wake_word_active:
            try:
                with self.microphone as source:
                    # Listen for short phrases
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                    
                    try:
                        text = self.recognizer.recognize_google(audio).lower()
                        
                        # Check for wake word
                        if Config.WAKE_WORD.lower() in text:
                            print("Wake word detected!")
                            if self.on_wake_word:
                                self.on_wake_word()
                            
                            # Listen for command
                            command = self.listen_once(timeout=10)
                            if command and self.on_command:
                                self.on_command(command)
                    
                    except sr.UnknownValueError:
                        pass  # Ignore unrecognized audio
            
            except sr.WaitTimeoutError:
                pass  # Timeout is expected, continue listening
            
            except Exception as e:
                print(f"Wake word detection error: {e}")
    
    def start_wake_word_detection(self):
        """Start listening for wake word in background"""
        if not self.wake_word_active:
            self.wake_word_active = True
            self.listen_thread = threading.Thread(target=self._wake_word_listener, daemon=True)
            self.listen_thread.start()
            print("Wake word detection started")
    
    def stop_wake_word_detection(self):
        """Stop listening for wake word"""
        self.wake_word_active = False
        if self.listen_thread:
            self.listen_thread.join(timeout=2)
        print("Wake word detection stopped")
    
    def get_status(self) -> dict:
        """Get voice engine status"""
        return {
            "is_listening": self.is_listening,
            "is_speaking": self.is_speaking,
            "wake_word_active": self.wake_word_active,
            "queue_size": self.speech_queue.qsize()
        }
    
    def shutdown(self):
        """Shutdown voice engine"""
        self.stop_wake_word_detection()
        self.speech_queue.put(None)  # Signal TTS thread to stop
        self.tts_thread.join(timeout=2)
