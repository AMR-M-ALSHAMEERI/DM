"""
Fallback icon system for the downloader application.

This module provides simple colored square icons when the full icon system
(using Base64-encoded PNG images) is unavailable or causes issues.
Uses basic Tkinter PhotoImage capabilities for maximum compatibility.
"""

import tkinter as tk
import os
from typing import Tuple, Dict, Optional

# Cache for created icons to improve performance
_icon_cache = {}

def get_colored_square(size: Tuple[int, int], color: str = "blue") -> tk.PhotoImage:
    """
    Create a simple solid-colored square icon.
    
    Args:
        size: (width, height) tuple in pixels
        color: Color name or hex code (e.g., 'blue' or '#4287f5')
        
    Returns:
        tk.PhotoImage: Icon suitable for use in Tkinter widgets
        
    Note:
        Icons are cached to avoid redundant creation of identical icons.
    """
    width, height = size
    
    # Check cache before creating new icon
    cache_key = f"{color}_{width}x{height}"
    if cache_key in _icon_cache:
        return _icon_cache[cache_key]
    
    # Create new icon pixel-by-pixel (slow but reliable)
    image = tk.PhotoImage(width=width, height=height)
    
    # Fill each pixel with the specified color
    for x in range(width):
        for y in range(height):
            image.put(color, (x, y))
    
    # Store in cache for future use
    _icon_cache[cache_key] = image
    return image

def get_icon(name: str, size: Optional[Tuple[int, int]] = None) -> tk.PhotoImage:
    """
    Get a colored icon by name with predefined color scheme.
    
    Args:
        name: Icon identifier (e.g., 'download', 'youtube', 'pause')
        size: Optional (width, height) tuple; defaults to (16, 16)
        
    Returns:
        tk.PhotoImage: Colored square icon
        
    Note:
        Each icon name maps to a specific color for visual consistency.
        Unknown icon names default to light blue.
    """
    if size is None:
        size = (16, 16)
    
    # Color mapping for different icon types (hex format for reliability)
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
    
    color = color_map.get(name, "#2196f3")  # Default to light blue for unknown icons
    
    # Create icon with error handling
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
            # Last resort: completely empty image
            return tk.PhotoImage(width=1, height=1)
