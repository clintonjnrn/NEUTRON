"""
EmojiMapper — Adds expressive emojis to NEUTRON's responses.

Uses spaCy lemmas + intent mapping + sentiment analysis to choose
contextually appropriate emojis for every response.
"""

import random

# ─── Intent → Emoji Map ───
# Each intent maps to a primary emoji and optional context-specific alternates.
INTENT_EMOJI_MAP = {
    # System Monitoring
    "system_stat": {
        "usage": "💻",
        "memory": "🧠",
        "battery": "🔋",
        "uptime": "⏱️",
        "disk": "💾",
        "time": "⏰",
        "date": "📅",
    },
    "network_stat":      "🌐",
    "lock_system":       "🔒",
    "screenshot":        "📸",
    "empty_recycle_bin": "🗑️",
    "create_file":       "📄",
    "delete_file":       "🗑️",
    "rename_file":       "✏️",
    "launch":            "🚀",
    "media_control": {
        "playpause": "▶️",
        "nexttrack": "⏭️",
        "prevtrack": "⏮️",
        "volumeup":  "🔊",
        "volumedown": "🔉",
        "volumemute": "🔇",
    },
    "type_document":     "📝",
    "open_url":          "🔗",
    "open_folder":       "📁",
    "system_power": {
        "shutdown": "🔌",
        "restart":  "🔄",
    },
    # Web & Search
    "weather":           "🌤️",
    "wiki":              "📖",
    "web_search":        "🔍",
    "youtube_search":    "🔎",
    "youtube":           "📺",
    "maps_search":       "🗺️",
    "news_search":       "📰",
    "image_search":      "🖼️",
    "whatsapp":          "💬",
    # General
    "chat":              "🤖",
}

# ─── Mood / Sentiment Emojis ───
# Used when spaCy detects sentiment or keywords in the raw input.
POSITIVE_EMOJIS  = ["😊", "👍", "🎉", "✨", "💪", "🌟", "🔥", "🙌"]
NEUTRAL_EMOJIS   = ["🤖", "💡", "🧐", "🤔", "📌", "⚡"]
NEGATIVE_EMOJIS  = ["😔", "😕", "⚠️", "🫤", "🤷"]
GREETING_EMOJIS  = ["👋", "😄", "🤗", "👋🏻", "🙂"]
FAREWELL_EMOJIS  = ["👋", "🚀", "🌟", "💫", "😊"]
ERROR_EMOJIS     = ["⚠️", "❌", "😔", "🔄", "🤔"]
CONFIRM_EMOJIS   = ["⚠️", "🤔", "❓", "🧐"]
SUCCESS_EMOJIS   = ["✅", "🎉", "✨", "👍", "💪"]

# ─── Keywords for mood detection ───
POSITIVE_WORDS = {
    "good", "great", "awesome", "amazing", "fantastic", "excellent", "happy",
    "wonderful", "beautiful", "love", "perfect", "nice", "cool", "thanks",
    "thank", "appreciate", "brilliant", "superb", "fine", "well", "glad",
    "yes", "sure", "absolutely", "definitely", "fantastic", "madd", "nawa"
}

NEGATIVE_WORDS = {
    "bad", "terrible", "awful", "horrible", "sad", "angry", "upset",
    "disappointed", "hate", "terrible", "worst", "poor", "wrong",
    "broken", "fail", "failed", "error", "issue", "problem", "sorry",
    "tired", "bored", "sick", "hard", "tough", "stress", "fear"
}

GREETING_WORDS = {
    "hello", "hi", "hey", "greetings", "morning", "afternoon", "evening",
    "sup", "yo", "howdy", "hola", "how far", "hwfa", "xup"
}

FAREWELL_WORDS = {
    "bye", "goodbye", "see you", "later", "cya", "farewell", "night",
    "sleep", "g2g", "go well", "safe journey"
}


class EmojiMapper:
    """Maps intents and input text to appropriate emojis."""

    def __init__(self, nlp=None):
        self.nlp = nlp  # spaCy model reference (optional)

    def get_emoji(self, intent, data=None, input_text="", source=""):
        """
        Returns the best emoji for a given intent + context.

        Args:
            intent: The matched intent name (e.g. "system_stat", "wiki")
            data: Optional sub-data (e.g. "usage", "shutdown")
            input_text: The user's original input for mood detection
            source: Response source ("system", "bot", "wikipedia", "error", "system_action")

        Returns:
            A single emoji string, or empty string if mapping not found.
        """
        # Special cases based on source
        if source == "error":
            return random.choice(ERROR_EMOJIS)
        if source == "system_action":
            return random.choice(CONFIRM_EMOJIS)

        # Check if this is a general chat intent
        if intent == "chat":
            return self._mood_emoji(input_text)

        # Look up the intent in our map
        mapping = INTENT_EMOJI_MAP.get(intent)
        if mapping is None:
            return self._mood_emoji(input_text)

        # If mapping is a dict with sub-keys (like system_stat or media_control)
        if isinstance(mapping, dict):
            if data and data in mapping:
                return mapping[data]
            # Fallback: return first value in the dict
            return next(iter(mapping.values()))

        # Direct string mapping
        if isinstance(mapping, str):
            return mapping

        return ""

    def _mood_emoji(self, text):
        """Detects the user's mood from text and returns a matching emoji."""
        if not text:
            return random.choice(NEUTRAL_EMOJIS)

        text_lower = text.lower().strip()

        # Check for greetings
        if any(g in text_lower for g in GREETING_WORDS):
            return random.choice(GREETING_EMOJIS)

        # Check for farewells
        if any(f in text_lower for f in FAREWELL_WORDS):
            return random.choice(FAREWELL_EMOJIS)

        # Check for positive/negative sentiment using spaCy if available
        if self.nlp:
            try:
                doc = self.nlp(text_lower)
                if doc.sentiment > 0.15:
                    return random.choice(POSITIVE_EMOJIS)
                if doc.sentiment < -0.15:
                    return random.choice(NEGATIVE_EMOJIS)
            except Exception:
                pass

        # Fallback: keyword-based mood detection
        words = set(text_lower.split())
        pos_count = len(words & POSITIVE_WORDS)
        neg_count = len(words & NEGATIVE_WORDS)

        if pos_count > neg_count:
            return random.choice(POSITIVE_EMOJIS)
        if neg_count > pos_count:
            return random.choice(NEGATIVE_EMOJIS)

        return random.choice(NEUTRAL_EMOJIS)

    def enrich_response(self, text, intent, data=None, input_text="", source=""):
        """
        Prepends an appropriate emoji to the response text.
        Only adds if the text doesn't already start with an emoji.
        """
        emoji = self.get_emoji(intent, data, input_text, source)
        if not emoji:
            return text
        # Don't double-emoji
        if text and (text[0] in "😀😁😂🤣😃😄😅😆😉😊😋😎😍😘🥰😗😙😚🙂🤗🤩🤔🤨😐😑😶🙄😏😣😥😮🤐😯😪😫😴😌😛😜😝🤤😒😓😔😕🙃🤑😲☹️🙁😖😞😟😤😢😭😦😧😨😩🤯😬😰😱🥵🥶😳🤪😵😡😠🤬"
                     "👍👎👊✊🤛🤜👏🙌👐🤲🤝🙏✌️🤟🤘👌👍🏻👍🏼👍🏽👍🏾👍🏿"
                     "💪🔥🌟⭐✨⚡💫🎉🎊🎈🎁🏆🥇🥈🥉"
                     "💻🖥️📱💾💿📀🧠🔋⏰📅💾📸🗑️📄✏️🚀🔊🔉🔇📝🔗📁🔌🔄"
                     "🌤️📖🔍📺🗺️📰🖼️💬🤖😊😔⚠️❌✅👋🌐🔒😄🙂😕🫤🤷🎉✨💡🧐🤔📌"):
            return text
        return f"{emoji} {text}"

    def enrich_source_emoji(self, source, text=""):
        """Returns an emoji for the response source badge."""
        source_map = {
            "system": "⚙️",
            "wikipedia": "📖",
            "bot": "🤖",
            "error": "⚠️",
            "system_action": "⚠️",
        }
        return source_map.get(source, "🤖")