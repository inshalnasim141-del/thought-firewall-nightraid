import json
import re
from typing import Dict, List


class FactAgent:
    """
    Lightweight Fact Agent for Thought Firewall.

    Uses simple keyword heuristics to flag common social media
    misinformation and scam patterns.
    Fully offline and hackathon-friendly.
    """

    def __init__(self):

        self.patterns = {
            "fake_giveaways": [
                "free giveaway",
                "cash giveaway",
                "dm to claim",
                "comment to win",
                "winner selected",
                "claim your prize",
                "limited giveaway",
                "send shipping fee",
                "verify to claim",
                "congratulations you won"
            ],

            "crypto_scams": [
                "crypto giveaway",
                "double your crypto",
                "send bitcoin",
                "send btc",
                "wallet address",
                "airdrop",
                "presale token",
                "new coin launch",
                "guaranteed crypto",
                "risk-free crypto"
            ],

            "fake_investment_promises": [
                "guaranteed returns",
                "risk free investment",
                "double your money",
                "passive income guaranteed",
                "profit guaranteed",
                "limited investment slot",
                "invest now",
                "financial freedom",
                "no risk",
                "daily payout"
            ],

            "phishing_language": [
                "verify your account",
                "account suspended",
                "click this link",
                "login now",
                "confirm your identity",
                "security alert",
                "password expires",
                "update payment",
                "claim link",
                "urgent verification"
            ],

            "fake_celebrity_endorsements": [
                "celebrity approved",
                "endorsed by",
                "as seen on",
                "elon musk giveaway",
                "mrbeast giveaway",
                "celebrity secret",
                "famous investor",
                "influencer revealed",
                "official celebrity",
                "verified celebrity"
            ],

            "fake_health_trends": [
                "miracle cure",
                "secret cure",
                "detox toxins",
                "doctors hate this",
                "natural cure",
                "lose weight overnight",
                "flat belly hack",
                "cures cancer",
                "boost immunity instantly",
                "clinically proven hack"
            ],

            "viral_misinformation_hooks": [
                "they don't want you to know",
                "hidden truth",
                "share before deleted",
                "mainstream media won't tell you",
                "wake up",
                "exposed",
                "leaked proof",
                "this changes everything",
                "suppressed research",
                "truth revealed"
            ],

            "unrealistic_income_promises": [
                "make money fast",
                "earn from home",
                "make $",
                "six figures",
                "become rich",
                "quit your job",
                "income secret",
                "get paid daily",
                "easy money",
                "work 10 minutes"
            ],

            "scam_promotion_patterns": [
                "limited spots",
                "act now",
                "dm me",
                "telegram group",
                "whatsapp me",
                "no experience needed",
                "only today",
                "exclusive offer",
                "private opportunity",
                "don't miss out"
            ]
        }

        self.labels = {
            "fake_giveaways": "Potential fake giveaway scam",
            "crypto_scams": "Suspicious crypto promotion",
            "fake_investment_promises": "Unrealistic financial promise detected",
            "phishing_language": "Phishing-style language detected",
            "fake_celebrity_endorsements": "Potential fake celebrity endorsement",
            "fake_health_trends": "Suspicious viral health claim",
            "viral_misinformation_hooks": "Viral misinformation hook detected",
            "unrealistic_income_promises": "Unrealistic income promise detected",
            "scam_promotion_patterns": "Scam promotion pattern detected"
        }

    # ------------------------------------------------------------
    # TEXT CLEANING
    # ------------------------------------------------------------

    def clean_text(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    # ------------------------------------------------------------
    # HEURISTIC ANALYSIS
    # ------------------------------------------------------------

    def detect_patterns(self, content: str) -> Dict:

        content = self.clean_text(content)
        findings = []
        reasoning = []
        total_matches = 0

        for category, keywords in self.patterns.items():
            matches = [
                keyword
                for keyword in keywords
                if re.search(rf"\b{re.escape(keyword)}\b", content)
            ]

            if matches:
                findings.append(self.labels[category])
                reasoning.append(
                    f"{self.labels[category]}: "
                    f"{', '.join(matches)}"
                )
                total_matches += len(matches)

        return {
            "findings": findings,
            "reasoning": reasoning,
            "total_matches": total_matches
        }

    # ------------------------------------------------------------
    # SCORE + RISK
    # ------------------------------------------------------------

    def calculate_risk_score(self, total_matches: int) -> float:
        return round(min(total_matches / 4, 1.0), 2)

    def calculate_risk_level(self, risk_score: float) -> str:

        if risk_score >= 0.75:
            return "HIGH"

        if risk_score >= 0.4:
            return "MEDIUM"

        return "LOW"

    # ------------------------------------------------------------
    # MAIN ANALYSIS
    # ------------------------------------------------------------

    def analyze(self, content: str) -> Dict:

        heuristic_output = self.detect_patterns(content)
        risk_score = self.calculate_risk_score(
            heuristic_output["total_matches"]
        )
        risk_level = self.calculate_risk_level(risk_score)

        findings = heuristic_output["findings"]
        reasoning = heuristic_output["reasoning"]

        if not findings:
            findings = ["No obvious social media scam or misinformation pattern detected"]
            reasoning = [
                "No giveaway, crypto, phishing, fake endorsement, health trend, or income-scam keywords matched"
            ]

        return {
            "agent_name": "Fact Agent",
            "risk_score": risk_score,
            "risk_level": risk_level,
            "findings": findings,
            "reasoning": reasoning
        }


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    fact_agent = FactAgent()

    test_inputs = [
        "MrBeast giveaway! DM to claim your prize and send shipping fee.",
        "Send BTC to this wallet address and double your crypto instantly.",
        "Guaranteed returns with no risk. Invest now for daily payout.",
        "Doctors hate this miracle cure that boosts immunity instantly.",
        "Make $500 daily from home, no experience needed. DM me.",
        "This is a normal educational article about weather patterns."
    ]

    for idx, text in enumerate(test_inputs, start=1):
        print("\n" + "=" * 80)
        print(f"TEST CASE {idx}")
        print("=" * 80)
        print(json.dumps(fact_agent.analyze(text), indent=2))
