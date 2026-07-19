import math
from typing import TypedDict, Literal

class EngineResponse(TypedDict):
    text: str
    source: str
    action: str | None

class ConfidenceScorer:
    __slots__ = ('session_trust', 'min_trust', 'max_trust')

    def __init__(self):
        self.session_trust = 1.0  # Multiplier that adapts during chat
        self.min_trust = 0.5
        self.max_trust = 1.5

    def update_trust(self, feedback_type):
        """Adjusts trust multiplier based on interaction quality."""
        if feedback_type == "positive":
            self.session_trust = min(self.session_trust + 0.1, self.max_trust)
        elif feedback_type == "negative":
            self.session_trust = max(self.session_trust - 0.2, self.min_trust)

    def get_composite_score(self, raw_sim, intent_signal, input_text):
        """
        Calculates a well-calibrated confidence score.
        Weights: 50% Similarity, 30% Intent Match, 20% Adaptive Trust.
        """
        # 1. Penalty for very short or ambiguous inputs
        penalty = 0
        if len(input_text.split()) < 2:
            penalty += 0.3

        # 2. Composite Formula
        # intent_signal is 1.0 if a specific skill/wiki was matched, 0.2 if general chat
        base_score = (raw_sim * 0.5) + (intent_signal * 0.3)
        
        # 3. Apply Adaptive Multiplier
        final_score = (base_score * self.session_trust) - penalty
        
        # 4. Calibration (Sigmoid to keep it 0-1 and realistic)
        return self._sigmoid_calibration(final_score)

    def _sigmoid_calibration(self, x):
        """Maps the score into a probability-like curve."""
        # Center the sigmoid at 0.5
        try:
            return 1 / (1 + math.exp(-10 * (x - 0.5)))
        except OverflowError:
            return 0.0 if x < 0.5 else 1.0

    def get_behavior_threshold(self, score):
        """Returns how the bot should behave based on score."""
        if score > 0.75:
            return "confident"
        elif score > 0.45:
            return "uncertain"
        return "fallback"

def get_pidgin_answers():
    """Extracts all answers from the PIDGIN_TRAINING_DATA."""
    from assets.pidgin_preprocessing import PIDGIN_TRAINING_DATA
    return [item[1] for item in PIDGIN_TRAINING_DATA]

def get_fallback_responses():
    """Provides a list of varied fallback responses."""
    general_fallbacks = [
        "I'm not quite sure how to respond to that.",
        "That's an interesting thought, but I don't have a direct answer.",
        "My apologies, I don't have information on that topic.",
        "Could you rephrase that, please? I'm having trouble understanding.",
        "I'm still learning, and that's a bit beyond my current capabilities.",
        "I don't have a predefined response for that. Is there anything else I can help with?",
        "I'm sorry, I don't have enough information to help with that.",
        "I'm not programmed to handle that specific request."
    ]
    # Combine general fallbacks with pidgin answers for more diverse responses
    return general_fallbacks + get_pidgin_answers()

def get_logic_adapters():
    """Defines the logic adapters used by the ChatterBot instance."""
    return [
        {
            "import_path": "chatterbot.logic.BestMatch",
            "default_response": "I am sorry, but I do not understand.",
            "maximum_similarity_threshold": 0.70 # Lowered threshold for more flexibility
        },
        {
            "import_path": "chatterbot.logic.SpecificResponseAdapter",
            "input_text": "who are you",
            "output_text": "I am NEUTRON, an advanced AI assistant designed to optimize your workflow and manage your system."
        },
        {
            "import_path": "chatterbot.logic.SpecificResponseAdapter",
            "input_text": "hello",
            "output_text": "Systems online. Greetings! How can NEUTRON assist you today?"
        },
        {
            "import_path": "assets.custom_adapters.UnifiedSkillAdapter"
        },
        "chatterbot.logic.MathematicalEvaluation", # Handles math (e.g., "what is 5 * 5")
        "chatterbot.logic.TimeLogicAdapter",        # Handles time (e.g., "what time is it?")
        # "chatterbot.logic.UnitConversion"           # Removed due to missing 'pint' dependency
    ]

def get_training_corpus():
    """Centralized training data provider for core.engine."""
    from assets.pidgin_preprocessing import PIDGIN_TRAINING_DATA
    return PIDGIN_TRAINING_DATA
