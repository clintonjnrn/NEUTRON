"""
NLPProcessor — Intent detection using spaCy + regex + keyword matching.

Optimized with single-pass spaCy processing to avoid redundant model calls.

Performance optimizations in this version:
- Module-level spaCy singleton (loaded once, shared across all NLPProcessor instances)
- Module-level pre-compiled regex patterns (compiled once at import)
- Module-level installed apps cache (read from disk once)
"""

import spacy
from data.intents import APP_MAP
import os
import json
import re
import threading
from core.utils import resource_path

# ─── Module-level lazy singleton for spaCy model ───
_NLP_MODEL = None
_MODEL_NAME = "en_core_web_sm"
_NLP_LOCK = threading.Lock()


def _get_nlp():
    """Return the shared spaCy singleton, loading it on first call (thread-safe)."""
    global _NLP_MODEL
    if _NLP_MODEL is None:
        with _NLP_LOCK:
            # Double-checked locking
            if _NLP_MODEL is None:
                try:
                    _NLP_MODEL = spacy.load(_MODEL_NAME)
                except OSError:
                    _NLP_MODEL = None
    return _NLP_MODEL


def set_nlp_model(model_name_or_path):
    """Override the spaCy model name/path used by the singleton.
    
    Call this before any NLPProcessor is instantiated.
    Example: set_nlp_model("en_core_web_md")
    """
    global _MODEL_NAME, _NLP_MODEL
    _MODEL_NAME = model_name_or_path
    _NLP_MODEL = None  # Force re-load on next access


def reload_nlp():
    """Force the spaCy singleton to reload on next access (useful after model change)."""
    global _NLP_MODEL
    _NLP_MODEL = None


# ─── Module-level pre-compiled regex patterns ───
_REGEX_PATTERNS = {
    "create_file": re.compile(r"(?:create|make)\s+(?:a\s+)?file\s+(?:named\s+|called\s+)?"),
    "delete_file": re.compile(r"(?:delete|remove)\s+(?:the\s+)?file\s+"),
    "rename_file": re.compile(r"rename\s+(?:the\s+)?file\s+"),
    "youtube_search": re.compile(r"youtube search"),
    "play_on_youtube": re.compile(r"playonyt"),
    "play_youtube": re.compile(r"play"),
    "maps_search": re.compile(r"google maps|location of|where is"),
    "image_search": re.compile(r"google images|picture of"),
    "news_search": re.compile(r"google news|news about"),
    "wiki": re.compile(r"wikipedia"),
    "network_stat": re.compile(r"my ip|network info"),
    "lock_system": re.compile(r"lock.*pc"),
    "screenshot": re.compile(r"screenshot"),
    "empty_recycle_bin": re.compile(r"empty recycle bin|clear trash"),
    "shutdown": re.compile(r"shutdown|shut down"),
    "restart": re.compile(r"restart"),
    "media_control": re.compile(r"play music|pause music|play/pause|next song|skip song|previous song|volume up|volume down|mute|unmute"),
    "type_document": re.compile(r"^(?:type|write|create)\s+(?:a\s+)?(?:document|note|text)?\s*(?:about|called|[:])?\s*(.*)"),
    "open_url": re.compile(r"(open|go to)\s+(?:website\s+)?(https?://[^\s]+|\w+\.(com|org|net|io|gov|edu)[^\s]*)"),
    "open_folder": re.compile(r"open folder |go to folder ")
}


# ─── Module-level cache for installed apps ───
_INSTALLED_APPS = None


def _load_installed_apps_global():
    """Load installed_apps.json from disk once and cache the result."""
    global _INSTALLED_APPS
    if _INSTALLED_APPS is not None:
        return _INSTALLED_APPS
    app_file_path = resource_path(os.path.join('data', 'installed_apps.json'))
    if os.path.exists(app_file_path):
        with open(app_file_path, 'r', encoding='utf-8') as f:
            _INSTALLED_APPS = json.load(f)
    else:
        _INSTALLED_APPS = {}
    return _INSTALLED_APPS


def clear_caches():
    """Clear all module-level caches (useful for testing/reloading)."""
    global _NLP_MODEL, _INSTALLED_APPS
    _NLP_MODEL = None
    _INSTALLED_APPS = None


class NLPProcessor:
    def __init__(self, config_file_path=None):
        """Initialise the NLP processor.

        * The spaCy model is a module-level singleton loaded lazily on first use
          to avoid blocking application start‑up and to share memory across instances.
        * Configuration files are read once and cached.
        * Regular expressions are pre‑compiled at module level for performance.
        """
        self.config_data = {}
        if config_file_path:
            try:
                with open(config_file_path, 'r') as f:
                    self.config_data = json.load(f)
            except Exception:
                # If config cannot be read we simply continue with defaults
                pass
        # Instance-level installed apps (falls back to module cache)
        self.installed_apps = _load_installed_apps_global()

    @property
    def nlp(self):
        """Return the shared spaCy model singleton (lazy-loaded)."""
        return _get_nlp()

    def _get_location_from_doc(self, doc):
        """Extracts a GPE/LOC entity from a spaCy doc if present."""
        if doc is None:
            return None
        for ent in doc.ents:
            if ent.label_ in ("GPE", "LOC"):
                return ent.text
        return None

    def detect_intent(self, text):
        text = text.lower()

        # 0. Bypass for Command Prefixes
        if text.startswith('/'):
            return "chat", 0.1

        # ─── Single-pass spaCy processing ───
        doc = None
        lemmas = None
        nlp_model = self.nlp
        if nlp_model:
            doc = nlp_model(text)
            lemmas = [token.lemma_ for token in doc]
        else:
            lemmas = text.split()

        # ─── Weather (uses doc for NER) ───
        if "weather" in text or "temperature" in text or "forecast" in text:
            location_keywords = ["in", "for", "of"]
            found_location = None
            for keyword in location_keywords:
                match = re.search(rf"(?:weather|temperature|forecast)\s+{keyword}\s+([\w\s]+)", text)
                if match:
                    found_location = match.group(1).strip()
                    break
            if not found_location and doc:
                found_location = self._get_location_from_doc(doc)
            if found_location:
                return ("weather", found_location), 0.9
            return ("weather", "general"), 0.7

        # ─── File Management ───
        create_match = _REGEX_PATTERNS["create_file"].search(text)
        if create_match:
            rest = text[create_match.end():].strip()
            if " with content " in rest:
                filename, content = rest.split(" with content ", 1)
                return ("create_file", (filename.strip(), content.strip())), 1.0
            return ("create_file", (rest, "")), 1.0

        delete_match = _REGEX_PATTERNS["delete_file"].search(text)
        if delete_match:
            return ("delete_file", text[delete_match.end():].strip()), 1.0

        rename_match = _REGEX_PATTERNS["rename_file"].search(text)
        if rename_match:
            rest = text[rename_match.end():].strip()
            if " to " in rest:
                old_name, new_name = rest.split(" to ", 1)
                return ("rename_file", (old_name.strip(), new_name.strip())), 1.0

        # ─── YouTube & Web Search ───
        if "youtube search" in text:
            return ("youtube_search", text.replace("youtube search", "").strip()), 0.8

        if "playonyt" in text:
            return ("youtube", re.sub(r'^playonyt\s*', '', text).strip()), 0.95

        if "play" in text and "youtube" in text:
            query = re.sub(r'^play\s+', '', text).replace("on youtube", "").replace("youtube", "").strip()
            return ("youtube", query), 0.9

        if "google maps" in text or "location of" in text or "where is" in text:
            query = text.replace("google maps", "").replace("location of", "").replace("where is", "").strip()
            if query:
                return ("maps_search", query), 0.8

        if "google images" in text or "picture of" in text:
            query = text.replace("google images", "").replace("picture of", "").strip()
            if query:
                return ("image_search", query), 0.8

        if "google news" in text or "news about" in text:
            query = text.replace("google news", "").replace("news about", "").strip()
            if query:
                return ("news_search", query), 0.8

        if "wikipedia" in text:
            query = text.replace("wikipedia search", "").replace("wikipedia", "").strip()
            if query:
                return ("wiki", query), 0.9

        # ─── System Commands (uses lemmas from single pass) ───
        if any(k in lemmas for k in ["cpu", "usage", "load", "processor"]):
            return ("system_stat", "usage"), 1.0
        if any(k in lemmas for k in ["memory", "ram"]):
            return ("system_stat", "memory"), 1.0
        if "battery" in lemmas:
            return ("system_stat", "battery"), 1.0
        if any(k in lemmas for k in ["disk", "storage", "space"]):
            return ("system_stat", "disk"), 1.0
        if "time" in lemmas:
            return ("system_stat", "time"), 1.0
        if "date" in lemmas:
            return ("system_stat", "date"), 1.0
        if "uptime" in lemmas or "runtime" in lemmas or ("how" in lemmas and "long" in lemmas):
            if any(k in lemmas for k in ["run", "uptime", "up", "on", "system"]):
                return ("system_stat", "uptime"), 1.0

        if "my ip" in text or "network info" in text:
            return "network_stat", 1.0
        if "lock" in text and "pc" in text:
            return "lock_system", 1.0
        if "screenshot" in text:
            return "screenshot", 1.0
        if "empty recycle bin" in text or "clear trash" in text:
            return "empty_recycle_bin", 1.0
        if "shutdown" in text or "shut down" in text:
            return ("system_power", "shutdown"), 1.0
        if "restart" in text:
            return ("system_power", "restart"), 1.0

        # ─── Media Control ───
        if "play music" in text or "pause music" in text or "play/pause" in text:
            return ("media_control", "playpause"), 0.9
        if "next song" in text or "skip song" in text:
            return ("media_control", "nexttrack"), 0.9
        if "previous song" in text or "back song" in text:
            return ("media_control", "prevtrack"), 0.9
        if "volume up" in text:
            return ("media_control", "volumeup"), 0.9
        if "volume down" in text:
            return ("media_control", "volumedown"), 0.9
        if "mute" in text or "unmute" in text:
            return ("media_control", "volumemute"), 0.9

        # ─── Typing Automation ───
        type_match = _REGEX_PATTERNS["type_document"].match(text)
        if type_match and type_match.group(1):
            return ("type_document", type_match.group(1).strip()), 1.0

        # ─── Web Navigation ───
        url_match = _REGEX_PATTERNS["open_url"].search(text)
        if url_match:
            return ("open_url", url_match.group(2)), 1.0

        # ─── Open Folder ───
        if text.startswith("open folder ") or text.startswith("go to folder "):
            folder_name = re.sub(r'^(open|go to)\s+folder\s+', '', text)
            return ("open_folder", folder_name.strip()), 1.0

        # ─── Launch Apps ───
        if "open" in text or "launch" in text:
            for app_name, app_command in self.installed_apps.items():
                if app_name.lower() in text or app_name.lower().replace(" ", "") in text.replace(" ", ""):
                    return ("launch", app_command), 0.95
            for app in APP_MAP:
                if app in text:
                    return ("launch", APP_MAP[app]), 0.9

        if "google" in text or "search for" in text or "search" in text:
            query = text.replace("google", "").replace("search for", "").replace("search", "").strip()
            return ("web_search", query), 0.8

        if "whatsapp" in text:
            return "whatsapp", 0.9

        # ─── Wikipedia / Entity Check (uses doc from single pass) ───
        if doc:
            # Check if it's a question
            is_question = any(token.tag_ in ("WDT", "WP", "WRB") for token in doc) or text.endswith("?")

            # Extract entities or noun phrases
            subjects = [ent.text.strip() for ent in doc.ents]
            if not subjects:
                current_phrase = []
                for token in doc:
                    if token.pos_ in ("PROPN", "NOUN"):
                        current_phrase.append(token.text)
                    elif current_phrase:
                        subjects.append(" ".join(current_phrase))
                        current_phrase = []
                if current_phrase:
                    subjects.append(" ".join(current_phrase))

            if is_question and subjects and not text.startswith("how"):
                query_words = {"who", "what", "where", "how", "why"}
                filtered = [s for s in subjects if s.lower() not in query_words]
                final_query = filtered[0] if filtered else subjects[0]
                return ("wiki", final_query), 0.8

        return "chat", 0.2