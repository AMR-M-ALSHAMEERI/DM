import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import sys
import json
import traceback
import time
from datetime import datetime
import collections
import re

# Attempt to import PIL (Pillow) for image handling
PIL_AVAILABLE = False
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    print("PIL not found. Installing Pillow package...")
    try:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
        from PIL import Image, ImageTk
        PIL_AVAILABLE = True
        print("Pillow installed successfully!")
    except Exception as e:
        print(f"Could not install Pillow: {e}")
        print("Icons will be disabled. Run 'pip install Pillow' to enable them.")
        PIL_AVAILABLE = False

# Import icon system with multiple fallback strategies for reliability
ICONS_AVAILABLE = False
if PIL_AVAILABLE:
    try:
        # Primary: Try fully-qualified package import (required for PyInstaller)
        from dm_app.icons import get_icon  # type: ignore
        ICONS_AVAILABLE = True
    except Exception:
        try:
            # Secondary: Try local import (for running from source)
            from icons import get_icon  # type: ignore
            ICONS_AVAILABLE = True
        except Exception:
            # Tertiary: Use fallback icon system (simple colored squares)
            try:
                print("Icons module not found or has errors, using fallback icons...")
                # Try to import existing fallback module
                try:
                    from dm_app.fallback_icons import get_icon  # type: ignore
                    ICONS_AVAILABLE = True
                    print("Using fallback icons system")
                except Exception:
                    try:
                        from fallback_icons import get_icon  # type: ignore
                        ICONS_AVAILABLE = True
                        print("Using local fallback icons system")
                    except Exception:
                        print("Creating fallback_icons.py")
                        # Auto-generate fallback_icons.py if missing
                        fallback_path = os.path.join(os.path.dirname(__file__), 'fallback_icons.py')
                        with open(fallback_path, 'w') as f:
                            f.write('''"""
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
''')
                        from fallback_icons import get_icon  # type: ignore
                        ICONS_AVAILABLE = True
                        print("Created and using fallback icons system")
            except Exception as e:
                print(f"Could not create fallback icons module: {e}")
                ICONS_AVAILABLE = False
else:
    ICONS_AVAILABLE = False

# Utility function to dynamically load Python modules from file paths
# Useful for PyInstaller bundles where package imports may fail
def _load_local_module(module_name: str, file_name: str):
    """
    Load a Python module from a file path when package imports fail.
    
    Args:
        module_name: Name to register the module under in sys.modules
        file_name: Filename (e.g., 'project.py') relative to current directory
        
    Returns:
        The loaded module object, or None if loading failed
    """
    try:
        import importlib.util
        module_path = os.path.join(os.path.dirname(__file__), file_name)
        if os.path.exists(module_path):
            spec = importlib.util.spec_from_file_location(module_name, module_path)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                sys.modules[module_name] = mod
                return mod
    except Exception:
        pass
    return None

# Import download functions with fallback strategies
try:
    # Primary: Fully-qualified package import (for PyInstaller)
    from dm_app.project import download_file, download_youtube  # type: ignore
except Exception:
    try:
        # Secondary: Local import (for running from source)
        from project import download_file, download_youtube  # type: ignore
    except Exception:
        # Tertiary: Load from file path as last resort
        _proj = _load_local_module('project', 'project.py')
        if _proj is not None:
            download_file = getattr(_proj, 'download_file')
            download_youtube = getattr(_proj, 'download_youtube')
        else:
            raise ImportError("Could not import 'project' module.")

# Configure sys.path for PyInstaller bundles to enable local imports
try:
    THIS_DIR = os.path.dirname(os.path.abspath(__file__))
    PKG_ROOT = os.path.abspath(os.path.join(THIS_DIR))
    if PKG_ROOT not in sys.path:
        sys.path.insert(0, PKG_ROOT)
    TOP_ROOT = os.path.abspath(os.path.join(THIS_DIR, os.pardir))
    if TOP_ROOT not in sys.path:
        sys.path.insert(0, TOP_ROOT)
except Exception:
    pass

# Utility functions for resource management

def resource_path(relative_path: str) -> str:
    """
    Get absolute path to resource file, compatible with both development and PyInstaller.
    
    Args:
        relative_path: Relative path to resource (e.g., 'logo.png')
        
    Returns:
        str: Absolute path to the resource file
        
    Note:
        PyInstaller extracts bundled files to a temporary folder (_MEIPASS).
        This function handles both scenarios automatically.
    """
    try:
        # PyInstaller stores temporary files in _MEIPASS
        base_path = sys._MEIPASS  # type: ignore[attr-defined]
    except Exception:
        base_path = os.path.dirname(__file__)
    return os.path.join(base_path, relative_path)

def set_window_icon(win: tk.Tk | tk.Toplevel, fallback_photo: "ImageTk.PhotoImage | None" = None) -> None:
    """
    Set application icon for window, preferring .ico format for Windows taskbar.
    
    Args:
        win: Tkinter window (Tk or Toplevel)
        fallback_photo: PhotoImage to use if .ico file is unavailable
    """
    try:
        ico = resource_path("logo.ico")
        if os.path.exists(ico):
            win.iconbitmap(ico)
            return
    except Exception:
        pass
    if fallback_photo is not None:
        try:
            win.iconphoto(True, fallback_photo)
        except Exception:
            pass

# Tooltip system for enhanced user interface

class ToolTip:
    """
    Lightweight tooltip implementation with hover delay and smooth fade effects.
    
    Features:
    - Single active tooltip at a time (prevents clutter)
    - Configurable hover delay before showing
    - Smooth opacity fade-in/fade-out animations
    - Follows mouse cursor on motion
    - Auto-hides when mouse leaves widget
    """

    # Class-level state ensures only one tooltip is visible at a time
    _active_tip = None  # type: tk.Toplevel | None
    _active_widget = None  # type: tk.Widget | None
    _active_after_id = None  # type: str | None

    def __init__(self, widget, text, delay_ms: int = 250):
        self.widget = widget
        self.text = text
        self.delay_ms = delay_ms
        self._after_id = None
        self._tip_win = None  # type: tk.Toplevel | None
        self._hide_after_id = None  # type: str | None
        self._fade_after_id = None  # type: str | None
        self._alpha = 0.0
        self._target_alpha = 0.95
        self._fade_step = 0.12  # per tick

        # Bind events
        self.widget.bind("<Enter>", self._on_enter, add=True)
        self.widget.bind("<Leave>", self._on_leave, add=True)
        self.widget.bind("<Motion>", self._on_motion, add=True)

    def _schedule_show(self):
        # Cancel any previous schedule
        self._cancel_scheduled()
        try:
            self._after_id = self.widget.after(self.delay_ms, self._show_now)
        except Exception:
            self._after_id = None

    def _cancel_scheduled(self):
        if self._after_id:
            try:
                self.widget.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _on_enter(self, event=None):
        self._schedule_show()

    def _on_motion(self, event=None):
        # If showing, reposition near cursor; otherwise, keep scheduling
        if self._tip_win and self._tip_win.winfo_exists():
            try:
                x, y = self.widget.winfo_pointerxy()
                self._tip_win.wm_geometry(f"+{x + 20}+{y + 20}")
            except Exception:
                pass
        else:
            # Only (re)schedule if not already waiting
            if not self._after_id:
                self._schedule_show()

    def _on_leave(self, event=None):
        # Schedule a gentle hide; cancel if pointer moves back in
        self._cancel_scheduled()
        self._schedule_hide()

    def _schedule_hide(self, delay_ms: int = 250):
        if self._hide_after_id:
            try:
                self.widget.after_cancel(self._hide_after_id)
            except Exception:
                pass
        try:
            self._hide_after_id = self.widget.after(delay_ms, self._hide_now)
        except Exception:
            self._hide_after_id = None

    def _show_now(self):
        # Destroy any existing app-wide tooltip
        if ToolTip._active_tip and ToolTip._active_tip.winfo_exists():
            try:
                ToolTip._active_tip.destroy()
            except Exception:
                pass
        ToolTip._active_tip = None
        ToolTip._active_widget = None
        ToolTip._active_after_id = None

        # Create a new tooltip near the mouse pointer
        try:
            x, y = self.widget.winfo_pointerxy()
        except Exception:
            # Fallback: position relative to widget origin
            x = self.widget.winfo_rootx() + 16
            y = self.widget.winfo_rooty() + 16

        tip = tk.Toplevel(self.widget)
        self._tip_win = tip
        ToolTip._active_tip = tip
        ToolTip._active_widget = self.widget
        tip.wm_overrideredirect(True)
        tip.wm_geometry(f"+{x + 20}+{y + 20}")
        # Keep above without stealing focus
        try:
            tip.attributes('-topmost', True)
        except Exception:
            pass
        # Hint to Windows not to show in taskbar/alt-tab
        try:
            tip.transient(self.widget.winfo_toplevel())
            tip.attributes('-toolwindow', True)
        except Exception:
            pass

        # Bind enter/leave on tip to control hide timing
        tip.bind('<Enter>', lambda e: self._cancel_hide(), add=True)
        tip.bind('<Leave>', lambda e: self._schedule_hide(), add=True)

        # Use classic tk widgets for reliable rendering on overrideredirect windows
        border = tk.Frame(tip, bg="#888888")
        border.pack(ipadx=1, ipady=1)
        frame = tk.Frame(border, bg="#FFFFDD")
        frame.pack()
        label = tk.Label(frame, text=self.text, bg="#FFFFDD", fg="#000000", justify=tk.LEFT, wraplength=250)
        label.pack(padx=6, pady=4)

        # Force geometry calculation and bring to front so the window becomes visible reliably
        try:
            tip.update_idletasks()
            tip.deiconify()
            tip.lift()
        except Exception:
            pass

        # Begin fade-in
        self._alpha = 0.0
        self._apply_alpha(self._alpha)
        self._animate_fade(target=self._target_alpha)

    def _hide_now(self):
        # Don't hide if pointer is still over widget or tooltip
        try:
            px, py = self.widget.winfo_pointerxy()
            def inside(win):
                try:
                    x0 = win.winfo_rootx(); y0 = win.winfo_rooty()
                    x1 = x0 + win.winfo_width(); y1 = y0 + win.winfo_height()
                    return x0 <= px <= x1 and y0 <= py <= y1
                except Exception:
                    return False
            if inside(self.widget) or (self._tip_win and inside(self._tip_win)):
                # Still hovering; do not hide
                return
        except Exception:
            pass

        # Fade out, then destroy
        self._animate_fade(target=0.0, on_done=self._destroy_tip)
        self._cancel_hide()

    def _cancel_hide(self):
        if self._hide_after_id:
            try:
                self.widget.after_cancel(self._hide_after_id)
            except Exception:
                pass
            self._hide_after_id = None

    def _apply_alpha(self, a: float):
        try:
            if self._tip_win and self._tip_win.winfo_exists():
                self._tip_win.attributes('-alpha', max(0.0, min(1.0, a)))
        except Exception:
            # alpha not supported, ignore
            pass

    def _animate_fade(self, target: float, on_done=None):
        # Cancel any ongoing fade
        if self._fade_after_id:
            try:
                self.widget.after_cancel(self._fade_after_id)
            except Exception:
                pass
            self._fade_after_id = None

        self._target_alpha = target

        def step():
            # If tip no longer exists, stop
            if not (self._tip_win and self._tip_win.winfo_exists()):
                return
            # Move alpha toward target
            delta = self._fade_step if self._target_alpha > self._alpha else -self._fade_step
            self._alpha += delta
            done = (self._alpha >= self._target_alpha - 0.01) if delta > 0 else (self._alpha <= self._target_alpha + 0.01)
            if done:
                self._alpha = self._target_alpha
                self._apply_alpha(self._alpha)
                if on_done:
                    on_done()
                return
            self._apply_alpha(self._alpha)
            try:
                self._fade_after_id = self.widget.after(16, step)  # ~60fps
            except Exception:
                self._fade_after_id = None

        # Start the fade loop
        try:
            self._fade_after_id = self.widget.after(16, step)
        except Exception:
            self._fade_after_id = None

    def _destroy_tip(self):
        if self._tip_win and self._tip_win.winfo_exists():
            try:
                self._tip_win.destroy()
            except Exception:
                pass
        self._tip_win = None
        if ToolTip._active_widget is self.widget:
            ToolTip._active_tip = None
            ToolTip._active_widget = None
            ToolTip._active_after_id = None


# Settings dialog class
class SettingsDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("Settings")
        self.grab_set()  # Make window modal
        self.resizable(False, False)
        
        # Settings dictionary with defaults - renamed from config to settings_dict
        self.settings_dict = self.load_config()
        
        # Create settings UI
        self.create_widgets()
        
        # Center dialog on parent
        self.center_on_parent()
        
        # Set window icon
        set_window_icon(self, getattr(parent, 'logo_photo', None))
    
    def center_on_parent(self):
        self.update_idletasks()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        parent_x = self.parent.winfo_rootx()
        parent_y = self.parent.winfo_rooty()
        
        width = self.winfo_width()
        height = self.winfo_height()
        
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2
        
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def create_widgets(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Download settings section
        download_frame = ttk.LabelFrame(main_frame, text="Download Settings", padding=5)
        download_frame.pack(fill=tk.X, pady=5)
        
        # Default download location
        ttk.Label(download_frame, text="Default Download Location:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        location_frame = ttk.Frame(download_frame)
        location_frame.grid(row=0, column=1, sticky=tk.EW, pady=5, padx=5)
        location_frame.columnconfigure(0, weight=1)
        
        self.download_location_var = tk.StringVar(value=self.settings_dict.get("download_location", ""))
        self.download_location_entry = ttk.Entry(location_frame, textvariable=self.download_location_var)
        self.download_location_entry.grid(row=0, column=0, sticky=tk.EW)
        
        browse_btn = ttk.Button(location_frame, text="Browse", command=self.browse_location)
        if ICONS_AVAILABLE:
            browse_btn.configure(image=get_icon("folder", (16, 16)), compound=tk.LEFT)
        browse_btn.grid(row=0, column=1, padx=5)
        
        # Default download options
        self.auto_resume_var = tk.BooleanVar(value=self.settings_dict.get("auto_resume", True))
        auto_resume_check = ttk.Checkbutton(download_frame, text="Auto-Resume Downloads", 
                                         variable=self.auto_resume_var)
        auto_resume_check.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # YouTube settings section
        youtube_frame = ttk.LabelFrame(main_frame, text="YouTube Settings", padding=5)
        youtube_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(youtube_frame, text="Default Quality:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.default_quality_var = tk.StringVar(value=self.settings_dict.get("default_quality", "best"))
        quality_options = ["best", "worst", "144p", "240p", "360p", "480p", "720p", "1080p"]
        quality_combo = ttk.Combobox(youtube_frame, textvariable=self.default_quality_var,
                                    values=quality_options, state="readonly", width=10)
        quality_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=5)
        
        # UI settings section
        ui_frame = ttk.LabelFrame(main_frame, text="UI Settings", padding=5)
        ui_frame.pack(fill=tk.X, pady=5)
        
        self.show_tooltips_var = tk.BooleanVar(value=self.settings_dict.get("show_tooltips", True))
        tooltips_check = ttk.Checkbutton(ui_frame, text="Show Tooltips", 
                                      variable=self.show_tooltips_var)
        tooltips_check.grid(row=0, column=0, sticky=tk.W, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Save", command=self.save_settings).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT, padx=5)
        
        # Add tooltips
        ToolTip(self.download_location_entry, "The default folder where downloads will be saved")
        ToolTip(browse_btn, "Select a default download folder")
        ToolTip(auto_resume_check, "Automatically resume incomplete downloads when possible")
        ToolTip(quality_combo, "Default video quality for YouTube downloads")
        ToolTip(tooltips_check, "Show helpful tooltips throughout the application")
    
    def browse_location(self):
        directory = filedialog.askdirectory()
        if directory:
            self.download_location_var.set(directory)
    
    def save_settings(self):
        # Update config with current values
        self.settings_dict["download_location"] = self.download_location_var.get()
        self.settings_dict["auto_resume"] = self.auto_resume_var.get()
        self.settings_dict["default_quality"] = self.default_quality_var.get()
        self.settings_dict["show_tooltips"] = self.show_tooltips_var.get()
        
        # Save to file
        self.save_config()
        
        # Update parent settings
        self.parent.update_settings_from_config()
        
        # Close dialog
        self.destroy()
    
    def load_config(self):
        """Load configuration from file"""
        config_path = os.path.join(os.path.dirname(__file__), 'settings.json')
        default_config = {
            "download_location": "",
            "auto_resume": True,
            "default_quality": "best",
            "show_tooltips": True
        }
        
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    return json.load(f)
            return default_config
        except Exception:
            return default_config
    
    def save_config(self):
        """Save configuration to file"""
        config_path = os.path.join(os.path.dirname(__file__), 'settings.json')
        try:
            with open(config_path, 'w') as f:
                json.dump(self.settings_dict, f, indent=4)
            return True
        except Exception:
            messagebox.showerror("Error", "Could not save settings", parent=self)
            return False


class HistoryDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Download History")
        self.geometry("700x400")
        self.resizable(True, True)
        self.grab_set()
        self.parent = parent
        set_window_icon(self, getattr(parent, 'logo_photo', None))

        # Search/filter controls
        control_frame = ttk.Frame(self)
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(control_frame, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(control_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        self.search_var.trace_add("write", lambda *a: self.update_table())

        ttk.Label(control_frame, text="Category:").pack(side=tk.LEFT, padx=(10,0))
        self.category_var = tk.StringVar(value="All")
        category_combo = ttk.Combobox(control_frame, textvariable=self.category_var, values=["All", "Video", "Audio", "Document", "Image", "Archive", "Other"], state="readonly", width=12)
        category_combo.pack(side=tk.LEFT, padx=5)
        self.category_var.trace_add("write", lambda *a: self.update_table())

        # Add refresh button with more prominence
        refresh_btn = ttk.Button(control_frame, text="↻ Refresh", command=self.reload_and_update)
        refresh_btn.pack(side=tk.RIGHT, padx=5)
        
        export_btn = ttk.Button(control_frame, text="Export as CSV", command=self.export_csv)
        export_btn.pack(side=tk.RIGHT, padx=5)

        # Table with scrollbar
        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Add scrollbars
        y_scrollbar = ttk.Scrollbar(table_frame)
        y_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        columns = ("timestamp", "category", "filename", "url", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", yscrollcommand=y_scrollbar.set)
        for col in columns:
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=120 if col != "url" else 250, anchor=tk.W)
        
        y_scrollbar.config(command=self.tree.yview)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Double-click to open file/folder
        self.tree.bind("<Double-1>", self.on_double_click)

        # Status bar
        self.status_bar = ttk.Label(self, text="", anchor=tk.W)
        self.status_bar.pack(fill=tk.X, padx=10, pady=(0, 5))

        # Load history
        self.history = []
        self.reload_and_update()

    def reload_and_update(self):
        self.load_history()
        self.update_table()
        self.status_bar.config(text=f"Showing {len(self.tree.get_children())} of {len(self.history)} total downloads")

    def load_history(self):
        import json
        history_path = os.path.join(os.path.dirname(__file__), 'history.json')
        try:
            if os.path.exists(history_path):
                with open(history_path, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
                    if not isinstance(self.history, list):
                        self.status_bar.config(text="Error: History file format is invalid")
                        self.history = []
            else:
                self.status_bar.config(text="No history file found")
                self.history = []
        except Exception as e:
            self.status_bar.config(text=f"Error loading history: {str(e)}")
            self.history = []

    def update_table(self):
        search = self.search_var.get().lower()
        category = self.category_var.get()
        
        # Clear existing items
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        # Exit early if no history
        if not self.history:
            self.status_bar.config(text="No download history available")
            return
            
        # Add filtered items
        displayed = 0
        for entry in reversed(self.history):
            # Skip entries without required fields
            if not all(key in entry for key in ["filename", "url", "category", "timestamp"]):
                continue
                
            # Apply category filter
            if category != "All" and entry.get("category") != category:
                continue
                
            # Apply search filter
            if search and not (
                search in entry.get("filename", "").lower() or
                search in entry.get("url", "").lower() or
                search in entry.get("category", "").lower()
            ):
                continue
                
            # Format timestamp
            ts = datetime.fromtimestamp(entry.get("timestamp", 0)).strftime("%Y-%m-%d %H:%M")
            
            # Add to tree
            self.tree.insert("", "end", values=(
                ts,
                entry.get("category", ""),
                entry.get("filename", ""),
                entry.get("url", ""),
                entry.get("status", "")
            ))
            displayed += 1
            
        # Update status
        self.status_bar.config(text=f"Showing {displayed} of {len(self.history)} total downloads")

    def on_double_click(self, event):
        item = self.tree.selection()
        if not item:
            return
        values = self.tree.item(item[0], "values")
        filename = values[2]
        if os.path.exists(filename):
            try:
                os.startfile(filename)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file:\n{e}", parent=self)
        else:
            messagebox.showinfo("File Not Found", f"File not found:\n{filename}", parent=self)

    def export_csv(self):
        import csv
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline='', encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "category", "filename", "url", "status"])
                for entry in self.history:
                    ts = datetime.fromtimestamp(entry.get("timestamp", 0)).strftime("%Y-%m-%d %H:%M")
                    writer.writerow([
                        ts,
                        entry.get("category", ""),
                        entry.get("filename", ""),
                        entry.get("url", ""),
                        entry.get("status", "")
                    ])
            messagebox.showinfo("Export Complete", f"History exported to:\n{path}", parent=self)
        except Exception as e:
            messagebox.showerror("Export Error", f"Could not export history:\n{e}", parent=self)

class DownloaderGUI(tk.Tk):
    """Simple GUI wrapper for the downloader project."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Flash Download Manager")
        self.geometry("800x500")
        self.minsize(600, 400)
        
        # Initialize history_dialog attribute
        self.history_dialog = None
        
        # Load settings - renamed from config to settings_dict
        self.settings_dict = self.load_config()
        
        # --- Load logo image once for all dialogs and titlebars ---
        self.logo_photo = None
        logo_path = resource_path("logo.png")
        icon_path = resource_path("logo.ico")
        if os.path.exists(logo_path):
            try:
                img = Image.open(logo_path)
                img = img.resize((96, 96), Image.LANCZOS)
                self.logo_photo = ImageTk.PhotoImage(img)
                # Set window icon consistently (taskbar + titlebar)
                set_window_icon(self, self.logo_photo)
            except Exception as e:
                print(f"Error loading logo for icon: {e}")

        # Try importing the fallback icons first if normal icons fail
        global ICONS_AVAILABLE, get_icon
        try:
            # Try fallback icons first to avoid errors with normal icons
            if not os.path.exists(os.path.join(os.path.dirname(__file__), 'fallback_icons.py')):
                self._create_fallback_icons()
                
            from fallback_icons import get_icon as _fallback_get_icon
            # Rebind the module-level get_icon to the fallback implementation
            get_icon = _fallback_get_icon
            ICONS_AVAILABLE = True
        except Exception as e:
            print(f"Could not load fallback icons: {e}")
            ICONS_AVAILABLE = False
            
        # Do not override the window icon here; icons from get_icon are used for UI elements only
        
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        # Configure status message colors
        style.configure("Success.TLabel", foreground="green")
        style.configure("Error.TLabel", foreground="red")
        style.configure("Warning.TLabel", foreground="orange")
        style.configure("Info.TLabel", foreground="blue")

        # Configure grid weights for better responsiveness
        self.grid_columnconfigure(0, weight=0)  # Label column - fixed width
        self.grid_columnconfigure(1, weight=1)  # Content column - expands
        self.grid_columnconfigure(2, weight=0)  # Button column - fixed width
        self.grid_columnconfigure(3, weight=0)  # Extra button column - fixed width
        
        # Configure rows without the graph row
        self.grid_rowconfigure(0, weight=0, minsize=40)   # URL row - fixed height
        self.grid_rowconfigure(1, weight=0, minsize=40)   # Output row - fixed height
        self.grid_rowconfigure(2, weight=0, minsize=40)   # Options row - fixed height
        self.grid_rowconfigure(3, weight=0, minsize=40)   # Quality row - fixed height
        self.grid_rowconfigure(4, weight=1, minsize=60)   # Progress row - can expand a bit
        # Remove graph row (previously row 5)
        self.grid_rowconfigure(5, weight=0, minsize=50)   # Button row - fixed height (now row 5)
        self.grid_rowconfigure(6, weight=0, minsize=30)   # Status bar - fixed height (now row 6)

        self.url_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.youtube_var = tk.BooleanVar()
        self.no_resume_var = tk.BooleanVar(value=not self.settings_dict.get("auto_resume", True))
        self.quality_var = tk.StringVar(value=self.settings_dict.get("default_quality", "best"))
        self.pause_event = threading.Event()
        self.cancel_event = threading.Event()
        self._is_downloading = False
        self._progress_stats = None
        
        # Speed monitoring variables - simplified without graph
        self.start_time = None   # Download start time

        self.url_var.trace_add("write", lambda *args: self._on_url_change())

        # Initialize icon cache
        self._icon_cache = {}
        
        self._create_widgets()
        
        # Bind window resize event - simplified without graph
        self.bind("<Configure>", self._on_window_resize)
        
        # Update status bar with basic info
        self._update_status_bar("Ready", True)

        # Set up keyboard shortcuts
        self.bind("<Control-o>", lambda event: self._browse_file())
        self.bind("<Control-d>", lambda event: self._start_download())
        self.bind("<Control-y>", lambda event: self._toggle_youtube_mode())
        self.bind("<Control-s>", lambda event: self.open_settings())
        self.bind("<F1>", lambda event: self._show_about())
        self.bind("<Escape>", lambda event: self._handle_escape())
        self.bind("<Control-q>", lambda event: self.quit())
        self.bind("<Control-h>", lambda event: self.open_history())
        
        # Clipboard URL detection with cooldown
        self._last_clipboard_url = ""
        self._last_clipboard_prompt_ts = 0.0
        self._clipboard_prompt_cooldown = 6.0  # seconds
        self.after(1000, self._check_clipboard_for_url)  # Start clipboard monitoring

    def load_config(self):
        """Load configuration from file"""
        config_path = os.path.join(os.path.dirname(__file__), 'settings.json')
        default_config = {
            "download_location": "",
            "auto_resume": True,
            "default_quality": "best",
            "show_tooltips": True
        }
        
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    return json.load(f)
            return default_config
        except Exception:
            return default_config
    
    def update_settings_from_config(self):
        """Update application settings from configuration"""
        self.settings_dict = self.load_config()
        self.no_resume_var.set(not self.settings_dict.get("auto_resume", True))
        self.quality_var.set(self.settings_dict.get("default_quality", "best"))

    def _on_url_change(self):
        # If YouTube mode is on and URL changes, repopulate qualities
        if self.youtube_var.get():
            self._populate_youtube_qualities()

    def _get_icon(self, name: str, size: tuple[int, int]):
        """Get icon with proper error handling."""
        global ICONS_AVAILABLE
        if not ICONS_AVAILABLE:
            return None
        cache = getattr(self, "_icon_cache", None)
        if cache is None:
            cache = {}
            self._icon_cache = cache
        cache_key = (name, size)
        if cache_key in cache:
            return cache[cache_key]
        try:
            icon = get_icon(name, size)
            cache[cache_key] = icon
            return icon
        except Exception as exc:
            print(f"Icons disabled due to error loading {name}: {exc}")
            ICONS_AVAILABLE = False  # Disable all icons after a failure
            return None

    def _apply_icon(self, widget, name: str, size: tuple[int, int], **kwargs):
        """Apply an icon to a widget if available."""
        icon = self._get_icon(name, size)
        if icon:
            widget.configure(image=icon, **kwargs)
            widget._icon_ref = icon  # Keep reference to prevent garbage collection
            return True
        return False

    def _progress_callback(self, downloaded: int, total: int) -> None:
        """Process download progress information and update the GUI."""
        import time
        
        # Initialize progress tracking if needed
        if not self._progress_stats:
            self._progress_stats = {
                'start_time': time.time(),
                'last_time': time.time(),
                'last_downloaded': 0,
                'speed': 0,
                'eta': None,
                'speed_samples': []  # For smoothing
            }
            
        stats = self._progress_stats
        now = time.time()
        elapsed = now - stats['start_time']
        recent_elapsed = now - stats['last_time']
        recent_bytes = downloaded - stats['last_downloaded']
        
        # Calculate speed if enough time has passed
        if recent_elapsed > 0.1:  # Update every 0.1 seconds minimum
            speed = recent_bytes / recent_elapsed if recent_elapsed > 0 else 0
            
            # Smooth speed calculations
            stats['speed_samples'].append(speed)
            if len(stats['speed_samples']) > 5:
                stats['speed_samples'].pop(0)
                
            # Use average of last samples for smoother display
            speed = sum(stats['speed_samples']) / len(stats['speed_samples']) if stats['speed_samples'] else 0
            stats['speed'] = speed
            stats['last_time'] = now
            stats['last_downloaded'] = downloaded
            
            # Calculate estimated time remaining
            if total > 0 and speed > 0:
                eta = (total - downloaded) / speed
            else:
                eta = None
            stats['eta'] = eta
            
            # Calculate percentage
            percent = (downloaded / total * 100) if total > 0 else 0
            
            # Update UI elements
            self.after(0, self._update_progress, downloaded, total, percent, speed, eta)

    def _create_widgets(self) -> None:
        # Create menu
        self._create_menu()
        
        # Create frame for URL section
        url_frame = ttk.Frame(self)
        url_frame.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
        url_frame.grid_columnconfigure(0, weight=0)  # Label
        url_frame.grid_columnconfigure(1, weight=1)  # Entry
        
        # URL label with icon if available
        url_label_frame = ttk.Frame(url_frame)
        url_label_frame.grid(row=0, column=0, sticky="e", padx=5, pady=5)
        url_icon_label = ttk.Label(url_label_frame)
        if self._apply_icon(url_icon_label, "link", (16, 16)):
            url_icon_label.pack(side=tk.LEFT, padx=2)
        ttk.Label(url_label_frame, text="URL:").pack(side=tk.LEFT)
        
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var)
        self.url_entry.grid(row=0, column=1, sticky="ew", pady=5)
        
        # Add tooltip to URL field
        if self.settings_dict.get("show_tooltips", True):
            ToolTip(self.url_entry, "Enter the URL of the file or YouTube video to download")

        # Create frame for output file section
        output_frame = ttk.Frame(self)
        output_frame.grid(row=1, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
        output_frame.grid_columnconfigure(0, weight=0)  # Label
        output_frame.grid_columnconfigure(1, weight=1)  # Entry
        output_frame.grid_columnconfigure(2, weight=0)  # Button
        
        # Output file label with icon if available
        file_label_frame = ttk.Frame(output_frame)
        file_label_frame.grid(row=0, column=0, sticky="e", padx=5)
        file_icon_label = ttk.Label(file_label_frame)
        if self._apply_icon(file_icon_label, "file", (16, 16)):
            file_icon_label.pack(side=tk.LEFT, padx=2)
        ttk.Label(file_label_frame, text="Output File:").pack(side=tk.LEFT)
        
        self.output_entry = ttk.Entry(output_frame, textvariable=self.output_var)
        self.output_entry.grid(row=0, column=1, sticky="ew", pady=5)
        
        # Browse button with icon if available
        browse_btn = ttk.Button(output_frame, text="Browse", command=self._browse_file)
        if self._apply_icon(browse_btn, "folder", (16, 16), compound=tk.LEFT):
            browse_btn.grid(row=0, column=2, padx=5, pady=5)
        else:
            browse_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # Add tooltip to output field and browse button
        if self.settings_dict.get("show_tooltips", True):
            ToolTip(self.output_entry, "Destination file path (leave empty for automatic name)")
            ToolTip(browse_btn, "Select destination file location")

        # Create frame for options
        options_frame = ttk.Frame(self)
        options_frame.grid(row=2, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
        options_frame.grid_columnconfigure(0, weight=1)
        options_frame.grid_columnconfigure(1, weight=1)
        
        # YouTube mode checkbox with icon if available
        youtube_btn = ttk.Checkbutton(
            options_frame, 
            text="YouTube Mode", 
            variable=self.youtube_var, 
            command=self._toggle_youtube_options
        )
        if self._apply_icon(youtube_btn, "youtube", (16, 16), compound=tk.LEFT) is None:
            youtube_btn.grid(row=0, column=0, sticky="w", padx=5)
        else:
            youtube_btn.grid(row=0, column=0, sticky="w", padx=5)
        
        # Disable resume checkbox with icon if available
        resume_btn = ttk.Checkbutton(options_frame, text="Disable Resume", variable=self.no_resume_var)
        if self._apply_icon(resume_btn, "no_resume", (16, 16), compound=tk.LEFT) is None:
            resume_btn.grid(row=0, column=1, sticky="w", padx=5)
        else:
            resume_btn.grid(row=0, column=1, sticky="w", padx=5)
        
        # Add tooltips to checkboxes
        if self.settings_dict.get("show_tooltips", True):
            ToolTip(youtube_btn, "Enable to download from YouTube")
            ToolTip(resume_btn, "Disable resuming incomplete downloads")

        # Create frame for quality selection
        quality_frame = ttk.Frame(self)
        quality_frame.grid(row=3, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
        quality_frame.grid_columnconfigure(0, weight=0)
        quality_frame.grid_columnconfigure(1, weight=1)
        
        # Quality label with icon if available
        quality_label_frame = ttk.Frame(quality_frame)
        quality_label_frame.grid(row=0, column=0, sticky="e", padx=5, pady=5)
        
        quality_icon_label = ttk.Label(quality_label_frame)
        if self._apply_icon(quality_icon_label, "quality", (16, 16)):
            self.quality_icon = quality_icon_label
            self.quality_icon.pack(side=tk.LEFT, padx=2)
        else:
            quality_icon_label.destroy()
            self.quality_icon = None
        self.quality_label = ttk.Label(quality_label_frame, text="Quality:")
        self.quality_label.pack(side=tk.LEFT)
        
        quality_options = ["best", "worst", "144p", "240p", "360p", "480p", "720p", "1080p"]
        self.quality_combo = ttk.Combobox(quality_frame, textvariable=self.quality_var, 
                                         values=quality_options, state="readonly")
        self.quality_combo.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        # Add tooltip to quality selector
        if self.settings_dict.get("show_tooltips", True):
            ToolTip(self.quality_combo, "Select video quality for YouTube downloads")

        # Progress section
        progress_frame = ttk.Frame(self)
        progress_frame.grid(row=4, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
        progress_frame.grid_columnconfigure(0, weight=1)
        
        self.progress = ttk.Progressbar(progress_frame, mode="determinate")
        self.progress.grid(row=0, column=0, sticky="ew", padx=5, pady=10)
        
        self.status_label = ttk.Label(progress_frame, text="")
        self.status_label.grid(row=1, column=0, sticky="ew")

        # Button section
        button_frame = ttk.Frame(self)
        button_frame.grid(row=5, column=0, columnspan=4, sticky="sew", padx=5, pady=10)
        
        # Center the buttons by using grid with proper configuration
        button_frame.grid_columnconfigure(0, weight=1)  # Left spacer
        button_frame.grid_columnconfigure(1, weight=0)  # Cancel button
        button_frame.grid_columnconfigure(2, weight=0)  # Pause button
        button_frame.grid_columnconfigure(3, weight=0)  # Download button
        button_frame.grid_columnconfigure(4, weight=1)  # Right spacer
        
        # Cancel button with icon if available
        self.cancel_btn = ttk.Button(button_frame, text="Cancel", command=self._cancel_download, 
                                   state=tk.DISABLED, width=12)
        if self._apply_icon(self.cancel_btn, "cancel", (16, 16), compound=tk.LEFT) is None:
            self.cancel_btn.grid(row=0, column=1, padx=5)
        else:
            self.cancel_btn.grid(row=0, column=1, padx=5)
        
        # Pause button with icon if available
        self.pause_btn = ttk.Button(button_frame, text="Pause", command=self._toggle_pause, 
                                  state=tk.DISABLED, width=12)
        if self._apply_icon(self.pause_btn, "pause", (16, 16), compound=tk.LEFT) is None:
            self.pause_btn.grid(row=0, column=2, padx=5)
        else:
            self.pause_btn.grid(row=0, column=2, padx=5)
        
        # Download button with icon if available
        self.download_btn = ttk.Button(button_frame, text="Download", command=self._start_download, width=12)
        if self._apply_icon(self.download_btn, "download", (16, 16), compound=tk.LEFT) is None:
            self.download_btn.grid(row=0, column=3, padx=5)
        else:
            self.download_btn.grid(row=0, column=3, padx=5)
        
        # Add tooltips to buttons
        if self.settings_dict.get("show_tooltips", True):
            ToolTip(self.cancel_btn, "Cancel the current download")
            ToolTip(self.pause_btn, "Pause/Resume the current download")
            ToolTip(self.download_btn, "Start downloading")

        # Status bar
        self.status_bar_frame = ttk.Frame(self, relief=tk.SUNKEN)
        self.status_bar_frame.grid(row=6, column=0, columnspan=4, sticky="ew")
        self.status_bar_frame.grid_columnconfigure(0, weight=1)  # Status text
        self.status_bar_frame.grid_columnconfigure(1, weight=0)  # Network status
        self.status_bar_frame.grid_columnconfigure(2, weight=0)  # Download/pause status
        
        self.status_bar = ttk.Label(self.status_bar_frame, text="Ready", anchor=tk.W, padding=(5, 2))
        self.status_bar.grid(row=0, column=0, sticky="ew")
        
        # Network status indicator
        self.network_indicator = ttk.Label(self.status_bar_frame, text="⚫", foreground="gray", padding=(5, 2))
        self.network_indicator.grid(row=0, column=1, sticky="e")
        if self.settings_dict.get("show_tooltips", True):
            ToolTip(self.network_indicator, "Network status indicator")
        
        # Download status indicator
        self.download_status = ttk.Label(self.status_bar_frame, text="Idle", padding=(5, 2))
        self.download_status.grid(row=0, column=2, sticky="e")
        if self.settings_dict.get("show_tooltips", True):
            ToolTip(self.download_status, "Download status")
        
        self.youtube_var.trace_add("write", lambda *args: self._toggle_youtube_options())
        
        # Initially hide the quality options
        self._toggle_youtube_options()
    
    def _create_menu(self):
        """Create application menu"""
        menu_bar = tk.Menu(self)
        
        # File menu
        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="Browse Output Location", 
                             command=self._browse_file, 
                             accelerator="Ctrl+O")
        file_menu.add_command(label="Settings", 
                             command=self.open_settings, 
                             accelerator="Ctrl+S")
        file_menu.add_command(label="History", 
                             command=self.open_history, 
                             accelerator="Ctrl+H")  # <-- Added
        file_menu.add_separator()
        file_menu.add_command(label="Exit", 
                             command=self.quit, 
                             accelerator="Ctrl+Q")
        menu_bar.add_cascade(label="File", menu=file_menu)
        
        # Actions menu
        actions_menu = tk.Menu(menu_bar, tearoff=0)
        actions_menu.add_command(label="Download", 
                                command=self._start_download, 
                                accelerator="Ctrl+D")
        actions_menu.add_command(label="Toggle YouTube Mode", 
                                command=self._toggle_youtube_mode, 
                                accelerator="Ctrl+Y")
        menu_bar.add_cascade(label="Actions", menu=actions_menu)
        
        # Help menu
        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="Keyboard Shortcuts", 
                             command=self._show_shortcuts)
        help_menu.add_command(label="About", 
                             command=self._show_about, 
                             accelerator="F1")
        menu_bar.add_cascade(label="Help", menu=help_menu)
        
        # Use configure method instead of config to set the menu
        self.configure(menu=menu_bar)
    
    def open_history(self):
        # Create or raise history dialog
        if self.history_dialog is None or not self.history_dialog.winfo_exists():
            self.history_dialog = HistoryDialog(self)
            set_window_icon(self.history_dialog, self.logo_photo)
        else:
            self.history_dialog.focus_force()
            self.history_dialog.reload_and_update()
            set_window_icon(self.history_dialog, self.logo_photo)

    def open_settings(self):
        """Open settings dialog"""
        dlg = SettingsDialog(self)
        set_window_icon(dlg, self.logo_photo)

    def _show_shortcuts(self):
        """Display keyboard shortcuts dialog"""
        shortcuts_window = tk.Toplevel(self)
        shortcuts_window.title("Keyboard Shortcuts")
        shortcuts_window.grab_set()
        shortcuts_window.resizable(False, False)
        set_window_icon(shortcuts_window, self.logo_photo)
        
        frame = ttk.Frame(shortcuts_window, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(frame, text="Keyboard Shortcuts", font=("", 12, "bold")).pack(pady=(0, 10))
        
        # Create a frame for the shortcuts grid
        grid_frame = ttk.Frame(frame)
        grid_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Shortcut data: (shortcut, description)
        shortcuts = [
            ("Ctrl+D", "Start download"),
            ("Ctrl+O", "Browse for output location"),
            ("Ctrl+Y", "Toggle YouTube mode"),
            ("Ctrl+S", "Open settings"),
            ("Esc", "Cancel download (if active)"),
            ("F1", "Show about dialog"),
            ("Ctrl+Q", "Exit application")
        ]
        
        # Add header
        ttk.Label(grid_frame, text="Shortcut", font=("", 10, "bold")).grid(row=0, column=0, sticky="w", padx=5, pady=2)
        ttk.Label(grid_frame, text="Description", font=("", 10, "bold")).grid(row=0, column=1, sticky="w", padx=5, pady=2)
        ttk.Separator(grid_frame, orient=tk.HORIZONTAL).grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)
        
        # Add shortcuts
        for i, (shortcut, description) in enumerate(shortcuts, 2):  # Start at row 2 (after header and separator)
            shortcut_label = ttk.Label(grid_frame, text=shortcut, font=("", 9, ""))
            shortcut_label.grid(row=i, column=0, sticky="w", padx=5, pady=4)
            
            desc_label = ttk.Label(grid_frame, text=description)
            desc_label.grid(row=i, column=1, sticky="w", padx=5, pady=4)
        
        # Close button
        ttk.Button(frame, text="Close", command=shortcuts_window.destroy).pack(pady=(15, 5))

    def _toggle_youtube_mode(self, event=None):
        """Toggle YouTube mode via keyboard shortcut"""
        self.youtube_var.set(not self.youtube_var.get())
        
    def _handle_escape(self, event=None):
        """Handle escape key press - cancel download if in progress, otherwise do nothing"""
        if self._is_downloading:
            self._cancel_download()
            return "break"  # Prevent propagation
        return None
        
    def _on_window_resize(self, event=None):
        """Handle window resize event with improved responsiveness"""
        # No graph resize handling needed anymore
        pass

    def _browse_file(self) -> None:
        """Browse for output file location"""
        default_dir = self.settings_dict.get("download_location", "")
        
        # Get URL to extract suggested filename
        url = self.url_var.get().strip()
        suggested_filename = ""
        
        try:
            if url:
                # Try to extract a meaningful filename from the URL
                from urllib.parse import urlparse
                import os
                import mimetypes
                
                # Handle YouTube URLs differently
                if self.youtube_var.get() and 'youtube.com' in url:
                    try:
                        import yt_dlp
                        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                            info = ydl.extract_info(url, download=False)
                            title = info.get('title', '')
                            ext = info.get('ext', 'mp4')
                            suggested_filename = f"{title}.{ext}"
                    except Exception as e:
                        print(f"Could not extract YouTube video title: {e}")
                else:
                    # Try to get filename from URL
                    parsed_url = urlparse(url)
                    path = parsed_url.path
                    suggested_filename = os.path.basename(path)
                    
                    # If no clear filename or no extension, try to determine content type
                    if not suggested_filename or '.' not in suggested_filename:
                        try:
                            import requests
                            resp = requests.head(url, allow_redirects=True, timeout=5)
                            content_type = resp.headers.get('content-type', '').split(';')[0]
                            ext = mimetypes.guess_extension(content_type) or ''
                            suggested_filename = 'downloaded_file' + ext
                        except Exception as e:
                            print(f"Could not determine content type: {e}")
                            suggested_filename = 'downloaded_file'
        except Exception as e:
            print(f"Error extracting filename from URL: {e}")
        
        # Use the suggested filename or default to "downloaded_file"
        initial_file = suggested_filename or "downloaded_file"
        
        # Show the save file dialog with the suggested filename
        path = filedialog.asksaveasfilename(
            initialdir=default_dir if default_dir else None,
            initialfile=initial_file,
            defaultextension=".*",  # Allow any extension but ensure one is provided
            title="Save downloaded file as"
        )
        
        if path:
            self.output_var.set(path)
            
            # If in YouTube mode and no extension was provided, add .mp4
            if self.youtube_var.get() and '.' not in os.path.basename(path):
                path_with_ext = path + ".mp4"
                self.output_var.set(path_with_ext)

    def _start_download(self) -> None:
        """Start the download process"""
        # Import os at the beginning of the method to fix UnboundLocalError
        import os
        
        url = self.url_var.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a URL", parent=self)
            return
            
        # Only keep time tracking for ETA calculation
        self.start_time = time.time()
        
        output = self.output_var.get().strip()
        is_youtube = self.youtube_var.get()
        no_resume = self.no_resume_var.get()

        # Auto-detect output filename if not provided
        if not output:
            download_dir = self.settings_dict.get("download_location", "")
            try:
                import mimetypes
                from urllib.parse import urlparse
                import requests
                if is_youtube:
                    import yt_dlp
                    with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                        info = ydl.extract_info(url, download=False)
                        title = info.get('title', 'youtube_video')
                        ext = info.get('ext', 'mp4')
                        basename = f"{title}.{ext}"
                else:
                    basename = os.path.basename(urlparse(url).path)
                    if not basename or '.' not in basename:
                        resp = requests.head(url, allow_redirects=True, timeout=5)
                        content_type = resp.headers.get('content-type', '').split(';')[0]
                        ext = mimetypes.guess_extension(content_type) or ''
                        basename = 'downloaded_file' + ext
                
                # Use default download directory if configured
                if download_dir:
                    output = os.path.join(download_dir, basename)
                else:
                    output = basename
                self.output_var.set(output)
            except Exception as e:
                print(f"Error auto-detecting filename: {e}")
                output = 'downloaded_file'
                self.output_var.set(output)
        
        # Check if file exists and ask for confirmation before overwriting
        if os.path.exists(output):
            if not messagebox.askyesno("File Exists", f"The file '{output}' already exists. Overwrite?", parent=self):
                self._show_status("Download cancelled by user", "Warning")
                return
                
        # Add extension if needed
        if not os.path.splitext(output)[1]:  # No extension
            if is_youtube:
                output += ".mp4"  # Default YouTube extension
            else:
                # Try to guess extension from URL
                try:
                    import mimetypes
                    import requests
                    resp = requests.head(url, allow_redirects=True, timeout=5)
                    content_type = resp.headers.get('content-type', '').split(';')[0]
                    ext = mimetypes.guess_extension(content_type) or '.bin'
                    output += ext
                except Exception:
                    output += ".bin"  # Default binary extension if we can't determine type
            self.output_var.set(output)

        self.progress["value"] = 0
        self.progress["maximum"] = 100
        self._show_status("Starting download...", "Info")
        self._update_status_bar(f"Downloading: {os.path.basename(output) or 'File'}", False)
        # Fix the button state directly instead of using a separate method
        self.download_btn['state'] = tk.DISABLED
        self.pause_btn['state'] = tk.NORMAL
        self.pause_btn['text'] = 'Pause'
        if self._apply_icon(self.pause_btn, "pause", (16, 16), compound=tk.LEFT) is None:
            self.pause_btn.configure(image='')
        self.cancel_btn['state'] = tk.NORMAL
        self.cancel_event.clear()
        self.pause_event.set()  # Not paused by default
        self._is_downloading = True

        thread = threading.Thread(
            target=self._download_with_error_handling, 
            args=(url, output, is_youtube, no_resume), 
            daemon=True
        )
        thread.start()

    def _toggle_pause(self):
        """Toggle pause/resume for the current download."""
        if not self._is_downloading:
            return
        if self.pause_event.is_set():
            self.pause_event.clear()
            self.pause_btn['text'] = 'Resume'
            if self._apply_icon(self.pause_btn, "play", (16, 16), compound=tk.LEFT) is None:
                self.pause_btn.configure(image='')
            self._show_status("Download paused", "Warning")
            self._update_status_bar("Download paused", False)
        else:
            self.pause_event.set()
            self.pause_btn['text'] = 'Pause'
            if self._apply_icon(self.pause_btn, "pause", (16, 16), compound=tk.LEFT) is None:
                self.pause_btn.configure(image='')
            self._show_status("Downloading...", "Info")
            self._update_status_bar("Download resumed", False)

    def _cancel_download(self):
        """Cancel the current download."""
        if not self._is_downloading:
            return
        self.cancel_event.set()
        self._show_status("Cancelling download...", "Warning")
        self._update_status_bar("Cancelling download...", False)

    def _update_progress(self, downloaded: int, total: int, percent: float, speed: float, eta: float) -> None:
        def format_bytes(num):
            for unit in ["B", "KB", "MB", "GB", "TB"]:
                if num < 1024.0:
                    return f"{num:.2f} {unit}"
                num /= 1024.0
            return f"{num:.2f} PB"

        def format_time(sec):
            if sec is None or sec == float("inf"):
                return "N/A"
            m, s = divmod(int(sec), 60)
            h, m = divmod(m, 60)
            if h:
                return f"{h}h {m}m {s}s"
            if m:
                return f"{m}m {s}s"
            return f"{s}s"

        speed_str = f"{format_bytes(speed)}/s" if speed else "N/A"
        if total > 0:
            self.progress["maximum"] = total
            self.progress["value"] = downloaded
            self.status_label.config(
                text=f"{percent:.1f}% | {format_bytes(downloaded)} / {format_bytes(total)} | {speed_str} | ETA: {format_time(eta)}"
            )
        else:
            self.progress["maximum"] = 100
            self.progress["value"] = min(100, percent) if downloaded else 0
            self.status_label.config(
                text=f"{format_bytes(downloaded)} downloaded | {speed_str}"
            )
        self._update_status_bar(f"Downloading at {speed_str}", False)

    def _download_done(self, success: bool, error: str = None) -> None:
        # Remove speed timer and graph update code
        
        import os
        # Fix: Use direct button state setting instead of the method
        self.download_btn['state'] = tk.NORMAL
        self.pause_btn['state'] = tk.DISABLED
        self.cancel_btn['state'] = tk.DISABLED
        self._is_downloading = False
        # Reset progress stats
        self._progress_stats = None
        
        if success:
            self.progress["value"] = self.progress["maximum"]
            self._show_status("Download complete!", "Success")
            self._update_status_bar("Download completed successfully", True)
            
            file_path = os.path.abspath(self.output_var.get())
            file_dir = os.path.dirname(file_path)
            
            def open_file():
                os.startfile(file_path)
                
            def open_folder():
                os.startfile(file_dir)
                
            msg_box = tk.Toplevel(self)
            msg_box.title("Download completed")
            icon = self._get_icon("success", (32, 32))
            set_window_icon(msg_box, self.logo_photo)

            msg_frame = ttk.Frame(msg_box)
            msg_frame.pack(padx=10, pady=10)

            icon_label = ttk.Label(msg_frame)
            if self._apply_icon(icon_label, "success", (32, 32)):
                icon_label.pack(side=tk.LEFT, padx=5)
            else:
                icon_label.destroy()
            ttk.Label(msg_frame, text="Download completed!", font=("", 10, "bold")).pack(side=tk.LEFT)

            btn_frame = ttk.Frame(msg_box)
            btn_frame.pack(pady=10)

            open_file_btn = ttk.Button(
                btn_frame,
                text="Open File",
                command=lambda: [open_file(), msg_box.destroy()]
            )
            self._apply_icon(open_file_btn, "file", (16, 16), compound=tk.LEFT)
            open_file_btn.pack(side=tk.LEFT, padx=10)

            open_folder_btn = ttk.Button(
                btn_frame,
                text="Open Folder",
                command=lambda: [open_folder(), msg_box.destroy()]
            )
            self._apply_icon(open_folder_btn, "folder", (16, 16), compound=tk.LEFT)
            open_folder_btn.pack(side=tk.LEFT, padx=10)

            close_btn = ttk.Button(
                btn_frame,
                text="Close",
                command=msg_box.destroy
            )
            self._apply_icon(close_btn, "close", (16, 16), compound=tk.LEFT)
            close_btn.pack(side=tk.LEFT, padx=10)
            
            # Update history dialog if open
            if self.history_dialog and self.history_dialog.winfo_exists():
                self.history_dialog.reload_and_update()
                
        else:
            self._show_status("Download failed", "Error")
            self._update_status_bar(f"Download failed: {error}", True)
            msg = f"Download failed"
            if error:
                msg += f": {error}"
            messagebox.showerror("Download", msg, parent=self)

    def _download_cancelled(self):
        # Fix: Use direct button state setting instead of the method
        self.download_btn['state'] = tk.NORMAL
        self.pause_btn['state'] = tk.DISABLED
        self.cancel_btn['state'] = tk.DISABLED
        self._is_downloading = False
        self._show_status("Download cancelled.", "Warning")
        self._update_status_bar("Download cancelled", True)
        messagebox.showinfo("Download", "Download cancelled by user.", parent=self)
        self._progress_stats = None
        
    # Helper function to set download button state
    def _set_download_button_state(self, enabled: bool) -> None:
        """Set the download button enabled/disabled state"""
        state = tk.NORMAL if enabled else tk.DISABLED
        self.download_btn['state'] = state
        
    def _download_with_error_handling(self, url, output, is_youtube, no_resume):
        # Import os if needed here
        import os
        
        try:
            # Remove speed timer start
            self._download(url, output, is_youtube, no_resume)
        except Exception as e:
            traceback.print_exc()
            self.after(0, self._download_done, False, str(e))
        finally:
            # Remove speed timer stop
            pass
            
    def _download(self, url: str, output: str, is_youtube: bool, no_resume: bool) -> None:
        def progress_callback(downloaded, total):
            import time
            if self.cancel_event.is_set():
                raise Exception("Download cancelled by user.")
            while not self.pause_event.is_set():
                if self.cancel_event.is_set():
                    raise Exception("Download cancelled by user.")
                time.sleep(0.1)
            if self.cancel_event.is_set():
                raise Exception("Download cancelled by user.")
            self._progress_callback(downloaded, total)

        cancelled = False
        success = False
        error_msg = None
        try:
            if is_youtube:
                import re
                match = re.match(r"(\d+)", self.quality_var.get())
                format_id = match.group(1) if match else 'best'
                def yt_progress_hook(d):
                    if self.cancel_event.is_set():
                        raise Exception("Download cancelled by user.")
                    if d.get('status') == 'downloading':
                        downloaded = d.get('downloaded_bytes', 0)
                        total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                        progress_callback(downloaded, total)
                    elif d.get('status') == 'finished':
                        total = d.get('total_bytes') or d.get('total_bytes_estimate') or d.get('downloaded_bytes', 0)
                        progress_callback(total, total)
                ydl_opts = {
                    'format': format_id,
                    'progress_hooks': [yt_progress_hook],
                    'outtmpl': output
                }
                import yt_dlp
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                success = True
            else:
                success = download_file(url, output, not no_resume, progress_callback, override_confirm=True)
                
                import os
                if not success and os.path.exists(output) and os.path.getsize(output) > 0:
                    print("File exists and has content, marking as successful despite return value")
                    success = True
        except Exception as e:
            if str(e) == "Download cancelled by user.":
                cancelled = True
            else:
                error_msg = str(e)
                import traceback
                print(traceback.format_exc())
        
        if cancelled:
            self.after(0, self._download_cancelled)
        else:
            self.after(0, self._download_done, success, error_msg)
            
    def open_settings(self):
        """Open settings dialog"""
        SettingsDialog(self)
        
    def _create_fallback_icons(self):
        """Create fallback_icons.py file for icons"""
        fallback_path = os.path.join(os.path.dirname(__file__), 'fallback_icons.py')
        with open(fallback_path, 'w') as f:
            f.write('''"""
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
''')

    def _show_status(self, message, status_type="Info"):
        """Update status message with appropriate styling"""
        self.status_label.config(text=message)
        if status_type == "Success":
            self.status_label.config(style="Success.TLabel")
        elif status_type == "Error":
            self.status_label.config(style="Error.TLabel")
        elif status_type == "Warning":
            self.status_label.config(style="Warning.TLabel")
        elif status_type == "Info":
            self.status_label.config(style="Info.TLabel")
        else:
            self.status_label.config(style="TLabel")  # Default style

    def _update_status_bar(self, message, is_idle=False):
        """Update the status bar with the given message"""
        self.status_bar.configure(text=message)
        
        if is_idle:
            self.network_indicator.configure(foreground="gray", text="⚫")
            self.download_status.configure(text="Idle")
        else:
            self.network_indicator.configure(foreground="green", text="⚫")
            if self.pause_event.is_set():
                self.download_status.configure(text="Downloading")
            else:
                self.download_status.configure(text="Paused")

    def _toggle_youtube_options(self):
        """Toggle visibility of YouTube quality options"""
        if self.youtube_var.get():
            self.quality_label.pack(side=tk.LEFT)
            if self.quality_icon:
                self.quality_icon.pack(side=tk.LEFT, padx=2)
            self.quality_combo.grid()
            self._populate_youtube_qualities()
        else:
            self.quality_label.pack_forget()
            if self.quality_icon:
                self.quality_icon.pack_forget()
            self.quality_combo.grid_remove()

    def _populate_youtube_qualities(self):
        """Fetch available YouTube video qualities"""
        url = self.url_var.get().strip()
        self.quality_combo['values'] = ['Updating...']
        self.quality_var.set('Updating...')
        self.quality_combo.update_idletasks()
        self._show_status("Fetching available video qualities...", "Info")
        self.update_idletasks()
        if not url:
            self.quality_combo['values'] = []
            self.quality_var.set('')
            return
        try:
            import yt_dlp
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info = ydl.extract_info(url, download=False)
                formats = info.get('formats', [])
                video_formats = []
                for f in formats:
                    if f.get('vcodec') != 'none' and f.get('acodec') != 'none' and f.get('ext') in ('mp4', 'webm', 'mkv'):
                        height = f.get('height')
                        fps = f.get('fps')
                        ext = f.get('ext')
                        format_id = f.get('format_id')
                        note = f.get('format_note', '')
                        label = f"{format_id} - {height}p {note} {ext}"
                        video_formats.append(label)
                if video_formats:
                    self.quality_combo['values'] = video_formats
                    self.quality_var.set(video_formats[0])
                else:
                    self.quality_combo['values'] = ['best']
                    self.quality_var.set('best')
            self._show_status("Available qualities updated.", "Success")
        except Exception:
            self.quality_combo['values'] = ['best']
            self.quality_var.set('best')
            self._show_status("Could not fetch video qualities.", "Warning")

    def _show_about(self):
        about_window = tk.Toplevel(self)
        about_window.title("About")
        about_window.resizable(False, False)
        about_window.grab_set()
        # Use centralized helper for consistent icon across dialogs
        set_window_icon(about_window, self.logo_photo)
        frame = ttk.Frame(about_window, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # App name at the top
        ttk.Label(frame, text="Flash Download Manager", font=("", 18, "bold")).pack(pady=(0, 16))

        # Logo image below the name (larger size)
        if self.logo_photo:
            logo_label = ttk.Label(frame, image=self.logo_photo)
            logo_label.image = self.logo_photo
            logo_label.pack(pady=(0, 16))
        
        # Other info below the logo
        ttk.Label(frame, text="Version 1.0.1", font=("", 12)).pack()
        ttk.Label(frame, text="A powerful download management application", font=("", 11)).pack(pady=7)
        ttk.Separator(frame).pack(fill=tk.X, pady=12)
        ttk.Label(frame, text="© 2025").pack()
        ttk.Label(frame, text="Developed By: Huthayfa (App Core and Functions), Amr (UI and Experience).").pack()
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=14)
        
        close_btn = ttk.Button(button_frame, text="Close", command=about_window.destroy)
        close_btn.pack()
        
        # Bind the close button to the Escape key
        about_window.bind("<Escape>", lambda e: about_window.destroy())

    def _check_clipboard_for_url(self):
        try:
            clipboard = self.clipboard_get()
            if clipboard != self._last_clipboard_url and self._is_downloadable_url(clipboard):
                now = time.time()
                # Enforce cooldown between prompts to prevent rapid popups
                if now - self._last_clipboard_prompt_ts >= self._clipboard_prompt_cooldown:
                    self._last_clipboard_url = clipboard
                    self._last_clipboard_prompt_ts = now
                    # Optionally: auto-fill or prompt user
                    if messagebox.askyesno("Detected Download Link", f"Download this URL?\n{clipboard}", parent=self):
                        self.url_var.set(clipboard)
            # else: ignore
        except Exception:
            pass  # Clipboard empty or not text
        self.after(1000, self._check_clipboard_for_url)  # Check again in 1 second

    def _is_downloadable_url(self, url):
        # Simple check for http(s) URLs
        return re.match(r'^https?://', url)

def show_splash():
    import tkinter as tk
    from PIL import Image, ImageTk

    splash = tk.Tk()
    splash.overrideredirect(True)
    splash.geometry("350x350")
    splash.configure(bg="white")

    # Center the splash on the screen
    splash.update_idletasks()
    width = 350
    height = 350
    x = (splash.winfo_screenwidth() // 2) - (width // 2)
    y = (splash.winfo_screenheight() // 2) - (height // 2)
    splash.geometry(f"{width}x{height}+{x}+{y}")

    logo_path = resource_path("logo.png")
    icon_path = resource_path("logo.ico")
    if os.path.exists(logo_path):
        img = Image.open(logo_path)
        img = img.resize((128, 128), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        logo_label = tk.Label(splash, image=photo, bg="white")
        logo_label.image = photo
        logo_label.pack(pady=(40, 10))
    try:
        if os.path.exists(icon_path):
            splash.iconbitmap(icon_path)
    except Exception:
        pass
    tk.Label(splash, text="Flash Download Manager", font=("Arial", 18, "bold"), bg="white").pack(pady=(0, 5))
    tk.Label(splash, text="Version 1.0.1", font=("Arial", 12), bg="white").pack()
    tk.Label(splash, text="Loading...", font=("Arial", 11), bg="white", fg="#888").pack(pady=(20, 0))

    splash.after(1800, splash.destroy)  # Show for 1.8 seconds
    splash.mainloop()

def main() -> None:
    """Entry point used by console_scripts and direct execution."""
    try:
        show_splash()
        app = DownloaderGUI()
        app.mainloop()
    except Exception as e:
        print(f"Error starting application: {e}")
        traceback.print_exc()

# Add this code to run the application when the script is executed directly
if __name__ == "__main__":
    main()