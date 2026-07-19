# NEUTRON AI — Complete User Documentation

> **Version:** 1.0.0 · Build 2026  
> **Platform:** Windows (Primary) | Cross-Platform Foundation  
> **Interface:** Python CustomTkinter GUI  
> **Engine:** ChatterBot + spaCy NLP + System Automation Skills

---

## Table of Contents

1. [Overview](#1-overview)
2. [System Requirements](#2-system-requirements)
3. [Installation Guide](#3-installation-guide)
4. [Running the Application](#4-running-the-application)
5. [User Interface Walkthrough](#5-user-interface-walkthrough)
    - [5.1 Splash Screen](#51-splash-screen)
    - [5.2 Main Window Layout](#52-main-window-layout)
    - [5.3 Title Bar](#53-title-bar)
    - [5.4 Sidebar](#54-sidebar)
    - [5.5 Chat Area](#55-chat-area)
    - [5.6 Input Bar](#56-input-bar)
    - [5.7 Artifacts Panel](#57-artifacts-panel)
6. [Commands & Capabilities](#6-commands--capabilities)
    - [6.1 System Monitoring](#61-system-monitoring)
    - [6.2 System Control](#62-system-control)
    - [6.3 File Management](#63-file-management)
    - [6.4 Media Control](#64-media-control)
    - [6.5 Application Launching](#65-application-launching)
    - [6.6 Web Search & Navigation](#66-web-search--navigation)
    - [6.7 YouTube Integration](#67-youtube-integration)
    - [6.8 Wikipedia Lookup](#68-wikipedia-lookup)
    - [6.9 Weather](#69-weather)
    - [6.10 WhatsApp Messaging](#610-whatsapp-messaging)
    - [6.11 General Chat](#611-general-chat)
7. [Settings & Configuration](#7-settings--configuration)
    - [7.1 Themes](#71-themes)
    - [7.2 Text-to-Speech (TTS)](#72-text-to-speech-tts)
    - [7.3 Chat History Management](#73-chat-history-management)
    - [7.4 Configuration File (config.json)](#74-configuration-file-configjson)
8. [NLP & Intent Recognition](#8-nlp--intent-recognition)
    - [8.1 spaCy Integration](#81-spacy-integration)
    - [8.2 Pidgin/Nigerian Slang Support](#82-pidginnigerian-slang-support)
    - [8.3 Intent Pipeline](#83-intent-pipeline)
    - [8.4 Confidence Scoring](#84-confidence-scoring)
9. [Architecture Overview](#9-architecture-overview)
    - [9.1 File Structure](#91-file-structure)
    - [9.2 Core Modules](#92-core-modules)
    - [9.3 Skills System](#93-skills-system)
    - [9.4 Data Flow](#94-data-flow)
10. [Training the Chatbot](#10-training-the-chatbot)
11. [Building an Executable](#11-building-an-executable)
12. [Troubleshooting](#12-troubleshooting)

---

## 1. Overview

**NEUTRON AI** is a desktop virtual assistant that combines:

- **A modern chat interface** — frameless CustomTkinter window with dark/light themes, message bubbles, streaming text, and typing indicators.
- **System automation** — query CPU usage, memory, battery, disk; lock PC; take screenshots; manage files; control media playback; power commands.
- **Web integration** — Google search, YouTube playback and search, Wikipedia summaries, weather lookups, Google Maps, Google News, Google Images, and WhatsApp messaging.
- **Local NLP** — spaCy-powered intent detection with support for Nigerian Pidgin English slang, plus a ChatterBot conversational engine for general chat.
- **Real-time monitoring** — live CPU usage display in the Artifacts panel.

---

## 2. System Requirements

| Component | Requirement |
|-----------|-------------|
| **Operating System** | Windows 10 or 11 (primary); Linux/macOS partial support |
| **Python** | 3.10 or higher |
| **RAM** | 4 GB minimum (8 GB recommended) |
| **Disk Space** | ~500 MB for Python packages and models |
| **Internet** | Required for first-time spaCy model download, web search features, and Wikipedia |
| **Display** | 1280×720 minimum |

### Python Dependencies (from `requirements.txt`)

| Package | Version | Purpose |
|---------|---------|---------|
| `customtkinter` | ≥5.2.0 | Modern GUI framework (themed tkinter) |
| `chatterbot` | ≥1.0.4 | Conversational AI engine with SQL storage |
| `spacy` | ≥3.5.0 | Natural language processing and entity recognition |
| `pyperclip` | ≥1.8.2 | Clipboard access for copy-to-clipboard |
| `Pillow` | ≥9.5.0 | Image processing for icons |
| `pywhatkit` | ≥5.4.0 | YouTube playback, WhatsApp, Google search |
| `wikipedia` | ≥1.4.0 | Wikipedia API wrapper |
| `pyautogui` | ≥0.9.53 | GUI automation (screenshots, media keys, typing) |
| `pywin32` | ≥305 | Windows COM automation (SAPI TTS) |
| `pyttsx3` | ≥2.90 | Offline text-to-speech engine |

---

## 3. Installation Guide

### Step 1: Clone or Extract the Project

Place the NEUTRON project folder on your Desktop (or any location).

### Step 2: Create a Virtual Environment (Recommended)

```powershell
cd C:\Users\USER\Desktop\NEUTRON
python -m venv venv
.\venv\Scripts\activate
```

### Step 3: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Download the spaCy Language Model

```powershell
python -m spacy download en_core_web_sm
```

> **Note:** This step requires an internet connection. The model enables entity recognition (locations, names, etc.) for smarter intent detection.

### Step 5: (Optional) Scan Installed Applications

```powershell
python skills/app_scanner.py
```

This scans your Windows registry and creates `data/installed_apps.json`, allowing NEUTRON to launch your installed applications by name.

### Step 6: (Optional) Train the Chatbot

```powershell
python train.py
```

This trains the ChatterBot engine with conversational data from the `data/` directory (including Pidgin English conversations).

---

## 4. Running the Application

```powershell
cd C:\Users\USER\Desktop\NEUTRON
.\venv\Scripts\activate
python app.py
```

The application will:
1. Display a **premium splash screen** with a Hyperplexed-style "hacked text" animation on the NEUTRON logo.
2. Show cycling **usage tips** (e.g., "Try: 'What is my CPU usage?'").
3. Load the `AssistantEngine` in a background thread.
4. Transition to the main chat interface.

---

## 5. User Interface Walkthrough

### 5.1 Splash Screen

The splash screen appears on launch with:
- **White background** with subtle border (`#E2E8F0`)
- **860×520** frameless centered window
- **Cyan accent bar** (3px) at the top
- **"NEUTRON"** text in Poppins Black 56pt with a **hacked text scramble animation**:
  - Characters cycle through random letters/symbols before settling into the final word.
  - The scramble re-triggers every 3 seconds for a fresh digital effect.
- **"Intelligent AI Assistant"** tag line (muted gray)
- **Cycling loading tips** — real command suggestions like "Try: 'Empty recycle bin'"
- **Status text** with animated dots (e.g., "Syncing local database pipelines...")
- **Smooth indeterminate progress bar** with sine-wave sliding animation
- **Version info** at the bottom ("v1.0.0 · build 2026")

### 5.2 Main Window Layout

The main interface is an **1300×850 frameless** window divided into three columns:

```
┌─────────────────────────┬──────────────────────────────┬────────────────┐
│    SIDEBAR (260px)      │     CHAT AREA (flexible)     │ ARTIFACTS (300px)│
│                         │                              │                │
│  ┌───────────────────┐  │  ┌────────────────────────┐  │ ┌──────────┐  │
│  │   New Chat Button  │  │  │  Message Bubbles       │  │ │ CPU: 45% │  │
│  ├───────────────────┤  │  │  (scrollable)           │  │ │ ██████░  │  │
│  │   HISTORY          │  │  │                        │  │ └──────────┘  │
│  │   • previous chat  │  │  │                        │  │                │
│  │   • previous chat  │  │  └────────────────────────┘  │                │
│  ├───────────────────┤  │  ┌────────────────────────┐  │                │
│  │   Profile: JD      │  │  │  Input Bar             │  │                │
│  └───────────────────┘  │  └────────────────────────┘  │                │
└─────────────────────────┴──────────────────────────────┴────────────────┘
```

### 5.3 Title Bar

The custom title bar sits at the top and contains:
- **"NEUTRON AI"** app title (left-aligned)
- **☰** — toggle Artifacts panel visibility
- **—** — minimize window
- **⬜** — maximize/restore window
- **✕** — close application (performs clean shutdown)

The title bar is **draggable** — click and drag to move the frameless window.

### 5.4 Sidebar

Located on the left (260px fixed width):

**New Chat Button** — Cyan/indigo button that clears the current conversation and reloads the chat history.

**HISTORY Section** — Shows the 5 most recent unique user messages from the database. Click any history item to insert it into the input field. Each item has a tooltip saying "Revisit: {item}".

**Appearance Mode Toggle** — Switch between Dark and Light mode.

**Profile Section** — Displays "JD" avatar and "John Doe" name.

**App Settings Button** — Opens the settings window.

### 5.5 Chat Area

The central chat interface features:
- **Message bubbles** — user messages aligned right (accent color), bot messages aligned left (surface color)
- **Streaming text** — bot responses appear character by character (15ms interval) for a typing effect
- **Copy button** — each bot message has a copy icon that copies content to clipboard
- **Wikipedia badge** — Wikipedia responses show a green "✓ VERIFIED SOURCE (WIKIPEDIA)" badge
- **File buttons** — file search results show clickable "📂 Open: {filename}" buttons
- **Typing indicator** — animated dots bubble while NEUTRON is generating a response
- **Auto-scroll** — chat automatically scrolls to the latest message

### 5.6 Input Bar

The sticky input bar at the bottom features:
- **Attach button** (paperclip icon — placeholder)
- **Text entry field** — placeholder text: "Ask NEUTRON anything..."
- **Glow effect** — the border animates between default and accent colors on focus in/out
- **Send button** (paper plane icon) — submits the message
- **Voice button** (microphone icon — placeholder)
- **Keyboard shortcut:** Press `Enter` to send a message

### 5.7 Artifacts Panel

The right panel (300px) displays:
- **"ARTIFACTS"** header label
- **System Health Monitor** — shows live CPU usage percentage and a color-coded progress bar
  - Updates every 5 seconds via a background thread (thread-safe queue-based polling)
- Placeholder text for future code snippets or data display
- Toggle visibility using the **☰** button on the title bar

---

## 6. Commands & Capabilities

### 6.1 System Monitoring

| Command Examples | What It Does |
|-----------------|--------------|
| "What is my CPU usage?" | Fetches CPU load percentage via PowerShell |
| "How much RAM is used?" | Reports memory usage percentage |
| "What is my battery level?" | Shows remaining battery charge |
| "How much disk space is used?" | Reports C: drive usage |
| "System uptime" | Shows days, hours, minutes since last boot |
| "What time is it?" | Returns current time |
| "What's today's date?" | Returns current date |
| "My IP address" | Shows local network IP |

> **Source:** `skills/system_control.py` — uses Windows PowerShell WMI/CIM queries via `asyncio.create_subprocess_exec`.

### 6.2 System Control

| Command Examples | What It Does |
|-----------------|--------------|
| "Lock my PC" | Locks the workstation immediately |
| "Take a screenshot" | Captures screen and saves as PNG with timestamp |
| "Empty recycle bin" | Clears the Windows Recycle Bin |
| "Shutdown the system" | Initiates shutdown (with confirmation dialog) |
| "Restart the system" | Initiates restart (with confirmation dialog) |
| "Volume up" | Increases system volume (pyautogui) |
| "Mute" | Toggles volume mute |

> **Destructive commands** (shutdown, restart, delete file) trigger a **confirmation dialog** before execution.

### 6.3 File Management

| Command Examples | What It Does |
|-----------------|--------------|
| "Create file notes.txt" | Creates a file on the Desktop |
| "Create file report.txt with content Hello World" | Creates file with content |
| "Delete file notes.txt" | Deletes file (with confirmation) |
| "Rename file notes.txt to journal.txt" | Renames a file |
| "Type a document about AI" | Opens Notepad and types the content |
| "Open Downloads folder" | Opens folder in Windows Explorer |

> Files are created on the Desktop unless an absolute path is provided.

### 6.4 Media Control

| Command Examples | What It Does |
|-----------------|--------------|
| "Play music" | Simulates play/pause media key |
| "Next song" | Simulates next track media key |
| "Previous song" | Simulates previous track media key |
| "Volume up" | Volume up media key |
| "Volume down" | Volume down media key |
| "Mute" | Volume mute toggle |

> Uses `pyautogui.press()` to simulate keyboard media keys.

### 6.5 Application Launching

| Command Examples | What It Does |
|-----------------|--------------|
| "Open Notepad" | Launches notepad.exe |
| "Launch Calculator" | Launches calc.exe |
| "Open Chrome" | Launches chrome.exe |
| "Open Task Manager" | Launches taskmgr.exe |
| "Open Settings" | Opens Windows Settings app |
| (Any installed app) | Launches any app scanned by `app_scanner.py` |

> The system first checks `data/installed_apps.json` for scanned applications, then falls back to a built-in `APP_MAP` for common apps.

### 6.6 Web Search & Navigation

| Command Examples | What It Does |
|-----------------|--------------|
| "Search for cats" | Opens Google search results |
| "Google Python tutorial" | Opens Google search results |
| "Open https://example.com" | Opens URL in default browser |
| "Go to github.com" | Opens website in default browser |
| "Google Maps New York" | Opens Google Maps for location |
| "Google Images sunset" | Opens Google Images search |
| "Google News technology" | Opens Google News search |

### 6.7 YouTube Integration

| Command Examples | What It Does |
|-----------------|--------------|
| "Play despacito on YouTube" | Plays video in browser via pywhatkit |
| "Play never gonna give you up" | Searches and plays on YouTube |
| "YouTube search python tutorial" | Opens YouTube search results page |

### 6.8 Wikipedia Lookup

| Command Examples | What It Does |
|-----------------|--------------|
| "Tell me about AI" | Fetches 2-sentence Wikipedia summary |
| "What is machine learning?" | Wikipedia summary (question detection) |
| "Who is Albert Einstein?" | Wikipedia summary (entity detection) |

> Responses are badged with "✓ VERIFIED SOURCE (WIKIPEDIA)" in green.

### 6.9 Weather

| Command Examples | What It Does |
|-----------------|--------------|
| "Weather in London" | Opens Google weather search for London |
| "Temperature in New York" | Opens weather for New York |
| "Forecast for Paris" | Opens weather for Paris |

### 6.10 WhatsApp Messaging

| Command Examples | What It Does |
|-----------------|--------------|
| "WhatsApp +1234567890 Hello there" | Sends WhatsApp message via pywhatkit |

> Opens WhatsApp Web in the browser and sends the message. Takes ~15 seconds to complete.

### 6.11 General Chat

For anything not matching a specific command, NEUTRON uses the **ChatterBot** engine to generate conversational responses. The bot is trained on:

- Standard English conversations (`data/conversations.yml`)
- Nigerian Pidgin English conversations (`data/conversations-pidgin.yml`, `data/conversation-naija.yml`, `data/conversation-gehgeh.yml`)
- Sassy/personality-driven responses (`data/conversations-sassy.yml`)

Example general chat interactions:
- "Hello" → "Systems online. Greetings! How can NEUTRON assist you today?"
- "Who are you?" → "I am NEUTRON, an advanced AI assistant designed to optimize your workflow and manage your system."
- "How are you?" → General conversational response
- Pidgin: "How far?" → Processed through Pidgin preprocessor before intent detection

---

## 7. Settings & Configuration

Access the settings window by clicking **"App Settings"** in the sidebar.

### 7.1 Themes

- **Three options:** System, Dark, Light
- Changes are saved to `config.json` and persist across sessions
- The sidebar switch stays in sync with the settings window

### 7.2 Text-to-Speech (TTS)

- **Enable/Disable TTS** toggle switch
- **TTS Engine** dropdown with three options:
  - **Windows SAPI (Default):** Uses Windows built-in SAPI voice via `win32com.client`
  - **pyttsx3 (Offline):** Cross-platform offline TTS engine
  - **Disabled:** No voice output
- Settings persist in `config.json`

### 7.3 Chat History Management

- **"Clear All" button** in Settings → Chat History clears all messages and reloads sidebar history
- History is stored in SQLite database (`database/database.db`) via ChatterBot's storage adapter
- The sidebar shows the last 5 unique messages (filtered by length: 2–40 characters)

### 7.4 Configuration File (config.json)

Location: `config.json` in the project root.

Key settings:

```json
{
    "user_name": "User",
    "assistant_name": "NEUTRON",
    "theme": "Dark",
    "tts_rate": 150,
    "confidence_threshold": 0.5,
    "db_path": "database/database.db",
    "colors": {
        "bg": ["#F8FAFC", "#0B0F1A"],
        "sidebar": ["#F1F5F9", "#0F172A"],
        "accent": ["#0891B2", "#6366F1"],
        "surface": ["#FFFFFF", "#1E293B"],
        "artifacts": ["#F6F8FA", "#161B22"]
    },
    "pidgin_mapping": { ... },
    "tts_engine": "pyttsx3"
}
```

- Colors are stored as `[light_mode_hex, dark_mode_hex]` tuples
- `pidgin_mapping` maps Nigerian Pidgin phrases to standard English (140+ mappings)
- `tts_engine` can be `"sapi"`, `"pyttsx3"`, or `"off"`

---

## 8. NLP & Intent Recognition

### 8.1 spaCy Integration

NEUTRON uses **spaCy** (`en_core_web_sm`) for advanced natural language understanding:
- **Lemmatization:** "running", "ran", "runs" all recognized as "run"
- **Named Entity Recognition:** Detects locations (GPE), people (PERSON), organizations (ORG), etc.
- **Part-of-Speech Tagging:** Identifies questions by detecting interrogative pronouns (WDT, WP, WRB)

If the spaCy model is not installed, the system falls back to simple keyword matching.

### 8.2 Pidgin/Nigerian Slang Support

The `PidginPreprocessor` (`assets/pidgin_preprocessing.py`) normalizes Nigerian Pidgin English before intent detection:

| Slang | Normalized |
|-------|-----------|
| "How far?" / "How you dey?" | "how are you" |
| "Wetin dey happen?" | "what is happening" |
| "Abeg help me" | "please help me" |
| "I no understand" | "i do not understand" |
| "You sabi am?" | "do you know it" |
| "Oga" | "sir" |
| "Nawa o" | "this is surprising" |

> 140+ mappings are defined in `config.json` under `pidgin_mapping`.

### 8.3 Intent Pipeline

The `detect_intent()` method in `core/nlp.py` follows this priority order:

1. **Command prefix `/`** → Direct to general chat
2. **Weather detection** → Regex + spaCy NER for location extraction
3. **File management** → Regex for create/delete/rename patterns
4. **YouTube & web skills** → Keyword detection (play, search, etc.)
5. **System commands** → spaCy lemma matching (cpu, memory, lock, etc.)
6. **Media control** → Keyword matching (play, pause, volume)
7. **Application launching** → Check scanned apps + APP_MAP
8. **Wikipedia** → Question detection + entity extraction via spaCy
9. **Web search** → Fallback search intent
10. **General chat** → Passed to ChatterBot

### 8.4 Confidence Scoring

The `ConfidenceScorer` (`assets/init.py`) calculates a composite score:

```
Composite Score = (Similarity × 0.5) + (Intent Signal × 0.3) × Trust Multiplier - Penalties
```

- **Similarity:** Raw match score from ChatterBot's BestMatch adapter
- **Intent Signal:** 1.0 for specific skill matches, 0.2 for general chat
- **Trust Multiplier:** Adapts during session based on feedback (starts at 1.0, range 0.5–1.5)
- **Penalties:** -0.3 for single-word inputs
- **Final calibration:** Sigmoid function maps score to a 0–1 probability curve

Behavior thresholds:
- **> 0.75:** "confident" — direct response
- **> 0.45:** "uncertain" — may add clarification
- **≤ 0.45:** "fallback" — uses random fallback responses

---

## 9. Architecture Overview

### 9.1 File Structure

```
NEUTRON/
├── app.py                          # Main entry point: SplashScreen + NeutronUI
├── config.json                     # User configuration (theme, TTS, colors, pidgin map)
├── requirements.txt                # Python dependencies
├── train.py                        # ChatterBot training script
├── build_app.ps1                   # PowerShell build script
├── NEUTRON AI.spec                 # PyInstaller spec file
│
├── core/
│   ├── __init__.py
│   ├── engine.py                   # AssistantEngine: command map, chatbot, TTS
│   ├── nlp.py                      # NLPProcessor: intent detection with spaCy
│   └── utils.py                    # resource_path() helper for PyInstaller
│
├── skills/
│   ├── __init__.py
│   ├── system_control.py           # System stats, lock, screenshot, file ops
│   ├── web_search.py               # Google, YouTube, Wikipedia, WhatsApp
│   └── app_scanner.py              # Windows registry app scanner
│
├── assets/
│   ├── init.py                     # ConfidenceScorer, logic adapters, fallbacks
│   ├── custom_adapters.py          # Custom ChatterBot logic adapters
│   ├── pidgin_preprocessing.py     # Pidgin English normalizer + training data
│   ├── fonts/                      # Poppins Black & Regular TTF files
│   └── icons/                      # UI icons (send, mic, copy, etc.)
│
├── data/
│   ├── conversations.yml           # Standard English training data
│   ├── conversations-pidgin.yml    # Pidgin English training data
│   ├── conversations-sassy.yml     # Sassy personality responses
│   ├── conversation-naija.yml      # Naija slang conversations
│   ├── conversation-gehgeh.yml     # Additional Pidgin data
│   ├── installed_apps.json         # Scanned installed applications
│   └── intents.py                  # APP_MAP and SYSTEM_KEYWORDS
│
├── database/
│   └── database.db                 # SQLite database (chatterbot storage)
│
└── nlp/                            # (reserved for future NLP models)
```

### 9.2 Core Modules

| Module | Class/File | Responsibility |
|--------|-----------|----------------|
| `app.py` | `SplashScreen` | Animated loading screen with scrambled text, tips, progress bar |
| `app.py` | `NeutronUI` | Main window: layout, chat bubbles, input, sidebar, settings |
| `app.py` | `CTkTooltip` | Hover tooltip helper for widgets |
| `core/engine.py` | `AssistantEngine` | Command dispatch, chatbot integration, TTS, history |
| `core/nlp.py` | `NLPProcessor` | Intent detection via spaCy + regex + keyword matching |
| `assets/init.py` | `ConfidenceScorer` | Adaptive confidence calculation and behavior thresholds |
| `skills/system_control.py` | Functions | System stats, lock, screenshot, file ops, power commands |
| `skills/web_search.py` | Functions | Google, YouTube, Wikipedia, WhatsApp, Maps, News, Images |

### 9.3 Skills System

NEUTRON uses a **Command Pattern** architecture:

```python
self.command_map = {
    "system_stat": self._handle_system_stat,
    "network_stat": self._handle_network_stat,
    "lock_system": self._handle_lock_system,
    "screenshot": self._handle_screenshot,
    "empty_recycle_bin": self._handle_empty_recycle_bin,
    "create_file": self._handle_create_file,
    "delete_file": self._handle_delete_file,
    "rename_file": self._handle_rename_file,
    "launch": self._handle_launch,
    "media_control": self._handle_media_control,
    "type_document": self._handle_type_document,
    "open_url": self._handle_open_url,
    "open_folder": self._handle_open_folder,
    "system_power": self._handle_system_power,
    "weather": self._handle_weather,
    "wiki": self._handle_wiki,
    "web_search": self._handle_web_search,
    "youtube_search": self._handle_youtube_search,
    "maps_search": self._handle_maps_search,
    "news_search": self._handle_news_search,
    "image_search": self._handle_image_search,
    "youtube": self._handle_youtube,
    "whatsapp": self._handle_whatsapp
}
```

Each intent maps to a handler method that executes the appropriate skill function and returns a standardized response dictionary:

```python
{
    "text": "Response message string",
    "source": "system" | "bot" | "wikipedia" | "error" | "system_action",
    "action": "shutdown" | "restart" | "delete_file" | None,
    "metadata": "optional extra data"
}
```

### 9.4 Data Flow

```
User Input
    │
    ▼
NLPProcessor.detect_intent(text)
    │
    ├── Intent matched → dispatch to command_map handler
    │       │
    │       ▼
    │   Skill function (system_control / web_search)
    │       │
    │       ▼
    │   Response dict {"text": ..., "source": ...}
    │
    └── No intent match → fallback to ChatterBot
            │
            ▼
        ConfidenceScorer.get_composite_score()
            │
            ▼
        ChatterBot response or random fallback
            │
            ▼
        Response dict
            │
            ▼
    NeutronUI.display_ai_response()
        │
        ├── Streaming text animation (15ms intervals)
        ├── Copy button, Wikipedia badge, file buttons
        └── TTS speech via background thread
```

---

## 10. Training the Chatbot

To improve NEUTRON's conversational abilities, you can train the ChatterBot engine:

```powershell
python train.py
```

The training data is located in the `data/` directory:
- `conversations.yml` — Standard English question-answer pairs
- `conversations-pidgin.yml` — Pidgin English conversations
- `conversations-sassy.yml` — Personality-driven responses
- `conversation-naija.yml` — Nigerian slang conversations
- `conversation-gehgeh.yml` — Additional Pidgin data

To add new training data:
1. Create a new `.yml` file in the `data/` directory following the existing format (list of conversation pairs)
2. Register it in `train.py` by adding the file path to the training corpus list
3. Run `python train.py` to retrain

> The chatbot uses `read_only=True` during normal operation to prevent accidental overwriting of the trained database.

---

## 11. Building an Executable

A PyInstaller spec file and PowerShell build script are included:

### Using the Build Script

```powershell
.\build_app.ps1
```

### Using PyInstaller Directly

```powershell
pip install pyinstaller
pyinstaller "NEUTRON AI.spec"
```

The built executable will be placed in the `build/NEUTRON AI/` directory.

> **Note:** The `resource_path()` utility in `core/utils.py` handles both development and PyInstaller-packaged environments by detecting `sys._MEIPASS` at runtime.

---

## 12. Troubleshooting

### Common Issues & Solutions

| Problem | Likely Cause | Solution |
|---------|-------------|----------|
| **App crashes on startup with TclError** | Tkinter threading conflict with `after` callbacks | The app now uses thread-safe polling patterns; ensure you're running the latest version |
| **"spaCy model not found" warning** | `en_core_web_sm` not downloaded | Run `python -m spacy download en_core_web_sm` |
| **"Please check internet connection"** | Web skill failed (weather, search, YouTube) | Check your internet connection |
| **ChatterBot hangs on startup** | Database corruption | Delete `database/database.db` and re-run `train.py` |
| **Poppins font not displaying** | Font not registered with Windows | The app registers fonts via `AddFontResourceExW`; if it fails, fonts fall back to system defaults |
| **Screenshot not saving** | Permission issue | The app saves to the current working directory; ensure write permissions |
| **WhatsApp message fails** | WhatsApp Web timeout | The function uses `pywhatkit.sendwhatmsg_instantly()` with a 15-second wait time; ensure WhatsApp Web is accessible |
| **"Main thread is not in main loop"** | Application closed while background threads running | The `on_close()` method sets `_artifacts_running = False` to stop background scheduling |
| **PyInstaller build fails** | Missing hidden imports | The `.spec` file includes hidden imports for `win32com`, `pyttsx3`, `chatterbot`, and `spacy` |

### Logs & Debugging

- The application prints status messages and errors to the console (stdout/stderr)
- Database location: `database/database.db` (SQLite)
- Configuration: `config.json`
- Scanned apps: `data/installed_apps.json`

### Getting Help

Open the **Help Guide** button in Settings to view the bundled `ABOUT_NEUTRON.md` file. For further assistance, refer to the project's documentation or contact the developer.

---

> **NEUTRON AI v1.0.0** — Built with Python, CustomTkinter, ChatterBot, spaCy, and ❤️