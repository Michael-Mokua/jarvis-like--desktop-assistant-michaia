"""
Configuration settings for Michaia Assistant
"""
import os
import json

class Config:
    """Configuration manager for Michaia"""
    
    # AI Settings
    OLLAMA_BASE_URL = "http://localhost:11434"
    OLLAMA_MODEL = "llama3.2"  # Default model, can be changed
    USE_GEMINI_FALLBACK = True
    GEMINI_API_KEY = "AIzaSyBugAWrS14eDWyqsexoBF-VYZ5oknkM9Pw"  # Provided by user
    
    # Voice Settings
    WAKE_WORD = "michaia"
    VOICE_RATE = 180  # Speech rate (words per minute)
    VOICE_VOLUME = 0.9  # Volume (0.0 to 1.0)
    VOICE_GENDER = "female"  # Preferred voice gender
    
    # UI Settings
    THEME = "dark"
    PRIMARY_COLOR = "#00D9FF"  # Cyan/blue glow
    SECONDARY_COLOR = "#0080FF"
    BACKGROUND_COLOR = "#0A0E27"
    WINDOW_WIDTH = 1000
    WINDOW_HEIGHT = 700
    TRANSPARENCY = 0.95
    
    # System Settings
    ENABLE_SYSTEM_CONTROL = True
    ENABLE_FILE_OPERATIONS = True
    ENABLE_WEB_SEARCH = True
    LOG_CONVERSATIONS = True
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ASSETS_DIR = os.path.join(BASE_DIR, "assets")
    LOGS_DIR = os.path.join(BASE_DIR, "logs")
    CONFIG_FILE = os.path.join(BASE_DIR, "user_config.json")
    
    @classmethod
    def load_user_config(cls):
        """Load user configuration from file"""
        if os.path.exists(cls.CONFIG_FILE):
            try:
                with open(cls.CONFIG_FILE, 'r') as f:
                    user_config = json.load(f)
                    for key, value in user_config.items():
                        if hasattr(cls, key):
                            setattr(cls, key, value)
            except Exception as e:
                print(f"Error loading config: {e}")
    
    @classmethod
    def save_user_config(cls):
        """Save user configuration to file"""
        config_data = {
            "OLLAMA_MODEL": cls.OLLAMA_MODEL,
            "USE_GEMINI_FALLBACK": cls.USE_GEMINI_FALLBACK,
            "GEMINI_API_KEY": cls.GEMINI_API_KEY,
            "WAKE_WORD": cls.WAKE_WORD,
            "VOICE_RATE": cls.VOICE_RATE,
            "VOICE_VOLUME": cls.VOICE_VOLUME,
            "PRIMARY_COLOR": cls.PRIMARY_COLOR,
        }
        try:
            os.makedirs(os.path.dirname(cls.CONFIG_FILE), exist_ok=True)
            with open(cls.CONFIG_FILE, 'w') as f:
                json.dump(config_data, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")

# Load user config on import
Config.load_user_config()
