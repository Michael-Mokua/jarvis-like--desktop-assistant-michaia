"""
Behavior Tracker for Michaia - Learns from user behavior and preferences
"""
import json
import os
from datetime import datetime
from collections import defaultdict, Counter
from typing import Dict, List, Any

class BehaviorTracker:
    """Tracks user commands and learns patterns"""
    
    def __init__(self, data_file: str = "z:\\michaia\\user_data.json"):
        self.data_file = data_file
        self.data = self._load_data()
        
    def _load_data(self) -> Dict:
        """Load existing behavior data"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Failed to load behavior data: {e}")
        
        # Default structure
        return {
            "command_history": [],
            "command_counts": {},
            "app_usage": {},
            "time_patterns": {},
            "preferences": {},
            "last_commands": []
        }
    
    def _save_data(self):
        """Save behavior data to disk"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"Failed to save behavior data: {e}")
    
    def track_command(self, command_type: str, params: Dict[str, Any], success: bool = True):
        """
        Track a command execution
        
        Args:
            command_type: Type of command executed
            params: Command parameters
            success: Whether command succeeded
        """
        # Add to history
        entry = {
            "timestamp": datetime.now().isoformat(),
            "command": command_type,
            "params": params,
            "success": success,
            "hour": datetime.now().hour
        }
        
        self.data["command_history"].append(entry)
        
        # Keep last 1000 commands
        if len(self.data["command_history"]) > 1000:
            self.data["command_history"] = self.data["command_history"][-1000:]
        
        # Update counts
        if command_type not in self.data["command_counts"]:
            self.data["command_counts"][command_type] = 0
        self.data["command_counts"][command_type] += 1
        
        # Track app usage
        if command_type == "open_app" and "app_name" in params:
            app = params["app_name"]
            if app not in self.data["app_usage"]:
                self.data["app_usage"][app] = 0
            self.data["app_usage"][app] += 1
        
        # Track time patterns
        hour = str(datetime.now().hour)
        if hour not in self.data["time_patterns"]:
            self.data["time_patterns"][hour] = {}
        if command_type not in self.data["time_patterns"][hour]:
            self.data["time_patterns"][hour][command_type] = 0
        self.data["time_patterns"][hour][command_type] += 1
        
        # Track last commands for sequence learning
        self.data["last_commands"].append(command_type)
        if len(self.data["last_commands"]) > 10:
            self.data["last_commands"] = self.data["last_commands"][-10:]
        
        self._save_data()
    
    def get_frequent_commands(self, limit: int = 5) -> List[tuple]:
        """Get most frequently used commands"""
        sorted_commands = sorted(
            self.data["command_counts"].items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_commands[:limit]
    
    def get_frequent_apps(self, limit: int = 5) -> List[tuple]:
        """Get most frequently used apps"""
        sorted_apps = sorted(
            self.data["app_usage"].items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_apps[:limit]
    
    def get_time_patterns(self) -> Dict[str, List[str]]:
        """Get common commands by hour of day"""
        patterns = {}
        for hour, commands in self.data["time_patterns"].items():
            top_commands = sorted(commands.items(), key=lambda x: x[1], reverse=True)[:3]
            patterns[hour] = [cmd for cmd, _ in top_commands]
        return patterns
    
    def get_suggestions(self) -> List[str]:
        """Get AI suggestions based on context"""
        suggestions = []
        current_hour = str(datetime.now().hour)
        
        # Time-based suggestions
        if current_hour in self.data["time_patterns"]:
            hour_commands = self.data["time_patterns"][current_hour]
            top_cmd = max(hour_commands, key=hour_commands.get)
            suggestions.append(f"You often use '{top_cmd}' at this time")
        
        # Sequence suggestions
        if len(self.data["last_commands"]) >= 2:
            last_cmd = self.data["last_commands"][-1]
            # Simple pattern: what often comes after last command
            suggestions.append(f"After '{last_cmd}', you might want to...")
        
        return suggestions
    
    def set_preference(self, key: str, value: Any):
        """Store a user preference"""
        self.data["preferences"][key] = value
        self._save_data()
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Retrieve a user preference"""
        return self.data["preferences"].get(key, default)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get usage statistics"""
        return {
            "total_commands": len(self.data["command_history"]),
            "unique_commands": len(self.data["command_counts"]),
            "apps_used": len(self.data["app_usage"]),
            "most_used_command": self.get_frequent_commands(1)[0] if self.data["command_counts"] else None,
            "most_used_app": self.get_frequent_apps(1)[0] if self.data["app_usage"] else None
        }
