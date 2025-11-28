"""
Command Processor for Michaia - Interprets and executes user commands
"""
import re
from typing import Optional, Dict, Any, Tuple
from .ai_engine import AIEngine

class CommandProcessor:
    """Processes user commands and determines appropriate actions"""
    
    def __init__(self, ai_engine: AIEngine):
        self.ai_engine = ai_engine
        self.command_patterns = self._build_command_patterns()
    
    def _build_command_patterns(self) -> Dict[str, list]:
        """Build regex patterns for command recognition"""
        return {
            # System control
            "volume_set": [
                r"set volume to (\d+)",
                r"volume (\d+)",
                r"change volume to (\d+)"
            ],
            "volume_up": [
                r"(increase|raise|turn up|louder) (the )?volume",
                r"volume up"
            ],
            "volume_down": [
                r"(decrease|lower|turn down|quieter) (the )?volume",
                r"volume down"
            ],
            "brightness_set": [
                r"set brightness to (\d+)",
                r"brightness (\d+)",
                r"change brightness to (\d+)",
                r"(increase|decrease) brightness to (\d+)"
            ],
            "shutdown": [
                r"shut ?down( the)? (computer|system|pc)",
                r"turn off (the )?(computer|system|pc)"
            ],
            "restart": [
                r"restart( the)? (computer|system|pc)",
                r"reboot( the)? (computer|system|pc)"
            ],
            "sleep": [
                r"(go to )?sleep( mode)?",
                r"put (the )?(computer|system) to sleep"
            ],
            
            # Application control
            "open_app": [
                r"open ([a-zA-Z0-9 ]+)",
                r"launch ([a-zA-Z0-9 ]+)",
                r"start ([a-zA-Z0-9 ]+)"
            ],
            "close_app": [
                r"close ([a-zA-Z0-9 ]+)",
                r"quit ([a-zA-Z0-9 ]+)",
                r"exit ([a-zA-Z0-9 ]+)"
            ],
            
            # File operations
            "search_files": [
                r"(find|search|locate)( for)? files? (named |called )?(.+)",
                r"where is (.+)"
            ],
            "open_file": [
                r"open (the )?file (.+)",
            ],
            "create_folder": [
                r"create (a )?folder (named |called )?(.+)",
                r"make (a )?folder (named |called )?(.+)"
            ],
            "open_folder": [
                r"open (the )?(.+) folder",
                r"show me (the )?(.+) folder",
                r"go to (.+) folder"
            ],
            
            # Web operations
            "web_search": [
                r"search (for |the web for )?(.+)",
                r"google (.+)",
                r"look up (.+)"
            ],
            "open_website": [
                r"open (the )?website (.+)",
                r"go to (.+\.(com|org|net|io))"
            ],
            
            # Productivity
            "set_timer": [
                r"set (a )?timer for (\d+) (second|minute|hour)s?",
                r"timer (\d+) (second|minute|hour)s?"
            ],
            
            # Information
            "time": [
                r"what time is it",
                r"what'?s the time",
                r"tell me the time",
                r"current time"
            ],
            "date": [
                r"what'?s (the )?date",
                r"what day is it",
                r"today'?s date",
                r"what'?s today"
            ],
            
            # System info
            "system_status": [
                r"system status",
                r"how'?s (the )?system",
                r"system info(rmation)?"
            ],
            
            # Assistant control
            "stop_listening": [
                r"stop listening",
                r"that'?s all",
                r"never mind"
            ],
            "help": [
                r"help",
                r"what can you do",
                r"capabilities"
            ]
        }
    
    def process_command(self, user_input: str) -> Tuple[str, Dict[str, Any], Optional[str]]:
        """Process user command and determine action"""
        user_input_lower = user_input.lower().strip()
        
        # Try pattern matching first
        for command_type, patterns in self.command_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, user_input_lower)
                if match:
                    params = self._extract_parameters(command_type, match)
                    ai_response = self._get_contextual_response(command_type, params, user_input)
                    return command_type, params, ai_response
        
        # Fallback to general conversation with AI
        ai_response = self.ai_engine.get_response(user_input)
        return "conversation", {}, ai_response
    
    def _extract_parameters(self, command_type: str, match: re.Match) -> Dict[str, Any]:
        """Extract parameters from regex match"""
        params = {}
        
        if command_type == "volume_set":
            params["level"] = int(match.group(1))
        
        elif command_type == "brightness_set":
            # Handle different pattern groups
            for i in range(1, match.lastindex + 1):
                val = match.group(i)
                if val and val.isdigit():
                    params["level"] = int(val)
                    break
        
        elif command_type in ["open_app", "close_app"]:
            params["app_name"] = match.group(1).strip()
        
        elif command_type == "search_files":
            params["query"] = match.group(4) if match.lastindex >= 4 else match.group(1)
        
        elif command_type == "open_file":
            params["filename"] = match.group(2).strip()
        
        elif command_type == "create_folder":
            params["folder_name"] = match.group(3).strip()
       
        elif command_type == "open_folder":
            if match.lastindex >= 2:
                params["folder_name"] = match.group(2).strip() if match.group(2) else match.group(1).strip()
        
        elif command_type == "web_search":
            params["query"] = match.group(2).strip()
        
        elif command_type == "open_website":
            params["url"] = match.group(2).strip()
        
        elif command_type == "set_timer":
            params["duration"] = int(match.group(2))
            params["unit"] = match.group(3)
        
        return params
    
    def _get_contextual_response(self, command_type: str, params: Dict[str, Any], user_input: str) -> str:
        """Get AI response with command context"""
        from datetime import datetime
        
        simple_responses = {
            "volume_up": "Increasing volume.",
            "volume_down": "Decreasing volume.",
            "brightness_up": "Increasing brightness.",
            "brightness_down": "Decreasing brightness.",
            "time": f"It's {datetime.now().strftime('%I:%M %p')}.",
            "date": f"Today is {datetime.now().strftime('%A, %B %d, %Y')}.",
            "stop_listening": "Understood. I'll stop listening now.",
        }
        
        if command_type in simple_responses:
            return simple_responses[command_type]
        
        # For complex commands, get AI response
        context = {
            "command_type": command_type,
            "parameters": str(params)
        }
        prompt = f"The user said: '{user_input}'. I'm about to {command_type} with parameters {params}. Provide a brief, natural confirmation."
        return self.ai_engine.get_response(prompt, context)
