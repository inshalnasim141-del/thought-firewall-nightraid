import json
import re
from typing import Dict, List


class EmotionAgent:
    """
    Thought Firewall - Social Media Emotional Manipulation Detection Agent

    Fully offline version.
    Compatible with parallel multi-agent architecture.
    """

    def __init__(self):

        self.trigger_words = {
            "fear_bait": [
                "danger", "threat", "deadly", "terrifying",
                "scary", "unsafe", "warning", "at risk",
                "under attack", "you are not safe", "this could happen to you"
            ],

            "rage_bait": [
                "this should make you angry", "how dare they",
                "they got away with it", "absolute disgrace",
                "disgusting", "betrayal", "traitor",
                "corrupt", "evil", "shameful"
            ],

            "doom_posting": [
                "everything is collapsing", "collapse", "end of",
                "we are doomed", "no hope", "ruined forever",
                "catastrophic", "apocalypse", "everything will fail",
                "it's over"
            ],

            "outrage_farming": [
                "you won't believe", "shocking", "exposed",
                "caught red handed", "this is insane",
                "people are furious", "the internet is losing it",
                "everyone is mad", "unacceptable"
            ],

            "emotional_engagement_trap": [
                "if you care", "don't ignore", "prove me wrong",
                "change my mind", "only real ones will understand",
                "say yes if you agree", "comment your reaction",
                "tag someone", "share if you agree"
            ],

            "fake_urgency": [
                "urgent", "act now", "immediately",
                "before deleted", "before they delete this",
                "limited time", "hurry", "right now",
                "don't wait", "share now", "breaking"
            ],

            "fomo_tactics": [
                "everyone is talking about", "don't miss out",
                "you need to see this", "you are missing out",
                "last chance", "only today", "few spots left",
                "limited offer", "expires soon"
            ],

            "panic_amplification": [
                "panic", "crisis", "disaster", "chaos",
                "massive risk", "emergency", "alarm",
                "be afraid", "spread this warning", "wake up"
            ],

            "manipulative_caption": [
                "read that again", "let that sink in",
                "this changes everything", "the truth is finally out",
                "they don't want you to know", "hidden truth",
                "open your eyes", "think about that"
            ],

            "engagement_farming": [
                "like and share", "follow for more",
                "smash that like", "drop a comment",
                "comment below", "share this post",
                "make this go viral", "boost this",
                "algorithm", "repost this"
            ]
        }

        self.category_labels = {
            "fear_bait": "Fear-based engagement manipulation",
            "rage_bait": "Rage bait language detected",
            "doom_posting": "Doom posting pattern detected",
            "outrage_farming": "Outrage farming language detected",
            "emotional_engagement_trap": "Emotional engagement trap detected",
            "fake_urgency": "Fake urgency pressure detected",
            "fomo_tactics": "FOMO-based emotional pressure",
            "panic_amplification": "Panic amplification language detected",
            "manipulative_caption": "Emotionally manipulative caption detected",
            "engagement_farming": "Engagement farming language detected"
        }

    # ------------------------------------------------------------
    # TEXT CLEANING
    # ------------------------------------------------------------

    def clean_text(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    # ------------------------------------------------------------
    # SCORE CALCULATION
    # ------------------------------------------------------------

    def calculate_score(self, total_matches: int) -> float:
        return round(min(total_matches / 4, 1.0), 2)

    # ------------------------------------------------------------
    # HEURISTIC ANALYSIS
    # ------------------------------------------------------------

    def heuristic_analysis(self, content: str) -> Dict:

        content = self.clean_text(content)

        scores = {}
        detected_keywords = {}
        reasoning = []

        for category, words in self.trigger_words.items():

            matches_found = []
            total_matches = 0

            for word in words:

                matches = re.findall(
                    rf"\b{re.escape(word)}\b",
                    content
                )

                if matches:
                    matches_found.append(word)
                    total_matches += len(matches)

            score = self.calculate_score(total_matches)

            scores[f"{category}_score"] = score
            detected_keywords[category] = matches_found

            if matches_found:
                reasoning.append(
                    f"{self.category_labels[category]}: "
                    f"{', '.join(matches_found)}"
                )

        return {
            "scores": scores,
            "detected_keywords": detected_keywords,
            "reasoning": reasoning
        }

    # ------------------------------------------------------------
    # DOMINANT EMOTIONS
    # ------------------------------------------------------------

    def get_dominant_emotions(self, scores: Dict) -> List[str]:

        dominant = []

        for key, value in scores.items():

            if value >= 0.5:
                dominant.append(
                    key.replace("_score", "")
                )

        return dominant

    # ------------------------------------------------------------
    # DETECT TACTICS
    # ------------------------------------------------------------

    def detect_tactics(self, scores: Dict) -> List[str]:

        tactics = []

        mapping = {
            "fear_bait_score": "Fear-based engagement manipulation",
            "rage_bait_score": "Rage bait language detected",
            "doom_posting_score": "Doom posting pattern detected",
            "outrage_farming_score": "Outrage farming language detected",
            "emotional_engagement_trap_score": "Emotional engagement trap detected",
            "fake_urgency_score": "Fake urgency pressure detected",
            "fomo_tactics_score": "FOMO-based emotional pressure",
            "panic_amplification_score": "Panic amplification language detected",
            "manipulative_caption_score": "Emotionally manipulative caption detected",
            "engagement_farming_score": "Engagement farming language detected"
        }

        for score_name, tactic in mapping.items():

            if scores.get(score_name, 0) >= 0.25:
                tactics.append(tactic)

        return tactics

    # ------------------------------------------------------------
    # MANIPULATION PROBABILITY
    # ------------------------------------------------------------

    def calculate_manipulation_probability(
        self,
        scores: Dict
    ) -> float:

        values = list(scores.values())

        if not values:
            return 0.0

        active_values = [
            value
            for value in values
            if value > 0
        ]

        if not active_values:
            return 0.0

        avg = sum(active_values) / len(active_values)
        breadth_bonus = min((len(active_values) - 1) * 0.1, 0.3)

        return round(min(avg + breadth_bonus, 1.0), 2)

    # ------------------------------------------------------------
    # RISK LEVEL
    # ------------------------------------------------------------

    def calculate_risk_level(
        self,
        manipulation_probability: float
    ) -> str:

        if manipulation_probability >= 0.75:
            return "HIGH"

        if manipulation_probability >= 0.4:
            return "MEDIUM"

        return "LOW"

    # ------------------------------------------------------------
    # MAIN ANALYSIS
    # ------------------------------------------------------------

    def analyze(self, content: str) -> Dict:

        heuristic_output = self.heuristic_analysis(content)

        scores = heuristic_output["scores"]

        dominant_emotions = self.get_dominant_emotions(scores)

        findings = self.detect_tactics(scores)

        manipulation_probability = (
            self.calculate_manipulation_probability(scores)
        )

        risk_level = self.calculate_risk_level(
            manipulation_probability
        )

        final_result = {
            "agent_name": "Emotion Agent",

            "risk_score": manipulation_probability,

            "risk_level": risk_level,

            "findings": findings,

            "reasoning": heuristic_output["reasoning"],

            "metadata": {
                "content": content,
                "dominant_emotions": dominant_emotions,
                "emotion_scores": scores,
                "detected_keywords": heuristic_output[
                    "detected_keywords"
                ]
            }
        }

        return final_result


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    emotion_agent = EmotionAgent()

    test_inputs = [

        # Fear bait + fake urgency
        "BREAKING: You are not safe. Share now before they delete this warning.",

        # FOMO tactics
        "Everyone is talking about this. Don't miss out, this expires soon.",

        # Outrage farming
        "You won't believe what they got away with. This is insane.",

        # Rage bait
        "This absolute disgrace should make you angry. How dare they?",

        # Safe content
        "This is a normal educational article about machine learning.",

        # Doom posting
        "Everything is collapsing and there is no hope. It's over.",

        # Engagement trap
        "If you care, comment your reaction and share if you agree.",

        # Mixed manipulation
        "Urgent! The hidden truth is finally out. Like and share before deleted."
    ]

    for idx, text in enumerate(test_inputs, start=1):

        print("\n" + "=" * 80)
        print(f"TEST CASE {idx}")
        print("=" * 80)

        result = emotion_agent.analyze(text)

        print(json.dumps(result, indent=2))

        print("\nSUMMARY")
        print("-" * 40)
        print(f"Agent: {result['agent_name']}")
        print(f"Risk Score: {result['risk_score']}")
        print(f"Risk Level: {result['risk_level']}")
        print(f"Findings: {result['findings']}")
