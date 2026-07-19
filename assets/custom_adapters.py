import os
from chatterbot.logic import LogicAdapter
from chatterbot.conversation import Statement
import spacy
import skills.system_control as sys_skill
import datetime # Added for date/time functionality
from pathlib import Path

class UnifiedSkillAdapter(LogicAdapter):
    """Provides conversational access to system data.
    Physical actions are offloaded to core/engine.py for hierarchy.
    """
    def __init__(self, chatbot, **kwargs):
        super().__init__(chatbot, **kwargs)
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except (OSError, ImportError):
            print("Warning: spaCy 'en_core_web_sm' model not found for UnifiedSkillAdapter.")
            self.nlp = None

    def can_process(self, statement):
        text = statement.text.lower()
        if text.startswith('/search'):
            return True

        keywords = [
            "cpu", "usage", "memory", "ram", "battery", "uptime", "stats",
            "status", "performance", "date", "time", "day" # Added date/time keywords
        ]
        return any(k in text for k in keywords)

    def process(self, input_statement, additional_response_selection_parameters=None):
        text = input_statement.text.lower()

        # Handle Local File Search Command
        if text.startswith('/search'):
            query = text.replace('/search', '').strip()
            if not query:
                return Statement(text="Please provide a filename or keyword after /search.", confidence=1.0)
            
            results = self._search_local_files(query)
            if results:
                response_text = "I found these local files:\n- " + "\n- ".join(results)
            else:
                response_text = f"I couldn't find any local files matching '{query}'."
            
            selected_statement = Statement(text=response_text)
            selected_statement.confidence = 1.0
            return selected_statement

        response_text = "I couldn't retrieve those specific stats right now."
        confidence = 0.0

        # Determine the specific metric requested
        metric = "usage"
        if "memory" in text or "ram" in text:
            metric = "memory"
        elif "battery" in text:
            metric = "battery"
        elif "uptime" in text:
            metric = "uptime"

        try:
            stat_value = sys_skill.get_stats(metric)
            response_text = f"Internal systems report: {metric.capitalize()} is currently at {stat_value}."
            confidence = 0.95
        except Exception:
            confidence = 0.0

        selected_statement = Statement(text=response_text)
        selected_statement.confidence = confidence
        return selected_statement

    def _search_local_files(self, query):
        """
        Optimized search using generators and pathlib.
        """
        matches = []
        limit = 5
        # Pre-lower the query once to avoid doing it millions of times in the loop
        search_term = query.lower()
        
        # Define paths as Path objects
        search_dirs = [
            Path.home() / folder for folder in ["Documents", "Downloads", "Desktop", "Pictures"]
        ]

        for base_dir in search_dirs:
            if not base_dir.is_dir():
                continue
                
            # Use rglob (recursive glob) which is highly optimized
            # It returns a generator, so it doesn't load everything into memory at once
            for path in base_dir.rglob("*"):
                try:
                    if search_term in path.name.lower():
                        matches.append(str(path))
                    
                    if len(matches) >= limit:
                        return matches
                except PermissionError:
                    continue # Skip system-protected files
                    
        return matches