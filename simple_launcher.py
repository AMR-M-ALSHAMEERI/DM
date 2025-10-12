"""
Simple launcher for the downloader application that catches and displays errors
"""

import tkinter as tk
import traceback

try:
    from gui import DownloaderGUI
    
    # Create and run the application with error handling
    app = DownloaderGUI()
    app.mainloop()
    
except Exception as e:
    # If something goes wrong, show an error window
    error_window = tk.Tk()
    error_window.title("Application Error")
    error_window.geometry("600x400")
    
    # Create a scrollable text area for the error message
    frame = tk.Frame(error_window)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    tk.Label(frame, text="An error occurred while starting the application:", 
             font=("", 10, "bold")).pack(anchor=tk.W)
    
    # Add scrollbars
    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    error_text = tk.Text(frame, wrap=tk.WORD, yscrollcommand=scrollbar.set)
    error_text.pack(fill=tk.BOTH, expand=True, pady=5)
    scrollbar.config(command=error_text.yview)
    
    # Insert error information
    error_text.insert(tk.END, f"Error: {str(e)}\n\n")
    error_text.insert(tk.END, "Traceback:\n")
    error_text.insert(tk.END, traceback.format_exc())
    
    # Add a close button
    tk.Button(error_window, text="Close", command=error_window.destroy).pack(pady=10)
    
    # Run the error window
    error_window.mainloop()
