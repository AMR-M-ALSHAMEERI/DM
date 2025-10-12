"""
Fallback icon system for the downloader application.
This avoids the complex Base64 encoding that might be causing issues.
"""

import tkinter as tk
import os
from typing import Tuple, Dict, Optional

# Cache for created icons
_icon_cache = {}

def get_colored_square(size: Tuple[int, int], color: str = "blue") -> tk.PhotoImage:
    """Create a simple colored square icon with the specified size and color."""
    width, height = size
    
    # Check if the icon is already in cache
    cache_key = f"{color}_{width}x{height}"
    if cache_key in _icon_cache:
        return _icon_cache[cache_key]
    
    # Create a new icon using a more reliable method
    image = tk.PhotoImage(width=width, height=height)
    
    # Fill rectangle with color using a simpler approach
    for x in range(width):
        for y in range(height):
            image.put(color, (x, y))
    
    # Cache the icon
    _icon_cache[cache_key] = image
    return image

def get_icon(name: str, size: Optional[Tuple[int, int]] = None) -> tk.PhotoImage:
    """Get a simple colored icon based on the name."""
    if size is None:
        size = (16, 16)
    
    # Define color scheme using HEX RGB values (well-supported format)
    color_map = {
        "app_icon": "#4287f5",     # blue
        "download": "#4caf50",     # green
        "file": "#9e9e9e",         # gray
        "folder": "#ffc107",       # amber
        "youtube": "#f44336",      # red
        "quality": "#9c27b0",      # purple
        "pause": "#ff9800",        # orange
        "play": "#4caf50",         # green
        "cancel": "#f44336",       # red
        "close": "#9e9e9e",        # gray
        "success": "#4caf50",      # green
        "no_resume": "#ff9800",    # orange
        "link": "#2196f3",         # light blue
    }
    
    color = color_map.get(name, "#2196f3")  # Default to light blue
    
    # Try the cached icon creation
    try:
        return get_colored_square(size, color)
    except Exception as e:
        print(f"Error creating icon {name}: {e}")
        
        # Fallback to a very simple solid colored icon
        try:
            image = tk.PhotoImage(width=1, height=1)
            image.put(color, (0, 0))
            return image
        except Exception as e2:
            print(f"Critical error creating fallback icon: {e2}")
            # Last resort empty image
            return tk.PhotoImage(width=1, height=1)
    center_x = width // 2
    center_y = height // 2
    
    # Create a transparent background
    transparent = " ".join([""] * (width * height))
    image.put(transparent, to=(0, 0, width-1, height-1))
    
    # Draw circle (primitive approach)
    for x in range(width):
        for y in range(height):
            # Check if point is within circle
            if ((x - center_x) ** 2 + (y - center_y) ** 2) <= radius ** 2:
                image.put(color, (x, y))
    
    # Cache the icon
    _icon_cache[cache_key] = image
    return image
