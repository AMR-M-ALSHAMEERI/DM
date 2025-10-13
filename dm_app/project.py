"""
File Downloader with Resume & YouTube Support
CS50P Final Project

Features:
- File downloads with resume capability
- YouTube video downloads
- Progress tracking
- URL validation
"""


import argparse
import os
import requests
from urllib.parse import urlparse
from typing import Callable, Optional, Tuple
import mimetypes
import yt_dlp
from tqdm import tqdm
import json
import time
import shutil


def main() -> int:
    """
    Main entry point for the file downloader program.
    Returns:
        int: Exit code (0 for success, 1 for failure)
    """
    parser = argparse.ArgumentParser(
        description="Download files or YouTube videos with resume capability",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Regular file: python project.py https://example.com/file.txt
  YouTube: python project.py --youtube https://youtube.com/watch?v=ID 
        """
    )
    parser.add_argument("url", help="URL to download from")
    parser.add_argument("-o", "--output", help="Output filename")
    parser.add_argument(
        "--youtube", 
        action="store_true", 
        help="Use YouTube download mode"
    )

    args = parser.parse_args()

    try:
        if args.youtube:
            success = download_youtube(args.url)
        else:
            # Provide default resume=True, as there is no args.no_resume
            success = download_file(
                args.url,
                args.output,
                resume=True
            )
        if not success:
            return 1
        return 0
    except KeyboardInterrupt:
        print("\nDownload cancelled by user")
        return 1

def _validate_file_size(size: int) -> bool:
    """
    Validate that file size is within reasonable limits.
    
    Args:
        size: File size in bytes
        
    Returns:
        bool: True if size is valid (between 0 and 10GB), False otherwise
    """
    MAX_SIZE = 10 * 1024 * 1024 * 1024  # 10GB limit to prevent excessive downloads
    return 0 < size < MAX_SIZE
def _get_remote_file_info(url: str) -> Tuple[int, str]:
    """
    Retrieve remote file metadata using HTTP HEAD request.
    
    Args:
        url: URL of the remote file
        
    Returns:
        tuple: (file_size, content_type) where file_size is in bytes
        
    Raises:
        ValueError: If file size exceeds maximum allowed limit
    """
    try:
        response = requests.head(url, allow_redirects=True)
        size = int(response.headers.get('content-length', 0))
        if size and not _validate_file_size(size):
            raise ValueError("File size too large (max 10GB)")
        content_type = response.headers.get('content-type', '').lower()
        return size, content_type
    except requests.RequestException:
        # HEAD request failed; return defaults to allow download attempt
        return 0, ''

def get_category(filename, content_type=None):
    """
    Determine file category based on extension or MIME type.
    
    Args:
        filename: Name of the file (used to extract extension)
        content_type: Optional MIME type from HTTP headers
        
    Returns:
        str: Category name ('Video', 'Audio', 'Document', 'Image', 'Archive', or 'Other')
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext in ['.mp4', '.avi', '.mov', '.mkv']:
        return 'Video'
    elif ext in ['.mp3', '.wav', '.aac']:
        return 'Audio'
    elif ext in ['.pdf', '.doc', '.docx', '.txt']:
        return 'Document'
    elif ext in ['.jpg', '.jpeg', '.png', '.gif']:
        return 'Image'
    elif ext in ['.zip', '.rar', '.7z']:
        return 'Archive'
    else:
        # Fallback to MIME type analysis if extension is unrecognized
        if content_type:
            if 'video' in content_type:
                return 'Video'
            if 'audio' in content_type:
                return 'Audio'
            if 'image' in content_type:
                return 'Image'
            if 'pdf' in content_type or 'document' in content_type:
                return 'Document'
        return 'Other'

def save_history_entry(entry):
    """
    Append a download entry to the history.json file.
    
    Args:
        entry: Dictionary containing download metadata (url, filename, timestamp, etc.)
        
    Note:
        Creates history.json if it doesn't exist. Handles corrupted files gracefully.
    """
    history_path = os.path.join(os.path.dirname(__file__), 'history.json')
    try:
        if os.path.exists(history_path):
            with open(history_path, 'r', encoding='utf-8') as f:
                try:
                    history = json.load(f)
                    if not isinstance(history, list):
                        history = []
                except Exception as e:
                    print(f"Error loading history.json: {e}")
                    history = []
        else:
            history = []
    except Exception as e:
        print(f"Error handling history file: {e}")
        history = []
    
    # Convert filename to absolute path for consistency
    entry["filename"] = os.path.abspath(entry["filename"])
    
    history.append(entry)
    try:
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2)
        print(f"History updated successfully. Now contains {len(history)} entries.")
    except Exception as e:
        print(f"Error saving history.json: {e}")

def download_file(
    url: str,
    filename: str = None,
    resume: bool = True,
    progress_callback: Optional[Callable[[int, int], None]] = None,
    override_confirm: bool = False,
) -> bool:
    """
    Download a file from the given URL with resume capability.
    
    Args:
        url: URL to download from
        filename: Optional custom filename to save as
        resume: Whether to attempt resuming partial downloads
        progress_callback: Function to call with download progress
        override_confirm: Skip overwrite confirmation (GUI has already handled it)
        
    Returns:
        bool: True if download successful, False otherwise
        
    Raises:
        ValueError: If file size exceeds limit
    """
    try:
        if not validate_url(url):
            print(f"Invalid or inaccessible URL: {url}")
            return False
            
        # Get file info with size validation
        try:
            total_size, content_type = _get_remote_file_info(url)
        except ValueError as e:
            print(f"Error: {str(e)}")
            return False
            
        if 'text/html' in content_type:
            print("Error: URL points to a webpage, not a downloadable file")
            return False
            
        # Generate filename if needed
        if filename is None:
            ext = mimetypes.guess_extension(content_type) or ''
            filename = os.path.basename(url.split('?')[0]) or f'downloaded_file{ext}'
        
        # Check if we can resume
        initial_pos = 0
        if os.path.exists(filename) and resume:
            initial_pos = os.path.getsize(filename)
            if total_size > 0 and initial_pos >= total_size:
                print(f"File {filename} is already fully downloaded")
                return True
            
            headers = {'Range': f'bytes={initial_pos}-'}
            mode = 'ab'  # Append mode for resume
        else:
            if os.path.exists(filename):
                # Check if we need to prompt for overwrite
                if override_confirm:
                    # GUI has already confirmed, just proceed with overwrite
                    headers = {}
                    mode = 'wb'
                elif progress_callback:
                    # In GUI mode but override not set, this shouldn't happen
                    # Default to safe behavior - don't overwrite without confirmation
                    print("Warning: Attempting to overwrite in GUI mode without confirmation")
                    return False
                else:
                    # CLI mode: prompt user for overwrite confirmation
                    response = input(f"File {filename} exists. Overwrite? (y/n): ")
                    if response.lower() != 'y':
                        print("Download cancelled")
                        return False
                    headers = {}
                    mode = 'wb'  # Overwrite mode
            else:
                headers = {}
                mode = 'wb'  # Write mode for fresh download
            
        # Initiate download with streaming enabled
        response = requests.get(url, stream=True, headers=headers)
        
        if resume and response.status_code == 206:  # HTTP 206: Partial Content
            print(f"Resuming download from {initial_pos} bytes")
        elif resume and initial_pos > 0:
            print("Resume not supported by server, starting fresh download")
            initial_pos = 0
            mode = 'wb'
        
        # Download with progress tracking
        if progress_callback:
            # GUI mode: use callback for progress updates
            downloaded = initial_pos
            with open(filename, mode) as file:
                for data in response.iter_content(chunk_size=1024):
                    size = file.write(data)
                    downloaded += size
                    progress_callback(downloaded, total_size)
            
            # Ensure final completion callback is sent
            if downloaded > 0:
                progress_callback(downloaded, max(downloaded, total_size))
        else:
            # CLI mode with tqdm progress bar
            with open(filename, mode) as file, \
                 tqdm(
                     desc=filename,
                     initial=initial_pos,
                     total=total_size,
                     unit='iB',
                     unit_scale=True,
                     unit_divisor=1024,
                 ) as progress_bar:
                for data in response.iter_content(chunk_size=1024):
                    size = file.write(data)
                    progress_bar.update(size)
        
        # Verify download completed successfully
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            print("Error: Download failed - empty or missing file")
            return False

        # Record successful download in history
        entry = {
            "url": url,
            "filename": os.path.abspath(filename),  # Ensure absolute path
            "timestamp": int(time.time()),
            "category": get_category(filename, content_type),
            "is_youtube": False,
            "status": "completed"
        }
        save_history_entry(entry)
        return True
        
    except requests.RequestException as e:
        print(f"Network error during download: {str(e)}")
        return False
    except IOError as e:
        print(f"File error during download: {str(e)}")
        return False
    except Exception as e:
        print(f"Unexpected error during download: {str(e)}")
        return False



def download_youtube(
    url: str, progress_callback: Optional[Callable[[int, int], None]] = None
) -> bool:
    """
    Download a YouTube video at the best available quality.
    
    Args:
        url: YouTube video URL
        progress_callback: Optional callback function for progress updates
        
    Returns:
        bool: True if download successful, False otherwise
    """
    try:
        # Validate YouTube URL format
        if not validate_url(url) or 'youtube.com' not in url:
            print("Invalid YouTube URL")
            return False

        def hook(d):
            """Progress hook for yt-dlp to report download status"""
            if progress_callback:
                if d.get('status') == 'downloading':
                    downloaded = d.get('downloaded_bytes', 0)
                    total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                    progress_callback(downloaded, total)
                elif d.get('status') == 'finished':
                    total = d.get('total_bytes') or d.get('total_bytes_estimate') or d.get('downloaded_bytes', 0)
                    progress_callback(total, total)
            _youtube_progress_hook(d)

        # Format selection strategy to maximize compatibility:
        # 1) Prefer: best MP4 video + best M4A audio (widely compatible)
        # 2) Fallback: best video+audio in any container
        # 3) Final fallback: single best available format
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo*+bestaudio/best',
            'progress_hooks': [hook],
            'outtmpl': '%(title)s.%(ext)s'
        }

        # Auto-detect and configure ffmpeg if available on system PATH
        try:
            ffmpeg_path = shutil.which('ffmpeg') or shutil.which('ffmpeg.exe')
            if ffmpeg_path:
                # Configure yt-dlp to use detected ffmpeg installation
                ydl_opts['ffmpeg_location'] = os.path.dirname(ffmpeg_path)
                ydl_opts['prefer_ffmpeg'] = True
                # Output format: MP4 for maximum compatibility
                ydl_opts['merge_output_format'] = 'mp4'
                # Use remuxer to avoid re-encoding (faster, lossless)
                ydl_opts['postprocessors'] = [
                    {
                        'key': 'FFmpegVideoRemuxer',
                        'preferedformat': 'mp4'
                    }
                ]
        except Exception:
            # ffmpeg detection failed; continue without it (may limit format options)
            pass

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print("Downloading video in best available quality...")
            ydl.download([url])
            # Extract metadata to determine output filename
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'youtube_video')
            ext = info.get('ext', 'mp4')
            filename = f"{title}.{ext}"
        # Record successful download in history
        entry = {
            "url": url,
            "filename": os.path.abspath(filename),
            "timestamp": int(time.time()),
            "category": "Video",
            "is_youtube": True,
            "status": "completed"
        }
        save_history_entry(entry)
        return True

    except Exception as e:
        print(f"YouTube download failed: {str(e)}")
        return False

def _youtube_progress_hook(d):
    """
    Display YouTube download progress in console (CLI mode).
    
    Args:
        d: Progress dictionary from yt-dlp containing status and metrics
    """
    if d['status'] == 'downloading':
        percentage = d.get('_percent_str', 'N/A')
        speed = d.get('_speed_str', 'N/A')
        eta = d.get('_eta_str', 'N/A')
        print(f"\rDownloading... {percentage} at {speed} (ETA: {eta})", end='')
    elif d['status'] == 'finished':
        print("\nDownload complete! Converting format...")

def validate_url(url: str) -> bool:
    """
    Validate URL format and accessibility.
    
    Args:
        url: URL string to validate
        
    Returns:
        bool: True if URL is well-formed and potentially accessible
        
    Note:
        Accepts HTTP 200, 206 (partial content), and 403 (forbidden) responses.
        Some servers block HEAD requests but allow GET, so 403 is treated as valid.
    """
    try:
        result = urlparse(url)
        is_valid = all([result.scheme, result.netloc])
        if not is_valid:
            return False
        if result.scheme not in ['http', 'https']:
            return False
        try:
            response = requests.head(url, allow_redirects=True, timeout=5)
            # Accept common success codes and 403 (servers that block HEAD requests)
            return response.status_code in [200, 206, 403]
        except requests.RequestException:
            # Network unavailable; assume URL is valid if format is correct
            return True
    except ValueError:
        return False

if __name__ == "__main__":
    main()
