"""
System Control Capabilities for Michaia
"""
import os
import subprocess
import psutil
from typing import Optional, Dict

class SystemControl:
    """Handles system-level operations"""
    
    @staticmethod
    def set_volume(level: int) -> Dict[str, any]:
        """
        Set system volume
        
        Args:
            level: Volume level (0-100)
        
        Returns:
            Result dictionary with success status and message
        """
        try:
            level = max(0, min(100, level))  # Clamp to 0-100
            
            # Windows volume control using nircmd (if available) or powershell
            ps_command = f"(New-Object -ComObject WScript.Shell).SendKeys([char]174)"  # Volume down
            
            # Use PowerShell to set volume
            cmd = f'powershell -c "$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]173)"'
            
            # Alternative: use pycaw if available
            try:
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMasterVolumeLevelScalar(level / 100, None)
                
                return {"success": True, "message": f"Volume set to {level}%"}
            except ImportError:
                # Fallback to basic method
                return {"success": False, "message": "Volume control requires pycaw library. Install with: pip install pycaw"}
        
        except Exception as e:
            return {"success": False, "message": f"Failed to set volume: {str(e)}"}
    
    @staticmethod
    def adjust_volume(direction: str) -> Dict[str, any]:
        """
        Adjust volume up or down
        
        Args:
            direction: 'up' or 'down'
        
        Returns:
            Result dictionary
        """
        try:
            # Use PowerShell to send volume keys
            if direction == "up":
                key_code = 175  # Volume up
            else:
                key_code = 174  # Volume down
            
            cmd = f'powershell -c "$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]{key_code})"'
            subprocess.run(cmd, shell=True, check=True, capture_output=True)
            
            return {"success": True, "message": f"Volume adjusted {direction}"}
        
        except Exception as e:
            return {"success": False, "message": f"Failed to adjust volume: {str(e)}"}
    
    @staticmethod
    def shutdown(delay: int = 0) -> Dict[str, any]:
        """
        Shutdown the system
        
        Args:
            delay: Delay in seconds before shutdown
        
        Returns:
            Result dictionary
        """
        try:
            cmd = f"shutdown /s /t {delay}"
            subprocess.Popen(cmd, shell=True)
            return {"success": True, "message": f"System will shutdown in {delay} seconds"}
        except Exception as e:
            return {"success": False, "message": f"Failed to shutdown: {str(e)}"}
    
    @staticmethod
    def restart(delay: int = 0) -> Dict[str, any]:
        """
        Restart the system
        
        Args:
            delay: Delay in seconds before restart
        
        Returns:
            Result dictionary
        """
        try:
            cmd = f"shutdown /r /t {delay}"
            subprocess.Popen(cmd, shell=True)
            return {"success": True, "message": f"System will restart in {delay} seconds"}
        except Exception as e:
            return {"success": False, "message": f"Failed to restart: {str(e)}"}
    
    @staticmethod
    def sleep() -> Dict[str, any]:
        """
        Put system to sleep
        
        Returns:
            Result dictionary
        """
        try:
            cmd = "rundll32.exe powrprof.dll,SetSuspendState 0,1,0"
            subprocess.Popen(cmd, shell=True)
            return {"success": True, "message": "Putting system to sleep"}
        except Exception as e:
            return {"success": False, "message": f"Failed to sleep: {str(e)}"}
    
    @staticmethod
    def get_system_info() -> Dict[str, any]:
        """
        Get system information
        
        Returns:
            Dictionary with system stats
        """
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                "success": True,
                "cpu_usage": cpu_percent,
                "memory_total": memory.total,
                "memory_used": memory.used,
                "memory_percent": memory.percent,
                "disk_total": disk.total,
                "disk_used": disk.used,
                "disk_percent": disk.percent
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to get system info: {str(e)}"}
    
    @staticmethod
    def cancel_shutdown() -> Dict[str, any]:
        """
        Cancel scheduled shutdown/restart
        
        Returns:
            Result dictionary
        """
        try:
            cmd = "shutdown /a"
            subprocess.run(cmd, shell=True, check=True, capture_output=True)
            return {"success": True, "message": "Shutdown cancelled"}
        except Exception as e:
            return {"success": False, "message": f"Failed to cancel shutdown: {str(e)}"}
