# NEUTRON AI Assistant

**NEUTRON** is an AI-Native desktop assistant designed to blend high-fidelity SaaS aesthetics with deep local system integration. It serves as a centralized hub for productivity, system monitoring, and automated workflows.

## 🚀 Capabilities
- **System Orchestration:** Real-time monitoring of CPU, RAM, and Battery. Ability to lock the PC, take screenshots, empty the Recycle Bin, and trigger system power actions (Shutdown/Restart).
- **Web Intelligence:** Instant access to Google Search, YouTube (search and direct playback), and verified Wikipedia summaries.
- **Media & Automation:** System-wide media controls (Volume/Playback) and automated document creation via Notepad typing.
- **Application Launching:** Deep scanning of Windows registry to launch installed software by name.
- **Local File Search:** High-performance local indexing via the `/search` command to find files across user directories.
- **Linguistic Flexibility:** Integrated Pidgin English normalization to support localized Nigerian conversational contexts.

## ✨ Core Features
- **Glassmorphism UI:** A modern, translucent interface featuring a three-pane system (Sidebar, Chat, and Artifacts).
- **Adaptive Theming:** Support for Light and Dark modes with icons that automatically swap suffixes (`-dark`) to maintain high contrast.
- **Artifacts Panel:** A dedicated space for non-conversational data, such as system stats or code snippets, which can be toggled instantly.
- **Streaming UI:** Real-time text streaming and animated typing indicators for a responsive "AI-live" feel.
- **Interactive Elements:** Context-aware tooltips with screen-boundary detection and "glow" animations on input focus.

## ⚠️ Current Flaws
- **Framework Constraints:** Due to CustomTkinter's repaint limitations, complex sliding animations have been disabled to ensure UI stability.
- **LLM Logic:** Currently utilizes ChatterBot, which may result in lower reasoning capabilities or "sassy" responses compared to modern transformer-based models.
- **Internet Dependency:** Core "Intelligence" skills (Wiki, Google, YouTube) require an active internet connection.
- **Registry Scanning:** Launching apps relies on registry keys; portable apps not registered in the system may not be detected.

## 📖 How-To Guide
- **Search Local Files:** Type `/search [filename]` in the input bar.
- **Multimedia:** Say "Play [song] on YouTube" or use the command "playonyt [song]".
- **System Report:** Ask "What is my CPU usage?" or "Check battery status".
- **Customization:** Click **App Settings** in the sidebar to toggle themes or clear your chat database.
- **Navigation:** Use the **☰** icon in the title bar to toggle the Artifacts panel on the right.

## 🛠️ Improvements Coming
- **Local LLM Integration:** Transitioning from ChatterBot to a more robust local model (or ChatGPT API) to improve reasoning and context retention.
- **Persistent Configuration:** Implementation of a system to save theme preferences and accent colors directly to `config.json`.
- **History Search:** Adding a filter bar to the sidebar to allow users to search through their past conversation turns.
- **Compact Mode:** A UI toggle to reduce padding and font sizes for power users who prefer a minimalist workspace.

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- Windows OS (for full system integration features)

### Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/clintonjnrn/NEUTRON.git
   cd NEUTRON
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download the spaCy language model:**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Run the application:**
   ```bash
   python app.py
   ```

## 📋 Dependencies

The project requires the following Python packages:

| Package | Version | Description |
|---------|---------|-------------|
| customtkinter | >=5.2.0 | Modern UI framework for desktop applications |
| chatterbot | >=1.0.4 | AI chatbot framework for conversational logic |
| spacy | >=3.5.0 | Natural language processing library |
| pyperclip | >=1.8.2 | Cross-platform clipboard access |
| Pillow | >=9.5.0 | Image processing library for UI assets |
| pywhatkit | >=5.4.0 | Library for YouTube and Google automation |
| wikipedia | >=1.4.0 | Wikipedia API wrapper |
| pyautogui | >=0.9.53 | GUI automation for system control |
| pywin32 | >=305 | Windows API access for system integration |
| pyttsx3 | >=2.90 | Text-to-speech library for voice output |

---

*NEUTRON AI - Built with Python & CustomTkinter*