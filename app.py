import customtkinter as ctk
from core.engine import AssistantEngine
import threading
import pyperclip
import os
from collections import deque
import subprocess
import json
from PIL import Image
import ctypes
import asyncio
from core.utils import resource_path

class SplashScreen(ctk.CTk):
    """Frameless splash/loading screen with threaded background initialization."""
    def __init__(self, on_complete_callback):
        super().__init__()
        self.on_complete = on_complete_callback
        self._letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*"

        # Register Poppins fonts before using them
        font_dir = resource_path(os.path.join("assets", "fonts"))
        poppins_black_path = os.path.join(font_dir, "poppins.black.ttf")
        if os.path.exists(poppins_black_path):
            ctypes.windll.gdi32.AddFontResourceExW(poppins_black_path, 0x10, 0)
        poppins_regular_path = os.path.join(font_dir, "poppins.regular.ttf")
        if os.path.exists(poppins_regular_path):
            ctypes.windll.gdi32.AddFontResourceExW(poppins_regular_path, 0x10, 0)

        # ─── Window ───
        self.overrideredirect(True)
        self.geometry("860x520")
        self.attributes("-topmost", True)
        self.configure(fg_color="#FFFFFF")

        # Center the window
        try:
            self.eval('tk::PlaceWindow . center')
        except Exception:
            self.update_idletasks()
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
            self.geometry(f"+{(sw-860)//2}+{(sh-520)//2}")

        # ─── Subtle border ───
        self.border_frame = ctk.CTkFrame(self, fg_color="transparent", border_width=1,
                                         border_color="#E2E8F0")
        self.border_frame.pack(fill="both", expand=True, padx=0, pady=0)
        inner = self.border_frame

        # ─── Accent top bar ───
        ctk.CTkFrame(inner, fg_color="#0891B2", height=3, corner_radius=0).pack(fill="x")

        # ─── Logo text (Hyperplexed-style "hacked" text) ───
        self.final_text = "NEUTRON"
        self.logo_label = ctk.CTkLabel(
            inner, text=self.final_text,
            font=("Poppins Black", 56),
            text_color="#0F172A"
        )
        self.logo_label.place(relx=0.5, rely=0.30, anchor="center")

        # ─── Tag line ───
        self.tag_label = ctk.CTkLabel(
            inner, text="Intelligent AI Assistant",
            font=("Poppins", 13),
            text_color="#94A3B8"
        )
        self.tag_label.place(relx=0.5, rely=0.42, anchor="center")

        # ─── Subtle usage tips ───
        self.loading_tips = [
            "Try: 'What is my CPU usage?'",
            "Try: 'Lock my PC'",
            "Try: 'Take a screenshot'",
            "Try: 'Empty recycle bin'",
            "Try: 'Search for cats'",
            "Try: 'Weather in London'",
            "Try: 'Play despacito on YouTube'",
            "Try: 'Create file notes.txt'",
            "Try: 'Open Downloads folder'",
            "Try: 'Tell me about AI'",
            "Try: 'Shutdown the system'",
            "Try: 'WhatsApp +123456 Hello'",
        ]
        self.tip_index = 0

        self.tip_label = ctk.CTkLabel(
            inner, text=self.loading_tips[0],
            font=("Poppins", 11),
            text_color="#CBD5E1"
        )
        self.tip_label.place(relx=0.5, rely=0.56, anchor="center")

        # ─── Status ───
        self.status_label = ctk.CTkLabel(
            inner, text="Initializing system",
            font=("Poppins", 12),
            text_color="#64748B"
        )
        self.status_label.place(relx=0.5, rely=0.63, anchor="center")

        # ─── Progress line ───
        self.progress_track = ctk.CTkFrame(inner, fg_color="#F1F5F9",
                                           height=4, width=360, corner_radius=2)
        self.progress_track.place(relx=0.5, rely=0.73, anchor="center")
        self.progress_fill = ctk.CTkFrame(self.progress_track, fg_color="#0891B2",
                                          height=4, width=0, corner_radius=2)
        self.progress_fill.place(x=0, y=0)
        self._prog_val = 0

        # ─── Version ───
        ctk.CTkLabel(
            inner, text="v1.0.0 · build 2026",
            font=("Poppins", 9),
            text_color="#E2E8F0"
        ).place(relx=0.5, rely=0.88, anchor="center")

        # State
        self.base_status = "Initializing system"
        self.is_loading = True
        self._scramble_active = True

        # Start animations
        self.after(500, self._start_text_scramble)
        self.after(150, self._animate_progress)
        self.after(2000, self._cycle_tip)
        self.animate_dots()
        self.start_loading()

    # ─── Hyperplexed-style "hacked text" scramble ───
    def _start_text_scramble(self):
        """Continually scrambles the logo text, then settles into NEUTRON after a delay."""
        import random
        if not self.is_loading or not self.winfo_exists():
            return
        iterations = 0
        max_iter = 18  # number of scrambles before settling

        def scramble_step():
            nonlocal iterations
            if not self.is_loading:
                return
            try:
                current = list(self.logo_label.cget("text"))
                # Scramble each position up to its reveal threshold
                for i in range(len(current)):
                    if random.random() < 0.65 and iterations < max_iter - 2:
                        current[i] = random.choice(self._letters)
                    elif iterations >= max_iter - 2:
                        current[i] = self.final_text[i]
                self.logo_label.configure(text="".join(current))
            except Exception:
                return
            iterations += 1
            if iterations < max_iter:
                # Faster for early iterations, slower near the end
                delay = max(20, 120 - iterations * 5)
                self.after(delay, scramble_step)
            else:
                self.logo_label.configure(text=self.final_text)
                # Re-trigger scramble periodically for a fresh hacked look
                self.after(3000, self._scramble_burst)

        scramble_step()

    def _scramble_burst(self):
        """Short burst of scrambling to refresh the hacked effect."""
        if not self.is_loading or not self.winfo_exists():
            return
        self._start_text_scramble()

    def _animate_progress(self):
        """Smooth indeterminate progress bar animation."""
        if not self.is_loading or not self.winfo_exists():
            return
        self._prog_val = (self._prog_val + 3) % 420
        w = max(40, int(80 + 60 * abs(__import__('math').sin(self._prog_val * 0.035))))
        x = min(self._prog_val, 360 - w)
        try:
            self.progress_fill.configure(width=w)
            self.progress_fill.place(x=x, y=0)
        except Exception:
            return
        self.after(50, self._animate_progress)

    def _cycle_tip(self):
        """Cycles through random loading tips."""
        if not self.is_loading or not self.winfo_exists():
            return
        import random
        self.tip_index = (self.tip_index + 1) % len(self.loading_tips)
        try:
            self.tip_label.configure(text=self.loading_tips[self.tip_index])
        except Exception:
            return
        self.after(3000, self._cycle_tip)

    def start_loading(self):
        """Spawns the heavy initialization in a daemon thread."""
        threading.Thread(target=self.heavy_loading_task, daemon=True).start()

    def animate_dots(self):
        """Creates a smooth, looping ellipsis (...) animation on the status."""
        if not self.is_loading or not self.winfo_exists():
            return
        self.dot_count = (getattr(self, 'dot_count', 0) + 1) % 4
        dots = "." * self.dot_count
        try:
            self.status_label.configure(text=f"{self.base_status}{dots}")
        except Exception:
            return
        self.after(400, self.animate_dots)

    def heavy_loading_task(self):
        """Runs AssistantEngine init steps in background, updating UI safely."""
        import time as _time

        # Premium status progression
        self.base_status = "Syncing local database pipelines"
        _time.sleep(0.5)
        
        self.base_status = "Warming up Transformer model heads"
        engine = AssistantEngine()

        # Step 2: TTS engine
        self.base_status = "Connecting neural vocal pathways"
        _time.sleep(0.2)

        # Step 3: Database connection
        self.base_status = "Validating secure memory vault"
        _time.sleep(0.2)

        # Step 4: Workspace
        self.base_status = "Rendering command environment"
        _time.sleep(0.2)

        # Finish
        _time.sleep(0.1)
        self.is_loading = False
        self.after(0, lambda: self.finish_loading(engine))

    def finish_loading(self, engine):
        """Destroy splash and pass initialized engine to main UI callback."""
        self.is_loading = False  # Prevent any further animation scheduling
        # Cancel all pending after callbacks before destroying
        try:
            for callback_id in self.tk.call('after', 'info'):
                try:
                    self.after_cancel(int(callback_id))
                except Exception:
                    pass
        except Exception:
            pass
        self.destroy()
        self.on_complete(engine)


def hex_to_rgb(h):
    """Converts a hex color string to an (R, G, B) tuple."""
    return tuple(int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb):
    """Converts an (R, G, B) tuple to a hex color string."""
    return '#{:02x}{:02x}{:02x}'.format(*(int(c) for c in rgb))

class CTkTooltip:
    """Simple Tooltip class for CustomTkinter widgets."""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.after_id = None
        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", self.on_leave)

    def on_enter(self, event=None):
        """Schedules the tooltip to be shown after a short delay."""
        self.after_id = self.widget.after(500, self.show)

    def show(self, event=None):
        if self.tooltip:
            return

        self.tooltip = ctk.CTkToplevel(self.widget)
        self.tooltip.withdraw()
        self.tooltip.overrideredirect(True)
        self.tooltip.attributes("-topmost", True)
        
        label = ctk.CTkLabel(self.tooltip, text=self.text, corner_radius=6, 
                             fg_color=("#334155", "#1E293B"), text_color="white", 
                             font=("Poppins", 11), padx=10, pady=5)
        label.pack()
        
        # Force an update to calculate the tooltip's requested size
        self.tooltip.update_idletasks()
        tw = self.tooltip.winfo_width()
        th = self.tooltip.winfo_height()
        
        # Fetch screen dimensions
        sw = self.tooltip.winfo_screenwidth()
        sh = self.tooltip.winfo_screenheight()

        # Proposed position: To the right of the widget, centered vertically
        x = self.widget.winfo_rootx() + self.widget.winfo_width() + 10
        y = self.widget.winfo_rooty() + (self.widget.winfo_height() // 2) - (th // 2)
        
        # Boundary check: Flip to the left if overflowing the right edge
        if x + tw > sw:
            x = self.widget.winfo_rootx() - tw - 10
        
        # Vertical boundary checks
        if y + th > sh:
            y = sh - th - 10
        
        # Final safety to ensure it doesn't clip past the left or top edge
        x = max(10, x)
        y = max(10, y)

        self.tooltip.geometry(f"+{int(x)}+{int(y)}")
        self.tooltip.deiconify()

    def on_leave(self, event=None):
        """Cancels a scheduled show and hides the tooltip if visible."""
        if self.after_id:
            self.widget.after_cancel(self.after_id)
            self.after_id = None
        self.hide()

    def hide(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

class NeutronUI(ctk.CTk):
    def __init__(self, engine=None):
        super().__init__()
        CONFIG_FILE_PATH = resource_path('config.json')
        
        with open(CONFIG_FILE_PATH, 'r') as f:
            self.config_data = json.load(f)

        font_dir = resource_path(os.path.join("assets", "fonts"))
        fonts = ["poppins.regular.ttf", "poppins.black.ttf"]
        
        # Constants for font broadcasting
        HWND_BROADCAST = 0xFFFF
        WM_FONTCHANGE = 0x001D
        
        for font_file in fonts:
            font_path = os.path.join(font_dir, font_file)
            if os.path.exists(font_path):
                # Register font with Windows GDI to make it available to the app process
                if ctypes.windll.gdi32.AddFontResourceExW(font_path, 0x10, 0):
                    # Notify the system/tkinter that fonts have changed to refresh the cache
                    ctypes.windll.user32.SendMessageW(HWND_BROADCAST, WM_FONTCHANGE, 0, 0)

        # Define standardized Font Styles
        self.FONT_BIG = ("Poppins Black", 18)
        self.FONT_NORMAL = ("Poppins", 13)
        self.FONT_SMALL_BOLD = ("Poppins Black", 11)
        self.FONT_UI_BOLD = ("Poppins Black", 13)

        self.art_open = True

        self.border_anim_id = None
        self.typing_indicator = None
        self._artifacts_running = True  # Flag to stop artifact refresh on close
        self._artifacts_queue = deque()  # Thread-safe queue for worker results
        self._artifacts_done = False     # Worker completion signal (set from worker thread)
        self.engine = engine if engine is not None else AssistantEngine()
        
        self.title("NEUTRON AI Assistant")
        
        # Force taskbar icon despite overrideredirect(True)
        self.bind("<Map>", self._attach_to_taskbar, add="+")
        self.after(100, self._attach_to_taskbar)
        self.geometry("1300x850")
        self.overrideredirect(True) # Remove OS standard title bar
        # Load saved theme from config, default to light
        saved_theme = self.config_data.get("theme", "Light")
        ctk.set_appearance_mode(saved_theme)
        
        # Use Config Constants
        self.COLOR_BG = tuple(self.config_data["colors"]["bg"])
        self.COLOR_SIDEBAR = tuple(self.config_data["colors"]["sidebar"])
        self.COLOR_ACCENT = tuple(self.config_data["colors"]["accent"])
        self.COLOR_SURFACE = tuple(self.config_data["colors"]["surface"])
        
        # Layout Configuration
        self.grid_columnconfigure(0, weight=0) # Sidebar - Fixed
        self.grid_columnconfigure(1, weight=1) # Chat - Expanding
        self.grid_columnconfigure(2, weight=0) # Artifacts - Fixed
        self.grid_rowconfigure(0, weight=0) # Custom Title Bar
        self.grid_rowconfigure(1, weight=1) # Main Content

        self.load_icons()

        # 0. Custom Title Bar (Top)
        self.title_bar = ctk.CTkFrame(self, fg_color=self.COLOR_SIDEBAR, height=40, corner_radius=0)
        self.title_bar.grid(row=0, column=0, columnspan=3, sticky="ew")
        
        self.title_label = ctk.CTkLabel(self.title_bar, text="  NEUTRON AI", font=self.FONT_UI_BOLD, text_color=("#1A1A1A", "#E9E9E9"))
        self.title_label.pack(side="left", padx=10)

        self.close_btn = ctk.CTkButton(self.title_bar, text="✕", width=45, height=40, corner_radius=0, 
                                       fg_color="transparent", hover_color="#EF4444", text_color=("#1A1A1A", "#E9E9E9"), 
                                       command=self.on_close)
        self.close_btn.pack(side="right")
        
        self.max_btn = ctk.CTkButton(self.title_bar, text="⬜", width=45, height=40, corner_radius=0, 
                                     fg_color="transparent", hover_color=self.COLOR_SURFACE, text_color=("#1A1A1A", "#E9E9E9"), 
                                     command=self.toggle_maximize)
        self.max_btn.pack(side="right")

        self.min_btn = ctk.CTkButton(self.title_bar, text="—", width=45, height=40, corner_radius=0, 
                                     fg_color="transparent", hover_color=self.COLOR_SURFACE, text_color=("#1A1A1A", "#E9E9E9"), 
                                     command=self.minimize)
        self.min_btn.pack(side="right")

        self.art_toggle_btn = ctk.CTkButton(self.title_bar, text="☰", width=45, height=40, corner_radius=0, 
                                            fg_color="transparent", hover_color=self.COLOR_SURFACE, 
                                            text_color=("#1A1A1A", "#E9E9E9"), 
                                            command=self.toggle_artifacts)
        self.art_toggle_btn.pack(side="right")

        # Bind dragging events to the title bar and label
        self.title_bar.bind("<Button-1>", self.start_move)
        self.title_bar.bind("<B1-Motion>", self.do_move)
        self.title_label.bind("<Button-1>", self.start_move)
        self.title_label.bind("<B1-Motion>", self.do_move)

        # 1. Workspace Sidebar (Left)
        self.sidebar = ctk.CTkFrame(self, fg_color=self.COLOR_SIDEBAR, corner_radius=0, width=260)
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # New Chat Button
        self.new_chat_btn = ctk.CTkButton(self.sidebar, text="  New Chat", font=self.FONT_BIG, 
                                          image=self.icon_new, fg_color=self.COLOR_ACCENT, 
                                          hover_color=("#0E7490", "#4F46E5"), height=50, corner_radius=25, command=self.clear_chat)
        self.new_chat_btn.pack(pady=20, padx=20, fill="x")
        CTkTooltip(self.new_chat_btn, "Start New Chat")

        # History List
        self.history_label = ctk.CTkLabel(self.sidebar, text="HISTORY", font=self.FONT_SMALL_BOLD, text_color=("#6E6E73", "#999999"))
        self.history_label.pack(anchor="w", padx=25)
        self.history_frame = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent",
                                                   scrollbar_button_color=("#C1C1C1", "#3E3E42"),
                                                   scrollbar_button_hover_color=("#A8A8A8", "#525256"))
        self.history_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        self.load_sidebar_history()

        # ─── Emoji Toggle ───
        self.emoji_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.emoji_frame.pack(side="bottom", fill="x", padx=15, pady=(0, 5))
        ctk.CTkLabel(self.emoji_frame, text="Emojis 😊", font=self.FONT_SMALL_BOLD,
                     text_color=("#6E6E73", "#999999")).pack(side="left")
        emoji_enabled = self.config_data.get("emoji_enabled", True)
        self.emoji_switch = ctk.CTkSwitch(self.emoji_frame, text="", 
                                           command=self._toggle_sidebar_emoji)
        self.emoji_switch.pack(side="right")
        if emoji_enabled:
            self.emoji_switch.select()
        else:
            self.emoji_switch.deselect()

        # Profile Section
        self.user_frame = ctk.CTkFrame(self.sidebar, fg_color=self.COLOR_SURFACE, height=60, corner_radius=8)
        self.user_frame.pack(side="bottom", fill="x", padx=15, pady=(5, 20))
        ctk.CTkLabel(self.user_frame, text="JD", font=self.FONT_SMALL_BOLD, fg_color=("#CBD5E1", "#334155"), 
                     width=32, height=32, corner_radius=16).pack(side="left", padx=10)
        ctk.CTkLabel(self.user_frame, text="John Doe", font=self.FONT_UI_BOLD).pack(side="left")

        # App Configuration Button
        self.config_btn = ctk.CTkButton(self.sidebar, text="  App Settings", font=self.FONT_UI_BOLD, 
                                         image=self.icon_settings, anchor="w",
                                         fg_color="transparent", text_color=("#6E6E73", "#999999"), 
                                         hover_color=self.COLOR_SURFACE, height=40, corner_radius=10,
                                         command=self.show_settings_window)
        self.config_btn.pack(side="bottom", fill="x", padx=15, pady=(0, 5))
        CTkTooltip(self.config_btn, "Settings")

        # 2. Chat Interface (Center)
        self.chat_frame = ctk.CTkFrame(self, fg_color=self.COLOR_BG, corner_radius=0)
        self.chat_frame.grid(row=1, column=1, sticky="nsew")
        
        # Chat Scroll Area (Replaces Textbox for Bubbles)
        self.chat_scroll = ctk.CTkScrollableFrame(self.chat_frame, fg_color="transparent",
                                                  scrollbar_button_color=("#C1C1C1", "#3E3E42"),
                                                  scrollbar_button_hover_color=("#A8A8A8", "#525256"))
        self.chat_scroll.pack(expand=True, fill="both", padx=50, pady=(20, 0))
        
        # Sticky Input Bar
        # Fixed ValueError by replacing 'transparent' with the dark background color
        self.input_border_default = ("#E2E8F0", self.config_data["colors"]["bg"][1])
        self.input_container = ctk.CTkFrame(self.chat_frame, fg_color=self.COLOR_SURFACE, height=60, corner_radius=30,
                                            border_width=1, border_color=self.input_border_default)
        self.input_container.pack(fill="x", padx=100, pady=(10, 40))
        
        self.attach_btn = ctk.CTkButton(self.input_container, text="", image=self.icon_attach, width=30, fg_color="transparent", hover_color="#334155")
        self.attach_btn.pack(side="left", padx=10)

        self.input_field = ctk.CTkEntry(self.input_container, placeholder_text="Ask NEUTRON anything...", 
                                        fg_color="transparent", border_width=0, font=self.FONT_NORMAL,
                                        text_color=("#000000", "#FFFFFF"),
                                        placeholder_text_color=("#A1A1A1", "#636366"))
        self.input_field.pack(side="left", fill="both", expand=True, pady=10)
        self.input_field.bind("<Return>", self.handle_input)

        # Bind focus events for the "Glow" effect
        self.input_field.bind("<FocusIn>", self.on_input_focus_in)
        self.input_field.bind("<FocusOut>", self.on_input_focus_out)
        
        self.voice_btn = ctk.CTkButton(self.input_container, text="", image=self.icon_voice, width=30, fg_color="transparent", hover_color="#334155")
        self.voice_btn.pack(side="right", padx=5)
        
        # Start realtime artifacts updates
        self.after(1000, self.update_artifacts_realtime)
        
        self.send_btn = ctk.CTkButton(self.input_container, text="", image=self.icon_send, width=40, fg_color=self.COLOR_ACCENT, 
                                      hover_color=("#0E7490", "#4F46E5"), command=lambda: self.handle_input(None), corner_radius=8)
        self.send_btn.pack(side="right", padx=10)

        # 3. Artifacts Panel (Right)
        self.artifacts = ctk.CTkFrame(self, fg_color=self.COLOR_SIDEBAR, corner_radius=0, width=300,
                                      border_width=1, border_color=("#E2E8F0", "#334155")) # Added border for glassmorphism spec
        self.artifacts.grid(row=1, column=2, sticky="nsew")
        self.artifacts.grid_propagate(False)
        ctk.CTkLabel(self.artifacts, text="ARTIFACTS", font=self.FONT_SMALL_BOLD, text_color=("#6E6E73", "#999999")).pack(pady=20, padx=20, anchor="w")
        
        # Appearance Mode Toggle
        self.appearance_mode_label = ctk.CTkLabel(self.sidebar, text="Appearance Mode:", font=self.FONT_SMALL_BOLD, text_color=("#6E6E73", "#999999"))
        self.appearance_mode_label.pack(anchor="w", padx=25, pady=(10, 0))
        self.appearance_mode_switch = ctk.CTkSwitch(self.sidebar, text="Dark", command=self.change_appearance_mode)
        self.appearance_mode_switch.pack(anchor="w", padx=25, pady=(0, 10))
        
        # Set initial state of switch based on appearance mode
        if ctk.get_appearance_mode() == "Light":
            self.appearance_mode_switch.deselect()
            self.appearance_mode_switch.configure(text="Light")
        else:
            self.appearance_mode_switch.select()
            self.appearance_mode_switch.configure(text="Dark")
        
        self.art_placeholder = ctk.CTkFrame(self.artifacts, fg_color=self.COLOR_SURFACE, height=200)
        self.art_placeholder.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(self.art_placeholder, text="Code snippets or data\nwill appear here.", 
                     text_color=("#475569", "#94A3B8")).place(relx=0.5, rely=0.5, anchor="center")

        # System Health Monitor Widgets (for update_artifacts_realtime)
        self.cpu_usage_label = ctk.CTkLabel(self.art_placeholder, text="CPU Usage: --%", 
                                            font=self.FONT_NORMAL, text_color=("#1A1A1A", "#E9E9E9"))
        self.cpu_usage_label.place(relx=0.5, rely=0.3, anchor="center")
        self.health_bar = ctk.CTkProgressBar(self.art_placeholder, orientation="horizontal",
                                            progress_color=self.COLOR_ACCENT)
        self.health_bar.place(relx=0.5, rely=0.6, anchor="center", relwidth=0.8)
        self.health_bar.set(0)

    def start_move(self, event):
        """Captures the starting position for window dragging."""
        self._drag_x = event.x
        self._drag_y = event.y

    def do_move(self, event):
        """Moves the window based on the mouse displacement."""
        x = self.winfo_x() + event.x - self._drag_x
        y = self.winfo_y() + event.y - self._drag_y
        self.geometry(f"+{x}+{y}")

    def toggle_maximize(self):
        """Toggles between maximized and normal window states."""
        if self.state() == 'zoomed':
            self.state('normal')
            self.max_btn.configure(text="⬜")
        else:
            self.state('zoomed')
            self.max_btn.configure(text="❐")

    def minimize(self):
        """Minimizes the window by temporarily disabling override-redirect to avoid TclError."""
        self.overrideredirect(False)
        self.state('iconic')
        self.bind("<Map>", self.on_restore)

    def on_restore(self, event):
        """Restores override-redirect flag when the window is deiconified/restored."""
        self.after(10, lambda: self.overrideredirect(True))
        self.unbind("<Map>")

    def _attach_to_taskbar(self, event=None):
        """Forces the frameless window to appear on the Windows taskbar."""
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            # WS_EX_APPWINDOW (0x40000) forces the window onto the taskbar
            style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)  # GWL_EXSTYLE
            style |= 0x40000  # WS_EX_APPWINDOW
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, style)
            # Re-show the window to refresh taskbar state
            ctypes.windll.user32.ShowWindow(hwnd, 8)  # SW_SHOWNA
        except Exception:
            pass

    def toggle_artifacts(self):
        """Toggles the Artifacts panel with a sliding animation."""
        if self.art_open:
            self.artifacts.grid_remove()
            self.art_open = False
        else:
            self.artifacts.grid()
            self.art_open = True

    def on_close(self):
        """Clean shutdown: stop background loops, then destroy the window."""
        self._artifacts_running = False
        self.destroy()

    def update_artifacts_realtime(self):
        """Periodically fetches system stats in a background thread and updates widgets."""
        if not self._artifacts_running:
            return  # App is closing, don't schedule more work

        def fetch_task():
            from skills.system_control import get_stats
            try:
                cpu_usage = asyncio.run(get_stats("usage"))
                # Store result in threadsafe way, signal completion
                self._artifacts_queue.append(cpu_usage)
            except Exception:
                self._artifacts_queue.append(None)
            self._artifacts_done = True

        threading.Thread(target=fetch_task, daemon=True).start()
        self._poll_artifact_worker()

    def _poll_artifact_worker(self):
        """Called on the main thread: checks if worker finished, updates UI, schedules next cycle."""
        if not self._artifacts_running:
            return

        if self._artifacts_done:
            self._artifacts_done = False
            # Process all queued results
            while self._artifacts_queue:
                cpu_val = self._artifacts_queue.popleft()
                if cpu_val is not None:
                    self._refresh_artifacts_ui(cpu_val)
            # Schedule next cycle in 5 seconds
            self.after(5000, self.update_artifacts_realtime)
        else:
            # Worker still running, poll again in 100ms
            self.after(100, self._poll_artifact_worker)

    def _refresh_artifacts_ui(self, cpu_val):
        """Updates the widgets with the fetched values."""
        try:
            usage = float(cpu_val)
            self.cpu_usage_label.configure(text=f"CPU Usage: {usage}%")
            self.health_bar.set(usage / 100)
        except (ValueError, TypeError):
            pass

    def on_input_focus_in(self, event):
        """Applies a subtle glow (accent border) when the user clicks the input."""
        if self.input_container.cget("border_color") == self.COLOR_ACCENT:
            return
        self._animate_border(self.input_border_default, self.COLOR_ACCENT, target_width=2)

    def on_input_focus_out(self, event):
        """Removes the glow and restores the default border state."""
        self._animate_border(self.COLOR_ACCENT, self.input_border_default, target_width=1)

    def _animate_border(self, start_color_tuple, end_color_tuple, target_width, steps=8, current_step=0):
        """Interpolates between two colors for a smooth transition effect."""
        if self.border_anim_id:
            self.after_cancel(self.border_anim_id)

        # Determine the active hex based on current appearance mode
        mode_idx = 0 if ctk.get_appearance_mode() == "Light" else 1
        start_hex = start_color_tuple[mode_idx]
        end_hex = end_color_tuple[mode_idx]

        if current_step >= steps:
            # Final state: Restore the theme-aware tuple to maintain reactivity
            self.input_container.configure(border_color=end_color_tuple, border_width=target_width)
            self.border_anim_id = None
            return

        rgb_start = hex_to_rgb(start_hex)
        rgb_end = hex_to_rgb(end_hex)

        # Calculate intermediate color
        fraction = current_step / steps
        new_rgb = [
            rgb_start[i] + (rgb_end[i] - rgb_start[i]) * fraction
            for i in range(3)
        ]
        
        # Apply intermediate hex
        self.input_container.configure(border_color=rgb_to_hex(new_rgb), border_width=target_width)
        
        # Schedule next frame
        self.border_anim_id = self.after(
            15, 
            lambda: self._animate_border(
                start_color_tuple, end_color_tuple, target_width, steps, current_step + 1
            )
        )

    def load_icons(self):
        """Loads icon images using PIL and ctk.CTkImage."""
        icon_path = resource_path(os.path.join("assets", "icons"))
        
        def get_img(base_name, size=(20, 20)):
            """Loads dual-mode icons. Expects 'name_light.png' and 'name_dark.png'."""
            try:
                # Default icon for Light Mode
                light_mode_path = os.path.join(icon_path, f"{base_name}.png")
                # Suffix '-dark' for Dark Mode
                dark_mode_path = os.path.join(icon_path, f"{base_name}-dark.png")

                # Fallback to single file [name].png if specific variants are missing
                if not os.path.exists(dark_mode_path): dark_mode_path = light_mode_path

                return ctk.CTkImage(light_image=Image.open(light_mode_path), 
                                   dark_image=Image.open(dark_mode_path), size=size)
            except Exception:
                return None

        self.icon_send = get_img("send", size=(18, 18))
        self.icon_attach = get_img("attach", size=(20, 20))
        self.icon_voice = get_img("mic", size=(20, 20))
        self.icon_copy = get_img("copy", size=(14, 14))
        self.icon_new = get_img("plus", size=(16, 16))
        self.icon_settings = get_img("settings", size=(16, 16))

    def add_message(self, sender, text, is_user=True, source="bot", copy_content=None):
        """Adds a message bubble with a copy-to-clipboard button."""
        # Message Wrapper
        bubble_color = self.COLOR_ACCENT if is_user else self.COLOR_SURFACE
        border_width = 0 if is_user else 1
        border_color = self.COLOR_ACCENT if not is_user else "transparent"
        
        frame = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        frame.pack(fill="x", pady=10)

        # Content container inside the bubble
        content_box = ctk.CTkFrame(frame, fg_color=bubble_color, corner_radius=20, border_width=border_width, border_color=("#E2E8F0", "#334155"))
        
        if is_user:
            content_box.pack(side="right", padx=(150, 10))
        else:
            content_box.pack(side="left", padx=(10, 150))

        # Header Frame for Metadata and Actions
        header_frame = ctk.CTkFrame(content_box, fg_color="transparent", height=25)
        header_frame.pack(fill="x", padx=15, pady=(5, 0))
        header_frame.pack_propagate(False)

        # Wikipedia Badge (Confidence Indicator)
        if not is_user and source == "wikipedia":
            badge = ctk.CTkLabel(header_frame, text="✓ VERIFIED SOURCE (WIKIPEDIA)", 
                                 font=self.FONT_SMALL_BOLD, text_color="#10B981")
            badge.pack(side="left")

        # Copy to Clipboard Button (Hidden by default using transparency)
        def on_copy():
            content = copy_content if copy_content is not None else text
            pyperclip.copy(content)
            self.show_toast("Copied to clipboard!")

        copy_btn = ctk.CTkButton(header_frame, text="", image=self.icon_copy, width=20, height=20,
                                 fg_color="transparent", hover_color="#334155",
                                 text_color=bubble_color, font=self.FONT_NORMAL,
                                 command=on_copy)
        copy_btn.pack(side="right")

        # Message Text (Added more internal padding for stability)
        # Bot bubbles are white in light mode; text must be dark to be readable
        text_color = "white" if is_user else ("#1A1A1A", "#E9E9E9")
        bubble_text = ctk.CTkLabel(content_box, text=text, font=self.FONT_NORMAL, 
                                   text_color=text_color, wraplength=500, justify="left")
        bubble_text.pack(padx=15, pady=(5, 15))

        # Hover Logic: Toggle text color instead of packing/unpacking to avoid glitching
        def enter_bubble(event):
            copy_btn.configure(text_color="#94A3B8")
        def leave_bubble(event):
            copy_btn.configure(text_color=bubble_color)

        content_box.bind("<Enter>", enter_bubble)
        content_box.bind("<Leave>", leave_bubble)
        bubble_text.bind("<Enter>", enter_bubble) # Ensures hover stays active over text
        
        self.chat_scroll._parent_canvas.yview_moveto(1.0)

        # Attach the content box to the widget so we can add buttons to it later
        bubble_text.content_box = content_box
        return bubble_text

    def open_file_location(self, path):
        """Opens the file's folder and selects the file in Windows Explorer."""
        path = os.path.normpath(path)
        if os.path.exists(path):
            try:
                # Opens explorer and highlights the specific file
                subprocess.Popen(f'explorer /select,"{path}"')
            except Exception as e:
                self.show_toast("Could not open location")

    def add_file_buttons(self, bubble_widget, text):
        """Parses text for file paths and adds 'Open' buttons to the bubble."""
        lines = text.split('\n')
        for line in lines:
            if line.startswith("- ") and os.path.exists(line[2:].strip()):
                file_path = line[2:].strip()
                file_name = os.path.basename(file_path)
                btn = ctk.CTkButton(bubble_widget.content_box, text=f"📂 Open: {file_name}", 
                                     font=self.FONT_NORMAL, height=24, fg_color=("#334155", "#475569"),
                                     command=lambda p=file_path: self.open_file_location(p))
                btn.pack(padx=15, pady=(0, 10), anchor="w")

    def show_typing_indicator(self):
        """Displays an animated typing indicator bubble."""
        self.typing_indicator = ctk.CTkFrame(self.chat_scroll, fg_color="transparent")
        self.typing_indicator.pack(fill="x", pady=10)

        bubble = ctk.CTkFrame(self.typing_indicator, fg_color=self.COLOR_SURFACE, 
                               corner_radius=20, border_width=1, border_color=("#E2E8F0", "#334155"))
        bubble.pack(side="left", padx=(10, 150))

        self.typing_dots = ctk.CTkLabel(bubble, text=".", font=("Poppins Black", 24),
                                        text_color=("#1A1A1A", "#E9E9E9"))
        self.typing_dots.pack(padx=20, pady=10)
        
        self.animate_typing_indicator()
        self.chat_scroll._parent_canvas.yview_moveto(1.0)

    def animate_typing_indicator(self):
        """Cycles the dots in the typing indicator."""
        if self.typing_indicator and self.typing_dots.winfo_exists():
            current = self.typing_dots.cget("text")
            new_text = "." if current == "..." else current + "."
            self.typing_dots.configure(text=new_text)
            self.after(400, self.animate_typing_indicator)

    def hide_typing_indicator(self):
        """Removes the typing indicator from the view."""
        if self.typing_indicator:
            self.typing_indicator.destroy()
            self.typing_indicator = None

    def handle_input(self, event):
        user_text = self.input_field.get()
        if not user_text.strip(): return
        
        self.add_message("You", user_text, is_user=True)
        self.input_field.delete(0, "end")
        self.show_typing_indicator()
        
        # Run engine in thread to prevent UI freeze
        threading.Thread(target=self.process_ai_response, args=(user_text,), daemon=True).start()

    def process_ai_response(self, text):
        # Fetch actual response data (text and source) from engine
        data = self.engine.get_response(text)
        # Remove indicator before showing response
        self.after(0, self.hide_typing_indicator)
        # Update UI on main thread
        self.after(0, lambda: self.display_ai_response(data))

    def display_ai_response(self, data):
        full_text = data["text"]
        source = data.get("source", "bot")
        action = data.get("action")

        if source == "system_action" and action:
            self.confirm_system_action(full_text, action, data.get("metadata"))

        # Initialize with a space to ensure the label is rendered and has height
        bubble_widget = self.add_message("NEUTRON", " ", is_user=False, source=source, copy_content=full_text)
        def stream_text(index=0):
            # Start streaming from index 0
            if index <= len(full_text):
                bubble_widget.configure(text=full_text[:index])
                self.after(15, stream_text, index + 1)
            else:
                # Post-processing: Add clickable buttons if this is a search result
                if "I found these local files:" in full_text:
                    self.add_file_buttons(bubble_widget, full_text)
                
                # Trigger speech
                threading.Thread(target=self.engine.speak, args=(full_text,), daemon=True).start()
        
        stream_text(0)

    def confirm_system_action(self, message, action, metadata=None):
        """Opens a modal dialog to confirm destructive system actions."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("System Confirmation")
        dialog.geometry("400x200")
        dialog.attributes("-topmost", True)
        dialog.resizable(False, False)
        
        # Center the dialog relative to main window
        x = self.winfo_x() + (self.winfo_width() // 2) - 200
        y = self.winfo_y() + (self.winfo_height() // 2) - 100
        dialog.geometry(f"+{int(x)}+{int(y)}")

        ctk.CTkLabel(dialog, text=message, font=self.FONT_NORMAL, wraplength=350).pack(pady=30)

        def execute():
            if action in ["shutdown", "restart"]:
                command = "shutdown /s /t 1" if action == "shutdown" else "shutdown /r /t 1"
                os.system(command)
            elif action == "delete_file":
                result = self.engine.execute_action(action, metadata)
                self.add_message("NEUTRON", result, is_user=False)
            dialog.destroy()

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=10)
        ctk.CTkButton(btn_frame, text="Confirm", fg_color="#EF4444", hover_color="#B91C1C", width=100, command=execute).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Cancel", width=100, command=dialog.destroy).pack(side="left", padx=10)

    def show_toast(self, message):
        """Displays a temporary notification toast at the bottom of the window."""
        toast = ctk.CTkLabel(self, text=message, corner_radius=15, 
                             fg_color=self.COLOR_ACCENT, text_color="white",
                             font=self.FONT_UI_BOLD)
        toast.place(relx=0.5, rely=0.8, anchor="s")
        
        # Remove the toast after 2 seconds (2000 milliseconds)
        self.after(2000, toast.destroy)

    def clear_chat(self):
        """Clears all message bubbles from the chat scroll area and resets input."""
        # Destroy all message widgets in the chat area
        for widget in self.chat_scroll.winfo_children():
            widget.destroy()
        
        # Scroll to the top after clearing
        self.chat_scroll._parent_canvas.yview_moveto(0.0)

        # Clear and reload sidebar history
        for widget in self.history_frame.winfo_children():
            widget.destroy()
        self.load_sidebar_history()

        # Clear contextual memory as well
        if hasattr(self.engine, 'memory'):
            self.engine.memory.clear()

        self.input_field.delete(0, "end")
        self.show_toast("New chat started")

    def show_settings_window(self):
        """Opens a top-level window for application configuration."""
        settings_win = ctk.CTkToplevel(self)
        settings_win.title("NEUTRON Settings")
        settings_win.geometry("500x550")
        settings_win.attributes("-topmost", True)
        settings_win.configure(fg_color=self.COLOR_BG)

        # Center the window relative to the main app
        x = self.winfo_x() + (self.winfo_width() // 2) - 250
        y = self.winfo_y() + (self.winfo_height() // 2) - 275
        settings_win.geometry(f"+{int(x)}+{int(y)}")

        ctk.CTkLabel(settings_win, text="Settings & Personalization", font=self.FONT_BIG).pack(pady=(30, 20))

        # --- Appearance Section ---
        appearance_frame = ctk.CTkFrame(settings_win, fg_color=self.COLOR_SURFACE, corner_radius=15)
        appearance_frame.pack(fill="x", padx=40, pady=10)
        
        ctk.CTkLabel(appearance_frame, text="Theme Mode", font=self.FONT_UI_BOLD).pack(side="left", padx=20, pady=15)
        
        def change_mode(choice):
            ctk.set_appearance_mode(choice)
            self.config_data["theme"] = choice
            self._save_config()
            # Update sidebar switch to match
            if choice == "Dark":
                self.appearance_mode_switch.select()
                self.appearance_mode_switch.configure(text="Dark")
            elif choice == "Light":
                self.appearance_mode_switch.deselect()
                self.appearance_mode_switch.configure(text="Light")
            self.show_toast(f"Theme changed to {choice}")

        theme_option = ctk.CTkOptionMenu(appearance_frame, values=["System", "Dark", "Light"], 
                                         command=change_mode, fg_color=self.COLOR_ACCENT)
        theme_option.set(ctk.get_appearance_mode())
        theme_option.pack(side="right", padx=20)

        # --- Text-to-Speech Section ---
        tts_frame = ctk.CTkFrame(settings_win, fg_color=self.COLOR_SURFACE, corner_radius=15)
        tts_frame.pack(fill="x", padx=40, pady=10)

        ctk.CTkLabel(tts_frame, text="Text-to-Speech", font=self.FONT_UI_BOLD).pack(anchor="w", padx=20, pady=(15, 5))

        # TTS Toggle Switch
        tts_toggle_frame = ctk.CTkFrame(tts_frame, fg_color="transparent")
        tts_toggle_frame.pack(fill="x", padx=20, pady=(0, 10))
        ctk.CTkLabel(tts_toggle_frame, text="Enable TTS", font=self.FONT_NORMAL).pack(side="left")
        
        tts_switch = ctk.CTkSwitch(tts_toggle_frame, text="", 
                                    command=lambda: self._on_tts_toggle(tts_switch, tts_engine_menu, tts_engine_label))
        tts_switch.pack(side="right")
        # Set initial state from config
        tts_enabled = self.config_data.get("tts_enabled", True)
        if tts_enabled:
            tts_switch.select()
        else:
            tts_switch.deselect()

        # TTS Engine Dropdown
        tts_engine_label = ctk.CTkLabel(tts_frame, text="TTS Engine", font=self.FONT_NORMAL)
        tts_engine_label.pack(anchor="w", padx=20, pady=(0, 5))
        
        tts_engine_menu = ctk.CTkOptionMenu(tts_frame, values=["Windows SAPI (Default)", "pyttsx3 (Offline)", "Disabled"],
                                             command=lambda choice: self._on_tts_engine_change(choice))
        tts_engine_menu.pack(fill="x", padx=20, pady=(0, 15))
        
        # Map config values to display labels
        engine_label_map = {"sapi": "Windows SAPI (Default)", "pyttsx3": "pyttsx3 (Offline)", "off": "Disabled"}
        current_engine = self.config_data.get("tts_engine", "sapi")
        tts_engine_menu.set(engine_label_map.get(current_engine, "Windows SAPI (Default)"))
        
        # Show/hide engine menu based on toggle state
        def update_engine_visibility():
            state = "normal" if tts_switch.get() == 1 else "disabled"
            tts_engine_menu.configure(state=state)
            tts_engine_label.configure(text_color=("#1A1A1A", "#E9E9E9") if state == "normal" else ("#6E6E73", "#999999"))
        
        self._tts_update_visibility = update_engine_visibility  # store reference
        update_engine_visibility()

        # --- Contextual Memory Section ---
        memory_frame = ctk.CTkFrame(settings_win, fg_color=self.COLOR_SURFACE, corner_radius=15)
        memory_frame.pack(fill="x", padx=40, pady=10)

        ctk.CTkLabel(memory_frame, text="Contextual Memory 🧠", font=self.FONT_UI_BOLD).pack(anchor="w", padx=20, pady=(15, 5))

        mem_toggle_frame = ctk.CTkFrame(memory_frame, fg_color="transparent")
        mem_toggle_frame.pack(fill="x", padx=20, pady=(0, 10))
        ctk.CTkLabel(mem_toggle_frame, text="Remember conversation context", font=self.FONT_NORMAL).pack(side="left")

        mem_switch = ctk.CTkSwitch(mem_toggle_frame, text="",
                                    command=lambda: self._on_memory_toggle(mem_switch))
        mem_switch.pack(side="right")
        memory_enabled = self.config_data.get("memory_enabled", True)
        if memory_enabled:
            mem_switch.select()
        else:
            mem_switch.deselect()

        # --- Maintenance Section ---
        maint_frame = ctk.CTkFrame(settings_win, fg_color=self.COLOR_SURFACE, corner_radius=15)
        maint_frame.pack(fill="x", padx=40, pady=10)
        
        ctk.CTkLabel(maint_frame, text="Chat History", font=self.FONT_UI_BOLD).pack(side="left", padx=20, pady=15)
        
        ctk.CTkButton(maint_frame, text="Clear All", fg_color="#EF4444", hover_color="#B91C1C", 
                       width=100, command=self.clear_chat).pack(side="right", padx=20)

        # --- Help Section ---
        help_frame = ctk.CTkFrame(settings_win, fg_color=self.COLOR_SURFACE, corner_radius=15)
        help_frame.pack(fill="x", padx=40, pady=10)
        
        ctk.CTkLabel(help_frame, text="Need assistance?", font=self.FONT_UI_BOLD).pack(side="left", padx=20, pady=15)
        
        def open_help_file():
            help_path = resource_path("ABOUT_NEUTRON.md")
            if os.path.exists(help_path):
                os.startfile(help_path)
            else:
                self.show_toast("Help file not found.")

        ctk.CTkButton(help_frame, text="Help Guide", fg_color=self.COLOR_ACCENT, 
                       width=100, command=open_help_file).pack(side="right", padx=20)

        # Footer
        ctk.CTkButton(settings_win, text="Close", fg_color="transparent", border_width=1, 
                       command=settings_win.destroy).pack(side="bottom", pady=30)

    def _on_tts_toggle(self, switch, engine_menu, engine_label):
        """Handle TTS enable/disable toggle."""
        enabled = switch.get() == 1
        self.config_data["tts_enabled"] = enabled
        self._save_config()
        self.engine.update_tts_config(enabled, self.engine.tts_engine)
        # Update engine menu state
        if enabled:
            engine_menu.configure(state="normal")
            engine_label.configure(text_color=("#1A1A1A", "#E9E9E9"))
        else:
            engine_menu.configure(state="disabled")
            engine_label.configure(text_color=("#6E6E73", "#999999"))
        self.show_toast(f"TTS {'enabled' if enabled else 'disabled'}")

    def _on_tts_engine_change(self, choice):
        """Handle TTS engine selection change."""
        label_to_key = {"Windows SAPI (Default)": "sapi", "pyttsx3 (Offline)": "pyttsx3", "Disabled": "off"}
        engine_key = label_to_key.get(choice, "sapi")
        self.config_data["tts_engine"] = engine_key
        self._save_config()
        tts_enabled = self.config_data.get("tts_enabled", True)
        self.engine.update_tts_config(tts_enabled, engine_key)
        self.show_toast(f"TTS engine set to {choice}")

    def _toggle_sidebar_emoji(self):
        """Toggle emoji expressiveness from the sidebar switch."""
        enabled = self.emoji_switch.get() == 1
        self.config_data["emoji_enabled"] = enabled
        self._save_config()
        self.engine.update_emoji_config(enabled)
        self.show_toast(f"Emojis {'enabled' if enabled else 'disabled'}")

    def _on_memory_toggle(self, switch):
        """Handle contextual memory enable/disable toggle."""
        enabled = switch.get() == 1
        self.config_data["memory_enabled"] = enabled
        self._save_config()
        self.engine._memory_enabled = enabled
        if not enabled:
            # Optionally clear memory when disabling
            self.engine.memory.clear()
        self.show_toast(f"Contextual memory {'enabled' if enabled else 'disabled'}")

    def _save_config(self):
        """Saves the current config_data back to config.json."""
        try:
            config_path = resource_path('config.json')
            with open(config_path, 'w') as f:
                json.dump(self.config_data, f, indent=4)
        except Exception:
            pass

    def change_appearance_mode(self):
        if self.appearance_mode_switch.get() == 1: # 1 means "on" (Dark mode)
            ctk.set_appearance_mode("Dark")
            self.appearance_mode_switch.configure(text="Dark")
            self.config_data["theme"] = "Dark"
        else:
            ctk.set_appearance_mode("Light")
            self.appearance_mode_switch.configure(text="Light")
            self.config_data["theme"] = "Light"
        self._save_config()

    def load_sidebar_history(self):
        """Populates the sidebar with real chat history from the database."""
        for widget in self.history_frame.winfo_children():
            widget.destroy()
            
        history_items = self.engine.get_chat_history()
        for item in history_items:
            btn = ctk.CTkButton(self.history_frame, text=f"  {item}", anchor="w", fg_color="transparent", 
                                text_color=("#6E6E73", "#999999"), hover_color=self.COLOR_SURFACE, height=40, corner_radius=10, font=self.FONT_NORMAL,
                                command=lambda i=item: self.input_field.insert(0, i))
            btn.pack(fill="x", pady=2)
            CTkTooltip(btn, f"Revisit: {item}")

if __name__ == "__main__":
    def launch_main(engine):
        app = NeutronUI(engine=engine)
        app.mainloop()

    splash = SplashScreen(on_complete_callback=launch_main)
    splash.mainloop()
