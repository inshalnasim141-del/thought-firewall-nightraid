from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Optional
import json
import sys
import os

# Ensure lib dir is on path
sys.path.insert(0, os.path.dirname(__file__))

from context_agent import ContextAgent
from emotional_agent import EmotionAgent
from fact_agent import FactAgent
from jury_agent import JuryAgent
from safety_advisor import SafetyAdvisorAgent


class OrchestratorAgent:
    def __init__(self, fact_agent=None):
        self.emotion_agent = EmotionAgent()
        self.context_agent = ContextAgent()
        self.fact_agent = fact_agent or FactAgent()
        self.jury_agent = JuryAgent()
        self.safety_advisor_agent = SafetyAdvisorAgent()

    def run_agents(self, content: str) -> Dict:
        with ThreadPoolExecutor() as executor:
            futures = {
                "emotion_agent": executor.submit(self.emotion_agent.analyze, content),
                "context_agent": executor.submit(self.context_agent.analyze, content),
                "fact_agent": executor.submit(self.fact_agent.analyze, content),
            }
            return {name: future.result() for name, future in futures.items()}

    def analyze(self, content: str) -> Dict:
        agent_results = self.run_agents(content)
        jury_result = self.jury_agent.evaluate(agent_results)
        safety_result = self.safety_advisor_agent.advise(jury_result)
        return {
            "input": content,
            "platform_focus": "social media manipulation, viral misinformation, scam detection, and engagement manipulation",
            "agent_results": agent_results,
            "jury_result": jury_result,
            "safety_advisor": safety_result,
            "final_verdict": {
                "status": jury_result["verdict"],
                "risk_score": jury_result["risk_score"]
            }
        }
