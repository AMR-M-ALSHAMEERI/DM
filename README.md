<div align="center">

<img src="dm_app/logo.png" alt="Flash Download Manager Logo" width="150">

# ⚡ Flash Download Manager

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows%2010%2F11-blue.svg)](https://www.microsoft.com/windows)
[![Python](https://img.shields.io/badge/Python-3.x-yellow.svg)](https://www.python.org/)
[![Version](https://img.shields.io/badge/Version-1.0.1-brightgreen.svg)](https://github.com/AMR-M-ALSHAMEERI/DM)

**Fast, simple, and reliable downloads for Windows with a clean GUI.**

Supports direct file URLs and YouTube videos (via yt-dlp), with resume/pause/cancel and clear progress (percentage, speed, ETA).

[📥 Download Setup](dist/FlashDownloadManagerSetup.exe) · [📖 Documentation](#-features) · [🐛 Report Bug](https://github.com/AMR-M-ALSHAMEERI/DM/issues)

</div>

---

## 📦 Install (Windows)

1. Download [`FlashDownloadManagerSetup.exe`](dist/FlashDownloadManagerSetup.exe) from this repository
2. Run the setup - it will:
   - Install to "Program Files" by default
   - Create a Start Menu shortcut (and optionally a Desktop shortcut)

## 🚀 Run

1. Launch **Flash Download Manager** from the Start Menu (or Desktop if you chose the shortcut)
2. Paste a URL, choose options if needed, and start the download
3. For YouTube, enable YouTube mode and pick the desired quality

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📥 Direct Downloads | Download from direct URLs with resume, pause, and cancel |
| 🎬 YouTube Support | YouTube downloads with quality selection (via yt-dlp) |
| 📊 Real-time Progress | Percentage, speed, and ETA display |
| 🔍 Auto Detection | Automatic filename and type detection |
| 📂 Quick Access | Open file or folder after completion |
| ⚠️ Error Handling | Friendly error messages and recovery |

## 📋 Requirements

- **OS:** Windows 10/11
- **Network:** Internet connection
- **Optional:** ffmpeg in PATH for the best YouTube experience (muxing/merging)

## 🗑️ Uninstall

Use "Add or Remove Programs" in Windows Settings, or the Uninstall shortcut from the Start Menu entry.

---

## 🛠️ Developer Notes

If you intend to work on the app:
- The GUI is built with **Tkinter** and packaged with **PyInstaller**
- The installer is created with **Inno Setup** - the repository keeps only the built setup EXE; installer scripts are intentionally excluded

> **Tip:** When modifying icons/assets in the app, ensure the application icon is embedded in the executable and set at runtime so it appears in the title bar and taskbar.

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| Taskbar icon missing after update | Unpin, run the app once, then pin again |
| YouTube issues | Ensure yt-dlp can access the video; for best results, have ffmpeg available in PATH |

---

## 👤 Author

**AMR-M-ALSHAMEERI**

- GitHub: [@AMR-M-ALSHAMEERI](https://github.com/AMR-M-ALSHAMEERI)

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

⭐ **Star this repository if you find it helpful!** ⭐

</div>
