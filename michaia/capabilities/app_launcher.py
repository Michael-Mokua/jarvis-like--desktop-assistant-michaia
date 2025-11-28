"""
Application Launcher for Michaia
"""
import os
import subprocess
import psutil
from typing import Dict, List, Optional

class AppLauncher:
    """Handles application launching and management"""
    
    # Common application mappings
    APP_PATHS = {
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "google chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "firefox": r"C:\Program Files\Mozilla Firefox\firefox.exe",
        "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "microsoft edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "paint": "mspaint.exe",
        "explorer": "explorer.exe",
        "file explorer": "explorer.exe",
        "task manager": "taskmgr.exe",
        "cmd": "cmd.exe",
        "command prompt": "cmd.exe",
        "powershell": "powershell.exe",
        "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
        "excel": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
        "outlook": r"C:\Program Files\Microsoft Office\root\Office16\OUTLOOK.EXE",
        "vscode": r"C:\Users\{username}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        "visual studio code": r"C:\Users\{username}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        "spotify": r"C:\Users\{username}\AppData\Roaming\Spotify\Spotify.exe",
        "discord": r"C:\Users\{username}\AppData\Local\Discord\app-*\Discord.exe",
    }
    
    @staticmethod
    def open_application(app_name: str) -> Dict[str, any]:
        """
        Open an application by name
        
        Args:
            app_name: Name of the application
        
        Returns:
            Result dictionary
        """
        try:
            app_name_lower = app_name.lower().strip()
            
            # Check if it's in our known apps
            if app_name_lower in AppLauncher.APP_PATHS:
                app_path = AppLauncher.APP_PATHS[app_name_lower]
                
                # Replace {username} placeholder
                username = os.getenv('USERNAME')
                app_path = app_path.replace('{username}', username)
                
                # Handle wildcards for versioned apps
                if '*' in app_path:
                    import glob
                    matches = glob.glob(app_path)
                    if matches:
                        app_path = matches[0]
                    else:
                        return {"success": False, "message": f"Application not found: {app_name}"}
                
                # Check if file exists
                if os.path.exists(app_path):
                    subprocess.Popen([app_path])
                    return {"success": True, "message": f"Opened {app_name}"}
                else:
                    # Try to launch by name anyway
                    subprocess.Popen(app_path, shell=True)
                    return {"success": True, "message": f"Attempted to open {app_name}"}
            
            # Try to launch directly by name
            try:
                subprocess.Popen(app_name_lower, shell=True)
                return {"success": True, "message": f"Opened {app_name}"}
            except:
                # Try with .exe extension
                subprocess.Popen(f"{app_name_lower}.exe", shell=True)
                return {"success": True, "message": f"Opened {app_name}"}
        
        except Exception as e:
            return {"success": False, "message": f"Failed to open {app_name}: {str(e)}"}
    
    @staticmethod
    def close_application(app_name: str) -> Dict[str, any]:
        """
        Close an application by name
        
        Args:
            app_name: Name of the application
        
        Returns:
            Result dictionary
        """
        try:
            app_name_lower = app_name.lower().strip()
            closed = False
            
            # Find and terminate processes matching the app name
            for proc in psutil.process_iter(['name', 'exe']):
                try:
                    proc_name = proc.info['name'].lower()
                    
                    # Check if process name matches
                    if app_name_lower in proc_name or proc_name.startswith(app_name_lower):
                        proc.terminate()
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            if closed:
                return {"success": True, "message": f"Closed {app_name}"}
            else:
                return {"success": False, "message": f"Could not find running application: {app_name}"}
        
        except Exception as e:
            return {"success": False, "message": f"Failed to close {app_name}: {str(e)}"}
    
    @staticmethod
    def list_running_apps() -> Dict[str, any]:
        """
        List currently running applications
        
        Returns:
            Result dictionary with list of apps
        """
        try:
            apps = []
            seen = set()
            
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    name = proc.info['name']
                    if name not in seen and not name.startswith('System'):
                        apps.append({
                            "name": name,
                            "pid": proc.info['pid']
                        })
                        seen.add(name)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            return {
                "success": True,
                "apps": sorted(apps, key=lambda x: x['name'])
            }
        
        except Exception as e:
            return {"success": False, "message": f"Failed to list apps: {str(e)}"}
