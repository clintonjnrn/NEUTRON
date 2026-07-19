import os
import random # Import random for varied fallback responses
import json
from chatterbot import ChatBot
import time # Import time for delays
from core.nlp import NLPProcessor
from assets.pidgin_preprocessing import PidginPreprocessor
from assets.init import ConfidenceScorer, get_logic_adapters, get_fallback_responses
import skills.system_control as sys_skill
import skills.web_search as web_skill
import webbrowser
import pyautogui
import asyncio
from core.utils import resource_path
from core.emojis import EmojiMapper
from core.memory_tiered import ChatterbotMemory

class AssistantEngine:
    def __init__(self):
        CONFIG_FILE_PATH = resource_path('config.json')
        
        try:
            with open(CONFIG_FILE_PATH, 'r') as f:
                config_data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            config_data = {}
        
        # TTS Configuration
        self.tts_enabled = config_data.get("tts_enabled", True)
        self.tts_engine = config_data.get("tts_engine", "sapi")
        
        # Emoji expressiveness toggle
        self.emoji_enabled = config_data.get("emoji_enabled", True)
        self.emoji_mapper = EmojiMapper(nlp=None)  # nlp injected later if available

        # Contextual Memory — tiered memory with fact extraction and semantic retrieval
        self.memory = ChatterbotMemory(memory_file=resource_path("data/bot_memory.json"))
        self._memory_enabled = config_data.get("memory_enabled", True)

        DB_PATH = resource_path(config_data.get("db_path", "database/database.db"))

        # Ensure the database directory exists to prevent OperationalError
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

        # Optimization: Initialize ChatBot with a local-first mindset.
        # Note: If the app hangs here without internet, ensure your Logic Adapters 
        # are not configured to download datasets on the fly.
        self.chatbot = ChatBot(
            'NEUTRON',
            storage_adapter='chatterbot.storage.SQLStorageAdapter',
            logic_adapters=get_logic_adapters(),
            database_uri=f'sqlite:///{DB_PATH}'.replace('\\', '/'),
            read_only=True # Prevents accidental training during inference if not needed
        )
        self.nlp = NLPProcessor(config_file_path=CONFIG_FILE_PATH)
        self.pidgin = PidginPreprocessor(config_path=CONFIG_FILE_PATH)
        self.scorer = ConfidenceScorer()

        # Share the spaCy model singleton with the emoji mapper for sentiment analysis
        try:
            if self.nlp and self.nlp.nlp is not None:
                self.emoji_mapper.nlp = self.nlp.nlp
        except Exception:
            pass

        # Command Pattern Registry: Maps intent names to handler methods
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

    def _enrich_with_emoji(self, response, intent_name, data, original_text):
        """Adds emoji to response text if emoji mode is enabled."""
        if not self.emoji_enabled:
            return response
        enriched = dict(response)  # shallow copy
        enriched["text"] = self.emoji_mapper.enrich_response(
            response["text"],
            intent=intent_name,
            data=data,
            input_text=original_text,
            source=response.get("source", "bot")
        )
        return enriched

    def get_response(self, text):
        clean_text = self.pidgin.normalize(text)
        
        # ─── Record user message in contextual memory ───
        if self._memory_enabled:
            self.memory.add_exchange("user", text)
        
        # Unpack both the intent and the confidence signal from the NLP processor
        intent, intent_conf = self.nlp.detect_intent(clean_text)

        intent_name, data = (intent if isinstance(intent, tuple) else (intent, None))

        # 1. Dispatch to Skill Handlers (Command Pattern)
        if intent_name in self.command_map:
            try:
                web_skills = {"weather", "wiki", "web_search", "youtube_search", "maps_search", "news_search", "image_search", "youtube", "whatsapp"}
                response = self.command_map[intent_name](data, clean_text)
                if response:
                    # Record assistant response in memory
                    if self._memory_enabled:
                        self.memory.add_exchange("assistant", response["text"])
                    return self._enrich_with_emoji(response, intent_name, data, text)
            except Exception:
                if intent_name in web_skills:
                    return {"text": "Please check internet connection", "source": "error"}
                return {"text": "I encountered an error while executing that command.", "source": "error"}

        # 2. Local Chatbot Fallback (No Internet Required)
        try:
            # ─── Inject contextual memory into the query for better responses ───
            if self._memory_enabled:
                context = self.memory.get_full_context(max_exchanges=2)
                if context:
                    # Prepend context to the clean text so ChatterBot sees the
                    # conversation history as part of the incoming statement
                    contextual_query = context + "\n\nUser: " + clean_text
                else:
                    contextual_query = clean_text
            else:
                contextual_query = clean_text

            bot_res = self.chatbot.get_response(contextual_query)
            composite_score = self.scorer.get_composite_score(bot_res.confidence, intent_conf, clean_text)
            behavior = self.scorer.get_behavior_threshold(composite_score)

            final_text = str(bot_res)
            
            # If ChatterBot's BestMatch adapter returned its default "I am sorry, but I do not understand."
            # it means no match was found above its threshold. In this case, use a varied fallback.
            if final_text == "I am sorry, but I do not understand.":
                final_text = random.choice(get_fallback_responses())
            
            response = {"text": final_text, "source": "bot"}
            
            # Record assistant response in memory
            if self._memory_enabled:
                self.memory.add_exchange("assistant", final_text)
            
            return self._enrich_with_emoji(response, intent_name, data, text)
        except Exception as e:
            return {"text": "I encountered an error while processing your request.", "source": "error"}

    # --- Skill Handlers (Command Pattern) ---

    def _handle_system_stat(self, data, text):
        stat_value = asyncio.run(sys_skill.get_stats(data))
        if data == "time": return {"text": f"The current time is {stat_value}.", "source": "system"}
        if data == "date": return {"text": f"Today's date is {stat_value}.", "source": "system"}

        label_map = {"usage": "CPU Usage", "memory": "Memory", "battery": "Battery", "uptime": "System Uptime", "disk": "Disk Usage"}
        label = label_map.get(data, data.capitalize())
        unit = "%" if data in ["usage", "memory", "battery", "disk"] else ""
        return {"text": f"System Report: {label} is at {stat_value}{unit}.", "source": "system"}

    def _handle_network_stat(self, data, text):
        return {"text": f"System Network Info:\nLocal IP: {sys_skill.get_ip_address()}", "source": "system"}

    def _handle_lock_system(self, data, text):
        return {"text": sys_skill.lock_pc(), "source": "system"}

    def _handle_screenshot(self, data, text):
        return {"text": sys_skill.take_screenshot(), "source": "system"}

    def _handle_empty_recycle_bin(self, data, text):
        return {"text": sys_skill.empty_recycle_bin(), "source": "system"}

    def _handle_create_file(self, data, text):
        filename, content = data
        return {"text": sys_skill.create_file(filename, content), "source": "system"}

    def _handle_delete_file(self, data, text):
        return {"text": f"Are you sure you want to permanently delete: {data}?", "source": "system_action", "action": "delete_file", "metadata": data}

    def _handle_rename_file(self, data, text):
        old_name, new_name = data
        return {"text": sys_skill.rename_file(old_name, new_name), "source": "system"}

    def _handle_launch(self, data, text):
        return {"text": sys_skill.launch_app(data), "source": "system"}

    def _handle_media_control(self, data, text):
        pyautogui.press(data)
        return {"text": f"Executed media command: {data}.", "source": "system"}

    def _handle_type_document(self, data, text):
        pyautogui.hotkey('win', 'r')
        time.sleep(0.4)
        pyautogui.write('notepad', interval=0.01)
        pyautogui.press('enter')
        time.sleep(1.2)
        pyautogui.write(f"--- NEUTRON GENERATED DOCUMENT ---\n\n{data}", interval=0.02)
        return {"text": "Notepad launched and document content typed.", "source": "system"}

    def _handle_open_url(self, data, text):
        webbrowser.open(data)
        return {"text": f"Opening {data} in your browser.", "source": "system"}

    def _handle_open_folder(self, data, text):
        return {"text": sys_skill.open_folder(data), "source": "system"}

    def _handle_system_power(self, data, text):
        if data == "shutdown":
            return {"text": "Are you sure you want to shut down the system?", "source": "system_action", "action": "shutdown"}
        return {"text": "Are you sure you want to restart the system?", "source": "system_action", "action": "restart"}

    def _handle_weather(self, data, text):
        if data == "general": return {"text": "Please specify a location for the weather forecast.", "source": "system"}
        return {"text": web_skill.get_weather(data), "source": "system"}

    def _handle_wiki(self, data, text):
        res = web_skill.wiki_summary(data)
        return {"text": res, "source": "wikipedia"} if "couldn't find" not in res else None

    def _handle_web_search(self, data, text):
        return {"text": web_skill.google_search(data), "source": "system"}

    def _handle_youtube_search(self, data, text):
        return {"text": web_skill.search_youtube(data), "source": "system"}

    def _handle_maps_search(self, data, text):
        return {"text": web_skill.search_maps(data), "source": "system"}

    def _handle_news_search(self, data, text):
        return {"text": web_skill.search_news(data), "source": "system"}

    def _handle_image_search(self, data, text):
        return {"text": web_skill.search_images(data), "source": "system"}

    def _handle_youtube(self, data, text):
        return {"text": web_skill.play_youtube(data), "source": "system"}

    def _handle_whatsapp(self, data, text):
        content = text.replace("whatsapp", "").strip()
        parts = content.split(" ", 1)
        if len(parts) == 2:
            return {"text": web_skill.send_whatsapp(parts[0], parts[1]), "source": "system"}
        return {"text": "Please provide a number and message for WhatsApp.", "source": "system"}

    def speak(self, text):
        """Speaks the given text using the configured TTS engine."""
        if not self.tts_enabled:
            return
        
        if self.tts_engine == "sapi":
            try:
                import win32com.client
                speaker = win32com.client.Dispatch("SAPI.SpVoice")
                speaker.Speak(text)
            except Exception:
                print(f"NEUTRON: {text}")
        elif self.tts_engine == "pyttsx3":
            try:
                import pyttsx3
                engine = pyttsx3.init()
                engine.say(text)
                engine.runAndWait()
            except Exception:
                print(f"NEUTRON: {text}")
        else:
            # Engine is "off" or unknown — just print
            print(f"NEUTRON: {text}")

    def update_tts_config(self, tts_enabled, tts_engine):
        """Update TTS settings at runtime without reinitializing the engine."""
        self.tts_enabled = tts_enabled
        self.tts_engine = tts_engine

    def update_emoji_config(self, emoji_enabled):
        """Toggle emoji expressiveness on/off at runtime."""
        self.emoji_enabled = emoji_enabled

    def get_chat_history(self, limit=5):
        """Retrieves the most recent unique user messages for the UI history bar.
        
        Uses raw SQLite to bypass chatterbot's ORM lazy-loading issues.
        """
        try:
            import sqlite3
            from core.utils import resource_path
            import json, os
            
            CONFIG_FILE_PATH = resource_path('config.json')
            try:
                with open(CONFIG_FILE_PATH, 'r') as f:
                    config_data = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                config_data = {}
            
            DB_PATH = resource_path(config_data.get("db_path", "database/database.db"))
            
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute(
                "SELECT DISTINCT text FROM statement WHERE LENGTH(text) > 2 AND LENGTH(text) < 40 "
                "ORDER BY id DESC LIMIT ?",
                (limit * 2,)  # Fetch extra to account for possible duplicates after dedup
            )
            rows = c.fetchall()
            conn.close()
            
            history = []
            for (text,) in rows:
                if text not in history:
                    history.append(text)
                    if len(history) >= limit:
                        break
            return history[:limit]
        except Exception:
            return []

    def execute_action(self, action, metadata):
        """Executes a previously confirmed system action."""
        if action == "delete_file":
            return sys_skill.delete_file(metadata)
        return "Action not recognized."