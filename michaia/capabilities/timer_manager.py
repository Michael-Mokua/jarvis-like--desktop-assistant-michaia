"""
Timer and Alarm Manager for Michaia
"""
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Callable, Optional, List

class TimerManager:
    """Manages timers and alarms"""
    
    def __init__(self):
        self.timers: Dict[str, threading.Timer] = {}
        self.alarms: List[Dict] = []
        self.timer_callback: Optional[Callable] = None
        self.alarm_callback: Optional[Callable] = None
        self.next_timer_id = 1
        
    def set_timer(self, duration: int, unit: str = "seconds", message: str = "Timer finished") -> Dict[str, Any]:
        """
        Set a countdown timer
        
        Args:
            duration: Timer duration
            unit: Time unit (seconds, minutes, hours)
            message: Message to display when timer finishes
            
        Returns:
            Result dictionary
        """
        try:
            # Convert to seconds
            seconds = duration
            if unit == "minutes" or unit == "minute":
                seconds = duration * 60
            elif unit == "hours" or unit == "hour":
                seconds = duration * 3600
            
            timer_id = f"timer_{self.next_timer_id}"
            self.next_timer_id += 1
            
            def timer_complete():
                print(f"Timer {timer_id} complete: {message}")
                if self.timer_callback:
                    self.timer_callback(message)
                if timer_id in self.timers:
                    del self.timers[timer_id]
            
            timer = threading.Timer(seconds, timer_complete)
            timer.daemon = True
            timer.start()
            
            self.timers[timer_id] = timer
            
            return {
                "success": True,
                "message": f"Timer set for {duration} {unit}",
                "timer_id": timer_id,
                "duration_seconds": seconds
            }
            
        except Exception as e:
            return {"success": False, "message": f"Failed to set timer: {str(e)}"}
    
    def cancel_timer(self, timer_id: str) -> Dict[str, Any]:
        """Cancel a running timer"""
        try:
            if timer_id in self.timers:
                self.timers[timer_id].cancel()
                del self.timers[timer_id]
                return {"success": True, "message": f"Timer {timer_id} cancelled"}
            else:
                return {"success": False, "message": f"Timer {timer_id} not found"}
        except Exception as e:
            return {"success": False, "message": f"Failed to cancel timer: {str(e)}"}
    
    def list_timers(self) -> Dict[str, Any]:
        """List all active timers"""
        active_timers = [
            {"id": tid, "active": timer.is_alive()}
            for tid, timer in self.timers.items()
        ]
        
        return {
            "success": True,
            "timers": active_timers,
            "count": len(active_timers)
        }
    
    def set_alarm(self, target_time: str, message: str = "Alarm!") -> Dict[str, Any]:
        """
        Set an alarm for a specific time
        
        Args:
            target_time: Time in format "HH:MM" or "HH:MM:SS"
            message: Message to display when alarm triggers
            
        Returns:
            Result dictionary
        """
        try:
            # Parse target time
            time_parts = target_time.split(":")
            if len(time_parts) == 2:
                hour, minute = int(time_parts[0]), int(time_parts[1])
                second = 0
            elif len(time_parts) == 3:
                hour, minute, second = int(time_parts[0]), int(time_parts[1]), int(time_parts[2])
            else:
                return {"success": False, "message": "Invalid time format. Use HH:MM or HH:MM:SS"}
            
            # Calculate time until alarm
            now = datetime.now()
            alarm_time = now.replace(hour=hour, minute=minute, second=second, microsecond=0)
            
            # If time has passed today, set for tomorrow
            if alarm_time <= now:
                alarm_time += timedelta(days=1)
            
            delay_seconds = (alarm_time - now).total_seconds()
            
            def alarm_complete():
                print(f"Alarm triggered: {message}")
                if self.alarm_callback:
                    self.alarm_callback(message)
            
            timer = threading.Timer(delay_seconds, alarm_complete)
            timer.daemon = True
            timer.start()
            
            alarm_id = f"alarm_{len(self.alarms) + 1}"
            self.alarms.append({
                "id": alarm_id,
                "time": target_time,
                "message": message,
                "timer": timer
            })
            
            return {
                "success": True,
                "message": f"Alarm set for {alarm_time.strftime('%I:%M %p')}",
                "alarm_time": alarm_time.isoformat(),
"delay_seconds": delay_seconds
            }
            
        except Exception as e:
            return {"success": False, "message": f"Failed to set alarm: {str(e)}"}
    
    def cancel_all_timers(self) -> Dict[str, Any]:
        """Cancel all running timers"""
        count = 0
        for timer in self.timers.values():
            timer.cancel()
            count += 1
        self.timers.clear()
        
        return {"success": True, "message": f"Cancelled {count} timers"}
