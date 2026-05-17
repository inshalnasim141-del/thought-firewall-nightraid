"""
AGENT 5 — SAFETY ADVISOR
Thought Firewall Agentic AI System

ROLE:
This agent receives analysis results from other agents and generates:
1. Warning level
2. Human-readable social media safety explanation
3. Practical scam-prevention guidance

Author: ChatGPT
Language: Python 3

-------------------------------------------------------
EXPECTED INPUT FROM OTHER AGENTS
-------------------------------------------------------

example_input = {
    "verdict": "SCAM RISK",
    "risk_score": 0.82,
    "findings": [
        "Potential fake giveaway scam",
        "Phishing-style language detected",
        "Fake urgency pressure detected"
    ],
    "reasoning": [
        "The jury detected scam-like social media patterns."
    ]
}

-------------------------------------------------------
OUTPUT FORMAT
-------------------------------------------------------

{
    "agent_name": "Safety Advisor Agent",
    "advice": ["..."]
}

-------------------------------------------------------
"""

import json
from typing import Dict, List


# ---------------------------------------------------
# SAFETY ADVISOR AGENT
# ---------------------------------------------------

class SafetyAdvisorAgent:

    def __init__(self):
        self.high_risk_threshold = 75
        self.medium_risk_threshold = 45

    # ------------------------------------------------
    # MAIN PIPELINE
    # ------------------------------------------------
    def advise(self, jury_result: Dict) -> Dict:

        risk_level = self.generate_warning(jury_result)
        explanation = self.generate_explanation(jury_result, risk_level)
        advice = self.generate_advice(jury_result, risk_level, explanation)

        return {
            "agent_name": "Safety Advisor Agent",
            "advice": advice
        }

    # ------------------------------------------------
    # WARNING GENERATION
    # ------------------------------------------------
    def generate_warning(self, jury_result: Dict) -> str:

        combined_score = self.normalize_score(
            jury_result.get("risk_score", 0)
        )

        if combined_score >= self.high_risk_threshold:
            return "HIGH RISK"

        elif combined_score >= self.medium_risk_threshold:
            return "MEDIUM RISK"

        return "LOW RISK"

    # ------------------------------------------------
    # EXPLANATION GENERATION
    # ------------------------------------------------
    def generate_explanation(
        self,
        jury_result: Dict,
        risk_level: str
    ) -> str:

        findings = jury_result.get("findings", [])
        reasoning = jury_result.get("reasoning", [])
        verdict = jury_result.get("verdict", "UNSPECIFIED")
        patterns = ", ".join(findings) if findings else "none"

        explanation = (
            f"The content has been classified as {risk_level} "
            f"because it shows suspicious social media safety signals. "
            f"Jury verdict: {verdict}. "
            f"Detected patterns: {patterns}."
        )

        if reasoning:
            explanation += f" Key reason: {reasoning[0]}"

        return explanation

    def generate_advice(
        self,
        jury_result: Dict,
        risk_level: str,
        explanation: str
    ) -> List[str]:

        findings = [
            finding.lower()
            for finding in jury_result.get("findings", [])
        ]
        verdict = jury_result.get("verdict", "").upper()
        advice = [explanation]

        if risk_level == "HIGH RISK" or verdict in ("HIGH RISK", "SCAM RISK"):
            advice.append(
                "Do not click, pay, message, or share until the post is verified through an official source."
            )

        if risk_level == "MEDIUM RISK" or verdict in ("MISLEADING", "MANIPULATIVE"):
            advice.append(
                "Pause before reacting, and check the account, source link, and original post."
            )

        if any("link" in finding or "phishing" in finding for finding in findings):
            advice.append(
                "Avoid clicking unknown links."
            )
            advice.append(
                "Do not share OTPs, passwords, payment details, or recovery codes from posts or DMs."
            )

        if any("giveaway" in finding or "prize" in finding for finding in findings):
            advice.append(
                "Verify giveaway claims through official accounts before responding."
            )
            advice.append(
                "Never pay shipping, tax, or verification fees to claim a social media prize."
            )

        if any(
            "investment" in finding
            or "crypto" in finding
            or "financial" in finding
            or "income" in finding
            for finding in findings
        ):
            advice.append(
                "Avoid sending payments, crypto, or wallet details to unverified profiles."
            )
            advice.append(
                "Treat guaranteed returns or fast-income claims as scam signals."
            )

        if any(
            "celebrity" in finding
            or "impersonation" in finding
            or "authority" in finding
            or "influencer" in finding
            for finding in findings
        ):
            advice.append(
                "Check the username, verification status, account history, and official website before trusting endorsements."
            )

        if any("urgency" in finding or "viral pressure" in finding for finding in findings):
            advice.append(
                "Slow down when a post pressures you to act, repost, or claim something immediately."
            )

        if any("fear" in finding or "panic" in finding for finding in findings):
            advice.append(
                "Avoid making decisions while emotionally activated by fear or panic language."
            )

        if any(
            "misinformation" in finding
            or "health" in finding
            or "viral" in finding
            or "misleading" in finding
            for finding in findings
        ):
            advice.append(
                "Cross-check health, news, or viral claims with reliable primary sources before sharing."
            )

        if any(
            "context" in finding
            or "framing" in finding
            or "caption" in finding
            or "screenshot" in finding
            for finding in findings
        ):
            advice.append(
                "Look for the original post, full video, timestamp, and uncropped screenshots."
            )

        if any(
            "engagement" in finding
            or "comment" in finding
            or "share" in finding
            or "fomo" in finding
            for finding in findings
        ):
            advice.append(
                "Avoid boosting suspicious posts with likes, comments, tags, or reposts."
            )

        if len(advice) == 1:
            advice.append(
                "Content appears relatively safe, but verify the account and source before acting on it."
            )

        return advice

    def normalize_score(self, score: float) -> float:
        """Return risk score on a 0-100 scale."""
        if score <= 1:
            return score * 100

        return score

    # ------------------------------------------------
    # NEUTRAL REFRAMING
    # ------------------------------------------------
    def neutral_reframing(self, text: str) -> str:

        replacements = {
            "Act NOW": "Consider evaluating the situation carefully",
            "too late": "before making a decision",
            "They are hiding the truth": (
                "Some claims may not yet be verified"
            ),
            "SHOCKING": "notable",
            "Everyone knows": "Some people believe",
            "You must": "You may want to",
            "Only today": "currently available",
            "Click this link": "Check the official source",
            "DM to claim": "Verify through the official account",
            "Guaranteed returns": "Claimed returns",
            "Send BTC": "Do not send payment without verification"
        }

        reframed = text

        for old, new in replacements.items():
            reframed = reframed.replace(old, new)

        return reframed


# ---------------------------------------------------
# DEMO / TEST
# ---------------------------------------------------

if __name__ == "__main__":

    sample = {
        "verdict": "SCAM RISK",
        "risk_score": 0.82,
        "findings": [
            "Potential fake giveaway scam",
            "Phishing-style language detected",
            "Fake urgency pressure detected",
            "Potential fake celebrity endorsement"
        ],
        "reasoning": [
            "The jury detected scam-like social media patterns."
        ]
    }

    agent = SafetyAdvisorAgent()

    result = agent.advise(sample)

    print("\n========== SAFETY ADVISOR OUTPUT ==========\n")

    print(json.dumps(result, indent=2))
