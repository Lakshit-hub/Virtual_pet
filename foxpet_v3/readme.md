# 🦊 FoxPet — Minecraft-Style Windows Desktop Pet

A lightweight, 2D blocky Minecraft-inspired desktop companion built with **Python** and **PySide6**. FoxPet lives right on your Windows wallpaper—roaming, running, jumping, and curling up to sleep on its own—with a right-click toggle to float above all open apps whenever you want.

## ✨ Controls & Features
- **2D Blocky Voxel Art:** Crisp pixel-art fox (`144×128`) with smooth left/right flipping and `Zzz` sleep animations.
- **Autonomous Behavior:** Naturally decides when to stand, roam, walk, run, jump, or take a nap based on internal timers.
- **Desktop-Only Mode (Default):** Uses Win32 `SetWindowPos` (`HWND_BOTTOM` + `SWP_NOACTIVATE`) so the fox stays pinned to your wallpaper without stealing focus or popping over open apps, browsers, or games—and survives `Win + D` (Show Desktop).
- **Float Above Everything Toggle:** Right-click anytime to toggle **"Float above all windows"** on or off.
- **Manual Controls & Tray:** Drag the fox across multi-monitor setups, put it to sleep/wake it up manually via right-click, or manage it from the Windows System Tray.

---

## 🚀 Step-by-Step Setup Guide (For Friends)

### Prerequisites
- **Windows 10 or 11**
- **Python 3.11 or newer** installed ([Download Python](https://python.org) — *make sure to check **"Add Python to PATH"** during installation*).

### Step 1: Download the Code
- **Option A (No Git needed):** Click the green **`<> Code`** button at the top of this page → click **Download ZIP** → extract the ZIP folder to your Desktop.
- **Option B (Using Git):**
  ```bash
  git clone https://github.com
  cd FoxPet
  ```

### Step 2: Open Terminal in the Project Folder
1. Open the extracted **`FoxPet`** folder (where `main.py` is located).
2. Click the File Explorer address bar at the top, type `cmd`, and press **Enter**.

### Step 3: Install & Run
Run these commands one by one in the Command Prompt window:
```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

*(Next time you want to launch it, just open `cmd` in the folder and run `.venv\Scripts\python.exe main.py`.)*

---

## 🏗️ Project Structure
```text
FoxPet/
├── main.py              # Entry point
├── requirements.txt     # PySide6 & pytest
├── foxpet/
│   ├── core/            # Pure-Python state machine & autonomous behavior
│   ├── app/             # PySide6 transparent window, Win32 Z-order & tray
│   └── render/          # 2D Minecraft-style renderer & animations
└── tests/               # Unit tests (run with: python -m pytest)
```

## 🤝 Contributing (For Collaborators)
1. Clone the repository: `git clone https://github.com`
2. Create a new branch for your feature (`git checkout -b feature-name`).
3. Keep logic (`foxpet/core/`), windowing (`foxpet/app/`), and drawing (`foxpet/render/`) separate.
4. Run `python -m pytest` before pushing your changes.
