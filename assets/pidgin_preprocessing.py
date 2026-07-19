import json
import re
import os

class PidginPreprocessor:
    def __init__(self, config_path=None):
        self.mapping = {}
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    self.mapping = config.get("pidgin_mapping", {})
            except Exception:
                self.mapping = {}

    def normalize(self, text):
        if not text: return ""
        text = text.lower()
        # Sort by length descending to ensure longer phrases are matched before individual words
        for pidgin_phrase, standard_english in sorted(self.mapping.items(), key=lambda x: len(x[0]), reverse=True):
            text = re.sub(rf'\b{re.escape(pidgin_phrase)}\b', standard_english, text)
        return text

PIDGIN_TRAINING_DATA = [
  ["how far", "i dey fine"],
  ["how you dey", "i dey alright"],
  ["wetin dey happen", "nothing much"],
  ["wetin dey sup", "all good"],
  ["how body", "body dey okay"],
  ["you dey alright", "yes i dey"],
  ["morning", "morning how you dey"],
  ["good afternoon", "afternoon i greet you"],
  ["good evening", "evening how far"],
  ["you dey where", "i dey house"],
  ["where you dey", "i dey office"],
  ["you dey go where", "i dey go market"],
  ["where you wan go", "i wan go town"],
  ["you go come", "i go try come"],
  ["you fit come", "yes i fit come"],
  ["you dey come", "i dey come"],
  ["you no go come", "i no sure"],
  ["wetin you dey do", "i dey rest"],
  ["wetin you dey do now", "i dey work"],
  ["you busy", "small"],
  ["you free", "yes i free"],
  ["abeg help me", "wetin you need"],
  ["i need help", "tell me wetin happen"],
  ["you fit help me", "yes i fit help"],
  ["i get problem", "wetin be the problem"],
  ["i tire", "rest small"],
  ["this thing hard", "just try small"],
  ["i no understand", "i go explain"],
  ["wetin you mean", "make i talk am again"],
  ["i dey hungry", "go chop something"],
  ["you don chop", "yes i don chop"],
  ["make we chop", "okay make we go"],
  ["i wan eat", "wetin you wan chop"],
  ["guy i'm broke", "no wahala e go better"],
  ["i no get money", "manage small"],
  ["things hard", "e go better"],
  ["life tough", "just dey strong"],
  ["i dey sick", "you go see doctor"],
  ["my body no well", "take medicine"],
  ["i get headache", "go rest small"],
  ["you hear the news", "no wetin happen"],
  ["wetin happen", "i no sure yet"],
  ["any update", "nothing new"],
  ["i dey bored", "find something do"],
  ["no light", "na normal thing"],
  ["network bad", "na wah"],
  ["thank you", "no wahala"],
  ["thanks", "you welcome"],
  ["i appreciate", "no problem"],
  ["sorry", "no wahala"],
  ["i'm sorry", "e no bad"],
  ["forgive me", "i don forgive you"],
  ["you sabi am", "yes i sabi"],
  ["you know am", "i know small"],
  ["i no sabi", "i go learn"],
  ["make we go", "okay make we move"],
  ["come make we go", "i dey come"],
  ["wait for me", "i dey wait"],
  ["call me", "i go call you"],
  ["i go call you", "okay i go wait"],
  ["text me", "i go message you"],
  ["wetin be your name", "my name na john"],
  ["who you be", "i be student"],
  ["tell me about you", "i dey learn coding"],
  ["you like am", "yes i like am"],
  ["you enjoy am", "e sweet well well"],
  ["how e be", "e dey okay"],
  ["rain dey fall", "yes everywhere don wet"],
  ["sun hot", "weather too hot"],
  ["today cold small", "true"],
  ["you go school", "yes i dey go"],
  ["wetin you dey study", "i dey study tech"],
  ["school dey hard", "very hard"],
  ["you dey work", "yes i get work"],
  ["wetin be your job", "i be developer"],
  ["work dey stress", "na so e be"],
  ["make we gist", "wetin you wan talk"],
  ["i get gist", "tell me"],
  ["you hear am", "no i never hear"],
  ["i dey happy", "na good thing"],
  ["i sad", "sorry about that"],
  ["i dey fear", "no fear"],
  ["wetin you want", "i want help"],
  ["why you call me", "i need info"],
  ["wetin you need", "your advice"],
  ["go well", "you too"],
  ["safe journey", "thank you"],
  ["see you later", "no wahala"]
]