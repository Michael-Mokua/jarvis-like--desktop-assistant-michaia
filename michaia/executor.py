"""
Command Executor for Michaia
Executes actions based on processed commands
"""
from typing import Dict, Any, Optional
from .capabilities.app_launcher import AppLauncher
from .capabilities.system_control import SystemControl
from .capabilities.file_manager import FileManager
from .capabilities.timer_manager import TimerManager
from .capabilities.brightness_control import BrightnessControl

class CommandExecutor:
    """Executes commands using available capabilities"""
    
    def __init__(self, voice_engine=None):
        self.timer_manager = TimerManager()
        
        # Set callbacks for timer notifications
        if voice_engine:
            self.timer_manager.timer_callback = lambda msg: voice_engine.speak(msg, interrupt=True)
            self.timer_manager.alarm_callback = lambda msg: voice_engine.speak(msg, interrupt=True)
        
    def execute(self, command_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a command"""
        try:
            # System Control
            if command_type == "volume_set":
                return SystemControl.set_volume(params.get("level", 50))
            
            elif command_type == "volume_up":
                return SystemControl.adjust_volume("up")
           
            elif command_type == "volume_down":
                return SystemControl.adjust_volume("down")
            
            elif command_type == "brightness_set":
                return BrightnessControl.set_brightness(params.get("level", 50))
            
            elif command_type == "brightness_up":
                current = BrightnessControl.get_brightness()
                if current.get("success"):
                    new_level = min(100, current.get("level", 50) + 10)
                    return BrightnessControl.set_brightness(new_level)
                return {"success": False, "message": "Could not get current brightness"}
            
            elif command_type == "brightness_down":
                current = BrightnessControl.get_brightness()
                if current.get("success"):
                    new_level = max(0, current.get("level", 50) - 10)
                    return BrightnessControl.set_brightness(new_level)
                return {"success": False, "message": "Could not get current brightness"}
            
            elif command_type == "shutdown":
                return SystemControl.shutdown(delay=60)
            
            elif command_type == "restart":
                return SystemControl.restart(delay=60)
            
            elif command_type == "sleep":
                return SystemControl.sleep()
            
            elif command_type == "system_status":
                return SystemControl.get_system_info()
            
            # App Control
            elif command_type == "open_app":
                return AppLauncher.open_application(params.get("app_name", ""))
            
            elif command_type == "close_app":
                return AppLauncher.close_application(params.get("app_name", ""))
            
            # File Operations
            elif command_type == "search_files":
                return FileManager.search_files(params.get("query", ""))
            
            elif command_type == "open_file":
                return FileManager.open_file(params.get("filename", ""))
            
            elif command_type == "create_folder":
                return FileManager.create_folder(params.get("folder_name", ""))
            
            elif command_type == "open_folder":
                folder_name = params.get("folder_name", "")
                return FileManager.open_folder(folder_name)
            
            # Timer/Alarm
            elif command_type == "set_timer":
                duration = params.get("duration", 0)
                unit = params.get("unit", "seconds")
                return self.timer_manager.set_timer(duration, unit)
            
            elif command_type == "set_reminder":
                # For now, treat reminders as alarms
                message = params.get("message", "Reminder!")
                return {"success": True, "message": f"Reminder noted: {message}"}
            
            # Web Operations
            elif command_type == "web_search":
                import webbrowser
                query = params.get("query", "")
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return {"success": True, "message": f"Searching web for {query}"}
            
            elif command_type == "open_website":
                import webbrowser
                url = params.get("url", "")
                if not url.startswith("http"):
                    url = "https://" + url
                webbrowser.open(url)
                return {"success": True, "message": f"Opening {url}"}
            
            # Information
            elif command_type == "time":
                from datetime import datetime
                current_time = datetime.now().strftime('%I:%M %p')
                return {"success": True, "message": f"Current time: {current_time}"}
            
            elif command_type == "date":
                from datetime import datetime
                current_date = datetime.now().strftime('%A, %B %d, %Y')
                return {"success": True, "message": f"Today is {current_date}"}
            
            return {"success": True, "message": "Command processed"}
            
        except Exception as e:
            return {"success": False, "message": f"Execution failed: {str(e)}"}
