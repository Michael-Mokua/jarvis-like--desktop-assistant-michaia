"""
UI Styles and Assets for Michaia
"""
from ..config import Config

class Styles:
    """Centralized styles for the application"""
    
    # Colors
    BACKGROUND = Config.BACKGROUND_COLOR
    PRIMARY = Config.PRIMARY_COLOR
    SECONDARY = Config.SECONDARY_COLOR
    TEXT_MAIN = "#FFFFFF"
    TEXT_DIM = "#A0A0A0"
    ERROR = "#FF4444"
    SUCCESS = "#00FF00"
    
    # Fonts
    FONT_FAMILY = "Roboto"  # Fallback to system default if not available
    HEADER_FONT = (FONT_FAMILY, 24, "bold")
    SUBHEADER_FONT = (FONT_FAMILY, 16)
    BODY_FONT = (FONT_FAMILY, 12)
    MONO_FONT = ("Consolas", 11)
    
    # Dimensions
    WINDOW_WIDTH = Config.WINDOW_WIDTH
    WINDOW_HEIGHT = Config.WINDOW_HEIGHT
    SIDEBAR_WIDTH = 200
    
    # CustomTkinter Theme
    CTK_THEME = {
        "color": {
            "window_bg_color": [BACKGROUND, BACKGROUND],
            "text_color": [TEXT_MAIN, TEXT_MAIN]
        }
    }
