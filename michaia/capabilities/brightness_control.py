"""
Screen Brightness Control for Windows
"""
import subprocess
from typing import Dict, Any

class BrightnessControl:
    """Controls screen brightness on Windows"""
    
    @staticmethod
    def set_brightness(level: int) -> Dict[str, Any]:
        """
        Set screen brightness
        
        Args:
            level: Brightness level (0-100)
            
        Returns:
            Result dictionary
        """
        try:
            if not (0 <= level <= 100):
                return {"success": False, "message": "Brightness must be between 0 and 100"}
            
            # Use PowerShell to set brightness via WMI
            ps_command = f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{level})"
            
            result = subprocess.run(
                ["powershell", "-Command", ps_command],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                return {"success": True, "message": f"Brightness set to {level}%"}
            else:
                return {"success": False, "message": f"Failed to set brightness: {result.stderr}"}
                
        except Exception as e:
            return {"success": False, "message": f"Failed to set brightness: {str(e)}"}
    
    @staticmethod
    def get_brightness() -> Dict[str, Any]:
        """Get current brightness level"""
        try:
            ps_command = "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness"
            
            result = subprocess.run(
                ["powershell", "-Command", ps_command],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                level = int(result.stdout.strip())
                return {"success": True, "level": level, "message": f"Current brightness: {level}%"}
            else:
                return {"success": False, "message": "Failed to get brightness"}
                
        except Exception as e:
            return {"success": False, "message": f"Failed to get brightness: {str(e)}"}
