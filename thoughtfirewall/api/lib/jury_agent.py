"""
Jury Agent - Social Media Verdict Engine
---------------------------------------
Central reasoning engine for the Thought Firewall system.

Features:
- Aggregates specialist agent outputs
- Resolves inter-agent conflicts
- Calculates weighted risk scores
- Detects social media manipulation, misinformation, and scam tactics
- Produces explainable verdicts
- Handles uncertainty/confidence
- Generates advisory guidance
- Reframes manipulative social media content

Hackathon Ready Architecture
"""

from typing import Dict, List, Any
import json
import statistics


# ============================================================
# JURY AGENT
# ============================================================

class JuryAgent:

    def __init__(self):

        # Weighted trust system
        self.agent_weights = {
            "emotion_agent": 0.35,
            "fact_agent": 0.40,
            "context_agent": 0.25
        }

        # Known social media manipulation and scam patterns
        self.manipulation_keywords = {
            "fear-based engagement manipulation": [
                "fear",
                "panic",
                "collapse",
                "danger",
                "threat",
                "fear-based",
                "doom posting"
            ],

            "fake urgency or viral pressure": [
                "now",
                "immediately",
                "before deleted",
                "before they delete",
                "act fast",
                "fake urgency",
                "viral urgency"
            ],

            "engagement manipulation": [
                "engagement",
                "like and share",
                "comment below",
                "tag someone",
                "repost",
                "fomo",
                "outrage farming"
            ],

            "fake authority signal": [
                "experts say",
                "official sources",
                "celebrity endorsement",
                "fake authority",
                "verified insider",
                "influencer"
            ],

            "scam promotion indicator": [
                "giveaway",
                "crypto",
                "investment",
                "phishing",
                "guaranteed returns",
                "income promise",
                "claim your prize"
            ],

            "missing social context": [
                "missing supporting context",
                "misleading caption",
                "clickbait",
                "cropped",
                "screenshot",
                "selective evidence"
            ]
        }

    # ============================================================
    # MAIN ENTRY POINT
    # ============================================================

    def evaluate(
        self,
        agent_outputs: Dict[str, Dict]
    ) -> Dict:

        manipulation_risk = self.compute_manipulation_risk(agent_outputs)

        misinformation_risk = self.compute_misinformation_risk(agent_outputs)

        emotional_pressure = self.compute_emotional_pressure(agent_outputs)

        risk_score = self.compute_overall_risk_score(
            manipulation_risk,
            misinformation_risk,
            emotional_pressure
        )

        techniques = self.detect_techniques(agent_outputs)

        reasoning_trace = self.build_reasoning_trace(agent_outputs)

        overall_verdict, severity = self.generate_verdict(
            manipulation_risk,
            misinformation_risk,
            emotional_pressure
        )

        explanation = self.generate_explanation(
            manipulation_risk,
            misinformation_risk,
            emotional_pressure,
            techniques,
            agent_outputs
        )

        findings = self.collect_findings(agent_outputs)

        reasoning = self.collect_reasoning(agent_outputs)
        reasoning.extend(reasoning_trace)
        reasoning.append(explanation)
        reasoning.append(
            f"Verdict severity: {severity}"
        )

        if techniques:
            findings.extend(techniques)

        return {
            "agent_name": "Jury Agent",
            "verdict": overall_verdict,
            "risk_score": round(risk_score / 100, 2),
            "findings": findings,
            "reasoning": reasoning
        }

    # ============================================================
    # RISK CALCULATIONS
    # ============================================================

    def compute_manipulation_risk(
        self,
        outputs: Dict[str, Dict]
    ) -> float:

        score = 0.0

        for name, opinion in outputs.items():
            weight = self.agent_weights.get(name, 0.1)

            score += self.get_risk_score(opinion) * weight

        return min(score, 100)

    def compute_misinformation_risk(
        self,
        outputs: Dict[str, Dict]
    ) -> float:

        fact_agent = outputs.get("fact_agent")

        if not fact_agent:
            return 50

        return self.get_risk_score(fact_agent)

    def compute_emotional_pressure(
        self,
        outputs: Dict[str, Dict]
    ) -> float:

        emotion_agent = outputs.get("emotion_agent")

        if not emotion_agent:
            return 0

        return self.get_risk_score(emotion_agent)

    def compute_trustworthiness(
        self,
        outputs: Dict[str, Dict]
    ) -> float:

        avg_risk = statistics.mean(
            [self.get_risk_score(o) for o in outputs.values()]
        )

        return max(0, 100 - avg_risk)

    def compute_confidence(
        self,
        outputs: Dict[str, Dict]
    ) -> float:

        return statistics.mean(
            [o.get("confidence", self.get_risk_score(o)) for o in outputs.values()]
        )

    # ============================================================
    # DETECT MANIPULATION TECHNIQUES
    # ============================================================

    def detect_techniques(
        self,
        outputs: Dict[str, Dict]
    ) -> List[str]:

        detected = []

        content_parts = []

        for output in outputs.values():
            for field in ("findings", "reasoning"):
                for item in output.get(field, []):
                    item_lower = item.lower()

                    if (
                        "no obvious" in item_lower
                        or "no giveaway" in item_lower
                        or "keywords matched" in item_lower
                    ):
                        continue

                    content_parts.append(item)

        content_lower = " ".join(content_parts).lower()

        for technique, keywords in self.manipulation_keywords.items():

            for word in keywords:

                if word in content_lower:
                    detected.append(technique)
                    break

        emotion = outputs.get("emotion_agent")

        if emotion and self.get_risk_score(emotion) > 80:
            detected.append("high emotional engagement pressure")

        return list(set(detected))

    # ============================================================
    # BUILD REASONING TRACE
    # ============================================================

    def build_reasoning_trace(
        self,
        outputs: Dict[str, Dict]
    ) -> List[str]:

        trace = []

        for name, opinion in outputs.items():

            entry = (
                f"[{name.upper()}] "
                f"Risk={self.get_risk_score(opinion):.1f} | "
                f"Social Signals={', '.join(opinion.get('findings', []))}"
            )

            trace.append(entry)

        return trace

    # ============================================================
    # AGENT CONSENSUS
    # ============================================================

    def compute_consensus(
        self,
        outputs: Dict[str, Dict]
    ) -> Dict[str, Any]:

        flagged = 0

        for opinion in outputs.values():
            if self.get_risk_score(opinion) > 60:
                flagged += 1

        total = len(outputs)

        return {
            "flagged_agents": flagged,
            "total_agents": total,
            "consensus_ratio": round(flagged / total, 2)
        }

    # ============================================================
    # VERDICT GENERATION
    # ============================================================

    def generate_verdict(
        self,
        manipulation_risk: float,
        misinformation_risk: float,
        emotional_pressure: float
    ):

        overall = (
            manipulation_risk * 0.5 +
            misinformation_risk * 0.3 +
            emotional_pressure * 0.2
        )

        if overall >= 80:
            return "HIGH RISK", "HIGH"

        elif misinformation_risk >= 70:
            return "SCAM RISK", "HIGH"

        elif overall >= 60 or emotional_pressure >= 70:
            return "MANIPULATIVE", "MEDIUM"

        elif overall >= 25:
            return "MISLEADING", "MEDIUM"

        else:
            return "SAFE", "LOW"

    def compute_overall_risk_score(
        self,
        manipulation_risk: float,
        misinformation_risk: float,
        emotional_pressure: float
    ) -> float:

        return (
            manipulation_risk * 0.5 +
            misinformation_risk * 0.3 +
            emotional_pressure * 0.2
        )

    # ============================================================
    # EXPLANATION ENGINE
    # ============================================================

    def generate_explanation(
        self,
        manipulation_risk: float,
        misinformation_risk: float,
        emotional_pressure: float,
        techniques: List[str],
        outputs: Dict[str, Dict]
    ) -> str:

        explanation = []

        explanation.append(
            f"The analyzed content shows "
            f"{manipulation_risk:.1f}% weighted social media manipulation risk."
        )

        if emotional_pressure > 70:
            explanation.append(
                "Strong emotional engagement manipulation was detected."
            )

        if misinformation_risk > 60:
            explanation.append(
                "Scam or misinformation indicators were detected by the fact agent."
            )

        if techniques:
            explanation.append(
                "Detected social media manipulation signals include: "
                + ", ".join(techniques)
            )

        explanation.append(
            "The final verdict was produced through "
            "weighted multi-agent social content consensus."
        )

        return " ".join(explanation)

    def get_risk_score(self, output: Dict) -> float:
        """Return risk score on the 0-100 scale used by jury logic."""
        score = output.get("risk_score", 0)

        if score <= 1:
            return score * 100

        return score

    def collect_findings(self, outputs: Dict[str, Dict]) -> List[str]:
        findings = []

        for output in outputs.values():
            findings.extend(output.get("findings", []))

        return findings

    def collect_reasoning(self, outputs: Dict[str, Dict]) -> List[str]:
        reasoning = []

        for output in outputs.values():
            reasoning.extend(output.get("reasoning", []))

        return reasoning

    # ============================================================
    # USER ADVISORY
    # ============================================================

    def generate_advisory(
        self,
        manipulation_risk: float,
        misinformation_risk: float
    ) -> str:

        if manipulation_risk > 75:

            return (
                "Exercise caution before sharing this content. "
                "The system detected viral manipulation, engagement pressure, "
                "or scam-like social media framing."
            )

        elif misinformation_risk > 70:

            return (
                "Cross-check the post, account, links, and claims before "
                "clicking, paying, sharing, or messaging."
            )

        return (
            "Content appears relatively safe, though independent source "
            "verification is still recommended."
        )

    # ============================================================
    # CONTENT REFRAMING
    # ============================================================

    def reframe_content(self, content: str) -> str:

        replacements = {
            "You won't believe": "The post claims",
            "SHOCKING": "notable",
            "panic now": "review the claim calmly",
            "before it's too late": "after checking the source",
            "guaranteed returns": "claimed returns",
            "claim your prize": "verify the promotion"
        }

        reframed = content

        for old, new in replacements.items():
            reframed = reframed.replace(old, new)

        return reframed

    # ============================================================
    # EXPORT AS JSON
    # ============================================================

    def export_json(self, verdict: Dict):

        return json.dumps(
            verdict,
            indent=2
        )


# ============================================================
# DEMO USAGE
# ============================================================

if __name__ == "__main__":

    # Simulated specialist agent outputs
    outputs = {

        "emotion_agent": {
            "agent_name": "Emotion Agent",
            "risk_score": 0.92,
            "findings": [
                "Fear-based engagement manipulation",
                "Outrage farming language detected"
            ],
            "reasoning": [
                "High emotional engagement pressure detected."
            ]
        },

        "fact_agent": {
            "agent_name": "Fact Agent",
            "risk_score": 0.88,
            "findings": [
                "Suspicious crypto promotion",
                "Unrealistic financial promise detected"
            ],
            "reasoning": [
                "Scam-like financial and crypto promotion language detected."
            ]
        },

        "context_agent": {
            "agent_name": "Context Agent",
            "risk_score": 0.70,
            "findings": [
                "Potential clickbait framing",
                "Missing supporting context"
            ],
            "reasoning": [
                "Suspicious viral narrative structure observed."
            ]
        }
    }

    # Create Jury Agent
    jury = JuryAgent()

    # Run evaluation
    verdict = jury.evaluate(outputs)

    # Print result
    print("\n")
    print("=" * 60)
    print("THOUGHT FIREWALL - JURY VERDICT")
    print("=" * 60)

    print(json.dumps(verdict, indent=2))
