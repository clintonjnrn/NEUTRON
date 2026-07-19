from chatterbot import ChatBot
from nlp.nlp import NLPProcessor
from utils.pidgin_preprocessor import PidginPreprocessor
import skills.system_control as sys_skill
import skills.web_search as web_skill

class AssistantEngine:
    def __init__(self):
        self.chatbot = ChatBot('NEUTRON', storage_adapter='chatterbot.storage.SQLStorageAdapter', database_uri='sqlite:///database.db')
        self.nlp = NLPProcessor()
        self.pidgin = PidginPreprocessor()

    def get_response(self, text):
        clean_text = self.pidgin.normalize(text)
        intent = self.nlp.detect_intent(clean_text)

        try:
            if intent == "system_stat":
                usage = sys_skill.get_stats("usage")
                return {"text": f"System Usage: CPU at {usage}%", "source": "system"}
            
            if isinstance(intent, tuple):
                cmd, val = intent
                if cmd == "launch":
                    return {"text": sys_skill.launch_app(val), "source": "system"}
                if cmd == "wiki":
                    return {"text": web_skill.wiki_summary(val), "source": "wikipedia"}

            if intent == "web_search":
                query = clean_text.replace("search", "").strip()
                return {"text": web_skill.google_search(query), "source": "system"}
            
            if intent == "screenshot":
                return {"text": sys_skill.take_screenshot(), "source": "system"}

            # Fallback to Chat
            res = self.chatbot.get_response(clean_text)
            return {"text": str(res), "source": "bot"}

        except Exception:
            return {"text": "Please check internet connection", "source": "error"}

    def speak(self, text):
        print(f"NEUTRON: {text}")