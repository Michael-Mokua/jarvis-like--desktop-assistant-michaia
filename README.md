# Michaia - AI Personal Assistant

A sophisticated AI-powered personal assistant inspired by JARVIS, featuring voice control, smart command execution, and machine learning capabilities.

## Features

- 🎤 **Voice Control** - Wake word detection and natural voice commands
- 🤖 **AI Integration** - Gemini API for advanced natural language understanding
- 🎨 **Arc Reactor UI** - Futuristic animated interface
- 📁 **File Management** - Search, open, and organize files
- ⏰ **Timers & Alarms** - Thread-based timing with voice notifications
- 🔊 **System Control** - Volume, brightness, shutdown, restart
- 🧠 **Behavior Learning** - Tracks usage patterns and preferences locally
- 💻 **App Launcher** - Open and close applications
- 🌐 **Web Integration** - Search and browse the internet

## Installation

1. Install Python 3.10+
2. Install dependencies:
```bash
pip install -r michaia/requirements.txt
```

3. Configure your Gemini API key in `michaia/config.py`:
```python
GEMINI_API_KEY = "your-api-key-here"
USE_GEMINI_FALLBACK = True
```

## Usage

Run the application:
```bash
python main.py
```

### Voice Commands

- **System**: "increase volume", "set brightness to 80", "shutdown"
- **Apps**: "open chrome", "close spotify"
- **Files**: "open downloads folder", "search for document"
- **Time**: "what time is it", "set timer for 10 minutes"
- **Web**: "search for Python tutorials", "open youtube.com"
- **Conversation**: Any natural language question

## Project Structure

```
michaia/
├── main.py                    # Application entry point
├── michaia/
│   ├── config.py             # Configuration
│   ├── ai_engine.py          # AI/LLM integration
│   ├── voice_engine.py        # Speech recognition & TTS
│   ├── command_processor.py   # Command interpretation
│   ├── executor.py           # Command execution
│   ├── behavior_tracker.py   # Usage learning
│   ├── capabilities/         # Action modules
│   │   ├── app_launcher.py
│   │   ├── system_control.py
│   │   ├── file_manager.py
│   │   ├── timer_manager.py
│   │   └── brightness_control.py
│   └── ui/                   # CustomTkinter GUI
│       ├── main_window.py
│       └── styles.py
```

## Configuration

Edit `michaia/config.py` to customize:
- AI models (Ollama/Gemini)
- Voice settings (wake word, TTS voice)
- UI theme colors
- System preferences

## License

MIT License - See LICENSE file for details

## Credits

Built with:
- Google Gemini AI
- CustomTkinter
- SpeechRecognition
- pyttsx3
