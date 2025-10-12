"""
Utility script to fix or create a valid history.json file.
Run this if your download history isn't showing in the application.
"""

import os
import json
import sys
import time

def fix_history_file():
    """Check if history.json exists, is valid, and fix it if necessary"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    history_path = os.path.join(script_dir, 'history.json')
    
    print(f"Checking history file at: {history_path}")
    
    # If file doesn't exist, create it with empty list
    if not os.path.exists(history_path):
        print("History file not found. Creating new empty history file.")
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump([], f, indent=2)
        print("Created empty history.json file.")
        return True
        
    # Try to load the file
    try:
        with open(history_path, 'r', encoding='utf-8') as f:
            history = json.load(f)
            
        # Check if it's a list
        if not isinstance(history, list):
            print("History file exists but is not a valid list. Resetting to empty list.")
            with open(history_path, 'w', encoding='utf-8') as f:
                json.dump([], f, indent=2)
            return True
            
        print(f"History file is valid and contains {len(history)} entries.")
        return True
        
    except json.JSONDecodeError:
        print("History file is corrupt. Creating backup and resetting.")
        # Create backup
        backup_path = f"{history_path}.bak.{int(time.time())}"
        try:
            with open(history_path, 'r', encoding='utf-8') as f_in:
                with open(backup_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(f_in.read())
            print(f"Created backup at: {backup_path}")
        except Exception as e:
            print(f"Couldn't create backup: {e}")
        
        # Create new empty file
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump([], f, indent=2)
        print("Reset history.json to empty list.")
        return True
        
    except Exception as e:
        print(f"Unexpected error with history file: {e}")
        return False

if __name__ == "__main__":
    if fix_history_file():
        print("History file is now valid. You can close this window.")
    else:
        print("Could not fix history file. You may need to manually delete it.")
    
    if len(sys.argv) <= 1:  # Not run from command line
        input("Press Enter to exit...")
