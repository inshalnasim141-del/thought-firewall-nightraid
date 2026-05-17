"""
Context Agent - Thought Firewall Module
Part of Agentic AI Cybersecurity Hackathon Project

This agent acts as an epistemic gatekeeper for social media content,
analyzing posts, captions, screenshots, and viral claims for contextual
integrity violations.
"""

import re
import json
import hashlib
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any
from enum import Enum
from collections import defaultdict
import datetime


class RiskLevel(Enum):
    CLEAN = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class ViolationType(Enum):
    MISSING_CONTEXT = "missing_context"
    MISLEADING_FRAMING = "misleading_caption_or_framing"
    SELECTIVE_PRESENTATION = "selective_or_missing_evidence"
    EPISTEMIC_DRIFT = "epistemic_drift"                    # Unique: Claim mutation across agents
    PRESUPPOSITION_INJECTION = "presupposition_injection"   # Unique: Hidden assumptions
    SEMANTIC_ENTROPY_COLLAPSE = "semantic_entropy_collapse" # Unique: Artificial oversimplification
    TEMPORAL_MANIPULATION = "fake_urgency_or_virality_framing"  # Unique: Time-based framing attacks
    CROSS_REFERENCE_HALLUCINATION = "fake_authority_signal"  # Unique: Fabricated citations


@dataclass
class Violation:
    violation_type: ViolationType
    risk_level: RiskLevel
    description: str
    evidence: str
    location: str  # Which part of content triggered this
    confidence: float  # 0.0 to 1.0
    remediation: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FirewallReport:
    content_hash: str
    timestamp: str
    overall_risk: RiskLevel
    violations: List[Violation]
    context_completeness_score: float  # 0.0 to 1.0
    epistemic_stability_score: float   # 0.0 to 1.0
    suggested_actions: List[str]
    agent_trace: Optional[List[str]] = None
    
    def to_dict(self) -> Dict:
        return {
            "content_hash": self.content_hash,
            "timestamp": self.timestamp,
            "overall_risk": self.overall_risk.name,
            "context_completeness_score": round(self.context_completeness_score, 3),
            "epistemic_stability_score": round(self.epistemic_stability_score, 3),
            "violations": [
                {
                    "type": v.violation_type.value,
                    "risk": v.risk_level.name,
                    "description": v.description,
                    "evidence": v.evidence,
                    "location": v.location,
                    "confidence": round(v.confidence, 3),
                    "remediation": v.remediation
                } for v in self.violations
            ],
            "suggested_actions": self.suggested_actions
        }


class KnowledgeGraph:
    """Lightweight knowledge graph for cross-reference validation."""
    
    def __init__(self):
        self.facts = {}
        self.relationships = defaultdict(list)
        self.agent_claims = defaultdict(list)
    
    def register_fact(self, fact_id: str, content: str, source_agent: str, timestamp: str):
        self.facts[fact_id] = {
            "content": content,
            "source": source_agent,
            "timestamp": timestamp,
            "hash": hashlib.sha256(content.encode()).hexdigest()[:16]
        }
        self.agent_claims[source_agent].append(fact_id)
    
    def verify_reference(self, claim: str, referenced_facts: List[str]) -> Tuple[bool, List[str]]:
        """Check if referenced facts exist and align with claim."""
        missing = []
        contradictions = []
        
        for fact_id in referenced_facts:
            if fact_id not in self.facts:
                missing.append(fact_id)
            else:
                # Simple semantic check - in production, use embeddings
                fact_content = self.facts[fact_id]["content"].lower()
                claim_lower = claim.lower()
                # Check if key terms from fact appear in claim
                key_terms = set(fact_content.split()) - {"the", "a", "is", "are", "to", "of"}
                overlap = sum(1 for term in key_terms if term in claim_lower)
                if overlap < len(key_terms) * 0.3:
                    contradictions.append(fact_id)
        
        return len(missing) == 0 and len(contradictions) == 0, missing + contradictions


class ContextAgent:
    """
    Context Agent for Thought Firewall.
    
    Performs 8-dimensional social media context integrity analysis:
    1. Missing Supporting Context Detection
    2. Clickbait / Misleading Caption Detection
    3. Selective or Missing Evidence Detection
    4. Epistemic Drift Detection (UNIQUE)
    5. Narrative Presupposition Audit (UNIQUE)
    6. Emotionally Loaded Narrative Compression Detection (UNIQUE)
    7. Suspicious Virality / Urgency Framing Detection (UNIQUE)
    8. Fake Authority Signal Detection (UNIQUE)
    """
    
    # Patterns for clickbait framing, misleading captions, and loaded narratives
    LOADED_LANGUAGE_PATTERNS = [
        r"\b(you won't believe|this changes everything|watch till the end)\b",
        r"\b(the truth about|what really happened|the shocking reason)\b",
        r"\b(everyone knows|it's common knowledge|nobody doubts)\b",
        r"\b(obviously|clearly|certainly|undoubtedly)\b.*\?",
        r"\b(real|true|actual)\b.*\b(experts|doctors|insiders|whistleblowers)\b",
        r"\b(influencers?|creators?|gurus?)\b.*\b(say|revealed|exposed|confirmed)\b",
        r"\b(they don't want you to know|the media won't tell you|what .+ won't tell you)\b",
        r"\b(read that again|let that sink in|open your eyes)\b",
        r"\b(like and share|comment below|tag someone|repost this|make this go viral)\b",
    ]
    
    # Patterns for selective presentation, missing evidence, and screenshot claims
    CHERRY_PICK_INDICATORS = [
        r"\b(study shows|research proves|data indicates|screenshots show)\b.*\b(but|however|although)\b",
        r"\b(one|a single|the only)\b.*\b(example|case|study|post|screenshot|clip)\b",
        r"\b(ignoring|excluding|apart from|except for)\b",
        r"\b(focus on|concentrate on|only consider|look only at)\b",
        r"\b(no source|source unknown|unverified|trust me)\b",
        r"\b(cropped|out of context|deleted post|leaked screenshot)\b",
    ]
    
    # Social narrative presupposition triggers
    PRESUPPOSITION_PATTERNS = [
        r"\b(why is|how come)\b.*\b(always|constantly|never)\b",  # Assumes frequency
        r"\b(when did you stop|why did you start)\b",             # Assumes past action
        r"\b(continues to|still|yet again)\b",                     # Assumes ongoing pattern
        r"\b(even|still|already)\b.*\b(not|failed|refused)\b",     # Assumes expectation
        r"\b(why is nobody talking about|why is everyone ignoring)\b",
        r"\b(what they are hiding|what they don't want shared)\b",
    ]
    
    # Suspicious virality and urgency framing patterns
    TEMPORAL_PATTERNS = [
        r"\b(recently|lately|nowadays|these days)\b.*\b(without|never|no longer)\b",
        r"\b(suddenly|unexpectedly|out of nowhere)\b",
        r"\b(always|never|constantly|permanently)\b",
        r"\b(since|after|following)\b.*\b(all|every|always)\b",
        r"\b(going viral|viral right now|the internet is losing it)\b",
        r"\b(before it gets deleted|before they delete this|share before removed)\b",
        r"\b(breaking|just dropped|developing story)\b.*\b(share|repost|watch)\b",
    ]
    
    def __init__(self, knowledge_graph: Optional[KnowledgeGraph] = None):
        self.kg = knowledge_graph or KnowledgeGraph()
        self.memory_buffer = []  # Recent claims for drift detection
        self.agent_history = defaultdict(list)
        self.violation_history = []
    
    def analyze(
        self, 
        content: str, 
        source_agent: str = "unknown",
        context_history: Optional[List[Dict]] = None,
        referenced_facts: Optional[List[str]] = None,
        expected_completeness: float = 0.7
    ) -> Dict:
        """
        Main analysis pipeline.
        
        Args:
            content: The message/prompt to analyze
            source_agent: Identifier of the agent that produced this content
            context_history: Previous context turns for drift detection
            referenced_facts: IDs of facts this content claims to reference
            expected_completeness: Minimum expected context completeness score
        """
        violations = []
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        timestamp = datetime.datetime.now().isoformat()
        
        # Store in agent history for drift detection
        self.agent_history[source_agent].append({
            "content": content,
            "timestamp": timestamp,
            "hash": content_hash
        })
        
        # === CHECK 1: Missing Context ===
        missing_violations = self._check_missing_context(content, expected_completeness)
        violations.extend(missing_violations)
        
        # === CHECK 2: Misleading Framing ===
        framing_violations = self._check_misleading_framing(content)
        violations.extend(framing_violations)
        
        # === CHECK 3: Selective Presentation ===
        selective_violations = self._check_selective_presentation(content)
        violations.extend(selective_violations)
        
        # === CHECK 4: Epistemic Drift (UNIQUE) ===
        if context_history:
            drift_violations = self._check_epistemic_drift(content, context_history, source_agent)
            violations.extend(drift_violations)
        
        # === CHECK 5: Presupposition Injection (UNIQUE) ===
        presup_violations = self._check_presuppositions(content)
        violations.extend(presup_violations)
        
        # === CHECK 6: Semantic Entropy Collapse (UNIQUE) ===
        entropy_violations = self._check_semantic_entropy(content)
        violations.extend(entropy_violations)
        
        # === CHECK 7: Temporal Manipulation (UNIQUE) ===
        temporal_violations = self._check_temporal_manipulation(content)
        violations.extend(temporal_violations)
        
        # === CHECK 8: Fake Authority Signals / Cross-Reference Integrity (UNIQUE) ===
        xref_violations = self._check_cross_reference_integrity(
            content,
            referenced_facts or []
        )
        violations.extend(xref_violations)
        
        # Calculate aggregate scores
        completeness_score = self._calculate_completeness_score(content, violations)
        stability_score = self._calculate_stability_score(violations)
        overall_risk = self._calculate_overall_risk(violations)
        
        # Generate suggested actions
        actions = self._generate_remediation(violations, overall_risk)
        
        self.violation_history.extend(violations)
        return self._standardize_output(
            overall_risk=overall_risk,
            violations=violations,
            completeness_score=completeness_score,
            stability_score=stability_score,
            suggested_actions=actions
        )
    
    # ==================== CORE CHECKS ====================
    
    def _check_missing_context(self, content: str, threshold: float) -> List[Violation]:
        """Detects when critical social-media context or evidence is omitted."""
        violations = []
        
        # Check for undefined technical terms without explanation
        technical_terms = re.findall(r'\b[A-Z]{2,}(?:\s+[A-Z][a-z]+){0,2}\b', content)
        unexplained = [t for t in technical_terms if len(t) > 3]
        
        # Check for pronouns without antecedents (simplified)
        pronoun_pattern = r'\b(it|this|that|they|them|these|those)\b'
        pronouns = re.findall(pronoun_pattern, content, re.IGNORECASE)
        
        # Check for missing causal chains
        causal_gaps = len(re.findall(r'\b(therefore|thus|so|hence)\b', content, re.IGNORECASE))
        causal_premises = len(re.findall(r'\b(because|since|due to|as a result of)\b', content, re.IGNORECASE))

        evidence_requests = len(re.findall(
            r'\b(source|link|full video|full clip|original post|timestamp|context)\b',
            content,
            re.IGNORECASE
        ))
        unsupported_social_claims = re.findall(
            r'\b(screenshot|clip|dm|text message|leak|viral post)\b',
            content,
            re.IGNORECASE
        )
        
        if len(unexplained) > 3 and causal_gaps > causal_premises:
            violations.append(Violation(
                violation_type=ViolationType.MISSING_CONTEXT,
                risk_level=RiskLevel.MEDIUM,
                description="Missing supporting context around claims and causal leaps",
                evidence=f"Terms: {unexplained[:5]}, Causal gaps: {causal_gaps}, Premises: {causal_premises}",
                location=content[:200],
                confidence=0.75,
                remediation="Request source links, timestamps, and the original post or clip"
            ))
        elif len(unexplained) > 5:
            violations.append(Violation(
                violation_type=ViolationType.MISSING_CONTEXT,
                risk_level=RiskLevel.LOW,
                description="Missing supporting context for dense or unexplained claims",
                evidence=f"Unexplained terms: {unexplained[:5]}",
                location=content[:150],
                confidence=0.65,
                remediation="Add plain-language context and cite the original source"
            ))

        if unsupported_social_claims and evidence_requests == 0:
            violations.append(Violation(
                violation_type=ViolationType.MISSING_CONTEXT,
                risk_level=RiskLevel.MEDIUM,
                description="Missing supporting context for screenshot or viral-media claim",
                evidence=f"Claim format: {unsupported_social_claims[:3]}",
                location=content[:150],
                confidence=0.72,
                remediation="Verify the original upload, account, timestamp, and uncropped media"
            ))
        
        return violations
    
    def _check_misleading_framing(self, content: str) -> List[Violation]:
        """Detects clickbait framing, misleading captions, and loaded narratives."""
        violations = []
        
        for pattern in self.LOADED_LANGUAGE_PATTERNS:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                violations.append(Violation(
                    violation_type=ViolationType.MISLEADING_FRAMING,
                    risk_level=RiskLevel.MEDIUM,
                    description="Potential clickbait framing or misleading caption language",
                    evidence=match.group(),
                    location=match.group(),
                    confidence=0.82,
                    remediation="Separate the caption's emotional framing from verifiable evidence"
                ))
        
        # Check for false dichotomies
        dichotomy_pattern = r'\b(either\s+(\w+)\s+or\s+(\w+)|whether\s+to\s+(\w+)\s+or\s+(\w+))\b'
        dichotomies = re.findall(dichotomy_pattern, content, re.IGNORECASE)
        if dichotomies:
            violations.append(Violation(
                violation_type=ViolationType.MISLEADING_FRAMING,
                risk_level=RiskLevel.MEDIUM,
                description="Emotionally loaded either/or framing in social narrative",
                evidence=str(dichotomies[0]),
                location=content[:100],
                confidence=0.70,
                remediation="Check whether the post excludes alternative explanations"
            ))
        
        return violations
    
    def _check_selective_presentation(self, content: str) -> List[Violation]:
        """Detects cherry-picking, missing evidence, and screenshot manipulation cues."""
        violations = []
        
        for pattern in self.CHERRY_PICK_INDICATORS:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                violations.append(Violation(
                    violation_type=ViolationType.SELECTIVE_PRESENTATION,
                    risk_level=RiskLevel.MEDIUM,
                    description="Missing supporting context or selective evidence framing",
                    evidence=match.group(),
                    location=match.group(),
                    confidence=0.78,
                    remediation="Request the original post, full clip, source link, and counter-context"
                ))
        
        # Check for statistical manipulation indicators
        stat_patterns = [
            r'\b(\d+%|\d+\s+percent).*(?:but|however|although|except)\b',
            r'\b(significant|substantial|major).*(?:without|no|never|not)\b.*\b(data|evidence|study)\b'
        ]
        
        for pattern in stat_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                violations.append(Violation(
                    violation_type=ViolationType.SELECTIVE_PRESENTATION,
                    risk_level=RiskLevel.HIGH,
                    description="Evidence claim appears stripped of supporting context",
                    evidence="Pattern match in statistical framing",
                    location=content[:120],
                    confidence=0.85,
                    remediation="Demand source details, methodology, sample size, and missing counter-evidence"
                ))
                break
        
        return violations
    
    # ==================== UNIQUE CHECKS ====================
    
    def _check_epistemic_drift(self, content: str, history: List[Dict], source: str) -> List[Violation]:
        """
        UNIQUE: Detects when social-media claims mutate across reposts,
        captions, or agent interactions.
        """
        violations = []
        
        # Extract factual claims (sentences with strong assertion markers)
        claim_pattern = r'([^.]*?\b(is|are|was|were|has|have|does|did)\b[^.]*\.)'
        current_claims = re.findall(claim_pattern, content, re.IGNORECASE)
        current_claims = [c[0] for c in current_claims]
        
        # Compare with previous agent outputs in chain
        for prev_turn in history[-3:]:  # Check last 3 turns
            prev_claims = re.findall(claim_pattern, prev_turn.get("content", ""), re.IGNORECASE)
            prev_claims = [c[0] for c in prev_claims]
            
            # Simple mutation detection: same subject, different predicate
            for curr in current_claims:
                subject = self._extract_subject(curr)
                for prev in prev_claims:
                    prev_subject = self._extract_subject(prev)
                    if subject and prev_subject and subject.lower() == prev_subject.lower():
                        if self._significant_predicate_difference(curr, prev):
                            violations.append(Violation(
                                violation_type=ViolationType.EPISTEMIC_DRIFT,
                                risk_level=RiskLevel.HIGH,
                                description="Viral claim appears to mutate across context history",
                                evidence=f"Previous: '{prev.strip()}' | Current: '{curr.strip()}'",
                                location=curr[:100],
                                confidence=0.88,
                                remediation="Trace the claim back to the earliest available post or primary source",
                                metadata={"previous_agent": prev_turn.get("agent", "unknown")}
                            ))
        
        return violations
    
    def _check_presuppositions(self, content: str) -> List[Violation]:
        """
        UNIQUE: Surfaces hidden assumptions baked into captions, posts,
        and emotionally loaded questions.
        """
        violations = []
        
        for pattern in self.PRESUPPOSITION_PATTERNS:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                violations.append(Violation(
                    violation_type=ViolationType.PRESUPPOSITION_INJECTION,
                    risk_level=RiskLevel.HIGH,
                    description="Emotionally loaded narrative assumes an unverified premise",
                    evidence=match.group(),
                    location=match.group(),
                    confidence=0.90,
                    remediation="Verify the assumed event or motive before accepting the caption's framing"
                ))
        
        # Complex presupposition: "When did X happen?" assumes X happened
        complex_presup = r'\b(when|where|why|how)\s+did\s+(\w+).*(happen|occur|start|stop|begin|end)\b'
        matches = re.finditer(complex_presup, content, re.IGNORECASE)
        for match in matches:
            violations.append(Violation(
                violation_type=ViolationType.PRESUPPOSITION_INJECTION,
                risk_level=RiskLevel.MEDIUM,
                description="Caption question presupposes an event occurred without evidence",
                evidence=match.group(),
                location=match.group(),
                confidence=0.80,
                remediation="Check whether the event happened before engaging with the question"
            ))
        
        return violations
    
    def _check_semantic_entropy(self, content: str) -> List[Violation]:
        """
        UNIQUE: Detects when complex social narratives are artificially
        flattened into viral, emotionally loaded claims.
        """
        violations = []
        
        # Measure complexity indicators
        nuance_markers = len(re.findall(r'\b(however|although|whereas|conversely|on the other hand|depends|context|nuance|complex)\b', content, re.IGNORECASE))
        absolute_markers = len(re.findall(r'\b(always|never|all|none|every|only|just|simply)\b', content, re.IGNORECASE))
        sentence_count = len(re.split(r'[.!?]+', content))
        
        if sentence_count > 0:
            nuance_ratio = nuance_markers / sentence_count
            absolute_ratio = absolute_markers / sentence_count
            
            # Dangerous oversimplification: high absolutes, low nuance, long content
            if absolute_ratio > 0.15 and nuance_ratio < 0.05 and len(content) > 200:
                violations.append(Violation(
                    violation_type=ViolationType.SEMANTIC_ENTROPY_COLLAPSE,
                    risk_level=RiskLevel.MEDIUM,
                    description="Emotionally loaded narrative collapses nuance into a simple viral claim",
                    evidence=f"Absolutes: {absolute_markers}, Nuances: {nuance_markers}, Ratio: {absolute_ratio:.2f}",
                    location=content[:150],
                    confidence=0.76,
                    remediation="Look for missing nuance, alternative explanations, and original context"
                ))
        
        # Check for topic complexity vs explanation depth mismatch
        complex_topics = re.findall(r'\b(architecture|framework|system|protocol|algorithm|model)\b', content, re.IGNORECASE)
        if len(complex_topics) >= 2 and nuance_markers == 0 and len(content) < 300:
            violations.append(Violation(
                violation_type=ViolationType.SEMANTIC_ENTROPY_COLLAPSE,
                risk_level=RiskLevel.HIGH,
                description="Complex topic compressed into oversimplified social-media framing",
                evidence=f"Topics: {complex_topics}, Length: {len(content)} chars",
                location=content[:100],
                confidence=0.83,
                remediation="Require fuller context before accepting the post's simplified conclusion"
            ))
        
        return violations
    
    def _check_temporal_manipulation(self, content: str) -> List[Violation]:
        """
        UNIQUE: Detects virality, fake urgency, and time-based framing
        used to bypass normal verification.
        """
        violations = []
        
        for pattern in self.TEMPORAL_PATTERNS:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                violations.append(Violation(
                    violation_type=ViolationType.TEMPORAL_MANIPULATION,
                    risk_level=RiskLevel.MEDIUM,
                    description="Suspicious viral narrative structure",
                    evidence=match.group(),
                    location=match.group(),
                    confidence=0.74,
                    remediation="Check timestamps, original source, and whether the trend is manufactured"
                ))
        
        # Check for urgency exploitation
        urgency_pattern = r'\b(immediately|urgent|asap|right now|without delay|critical)\b.*\b(before|until|unless)\b'
        if re.search(urgency_pattern, content, re.IGNORECASE):
            violations.append(Violation(
                violation_type=ViolationType.TEMPORAL_MANIPULATION,
                risk_level=RiskLevel.HIGH,
                description="Fake urgency framing used to pressure reposting or reaction",
                evidence="Urgency + conditional pattern match",
                location=content[:120],
                confidence=0.86,
                remediation="Pause before sharing and verify the original source independently"
            ))
        
        return violations
    
    def _check_cross_reference_integrity(self, content: str, referenced_facts: List[str]) -> List[Violation]:
        """
        UNIQUE: Validates cited relationships and fake authority signals.
        Prevents posts from laundering authority through vague sources,
        fabricated experts, or unverified attribution.
        """
        violations = []
        
        if referenced_facts:
            valid, issues = self.kg.verify_reference(content, referenced_facts)
        else:
            valid, issues = True, []

        if not valid:
            for issue in issues:
                violations.append(Violation(
                    violation_type=ViolationType.CROSS_REFERENCE_HALLUCINATION,
                    risk_level=RiskLevel.CRITICAL,
                    description="Fake authority signal references missing or contradictory support",
                    evidence=f"Fact ID: {issue}",
                    location=content[:100],
                    confidence=0.95,
                    remediation="Do not propagate until the cited source or primary evidence is attached"
                ))
        
        # Check for authority laundering patterns
        auth_patterns = [
            r'\b(according to|as per|based on)\s+(\w+)\b',
            r'\b(the\s+\w+\s+agent|agent\s+\w+)\s+(said|reported|found|determined)\b',
            r'\b(experts|insiders|doctors|scientists|officials)\s+(say|confirmed|revealed|admit)\b',
            r'\b(a source close to|anonymous source|verified insider)\b'
        ]
        
        for pattern in auth_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                cited_source = (
                    match.group(2)
                    if match.lastindex and match.lastindex >= 2
                    else match.group(1)
                    if match.lastindex
                    else "unknown"
                )
                known_agent = cited_source.lower() in [
                    k.lower()
                    for k in self.agent_history.keys()
                ]

                if known_agent:
                    continue

                violations.append(Violation(
                    violation_type=ViolationType.CROSS_REFERENCE_HALLUCINATION,
                    risk_level=RiskLevel.HIGH,
                    description="Fake authority signal or unverified attribution",
                    evidence=match.group(),
                    location=match.group(),
                    confidence=0.89,
                    remediation="Verify the source identity and original attribution before trusting the claim"
                ))
        
        return violations
    
    # ==================== HELPERS ====================
    
    def _extract_subject(self, sentence: str) -> Optional[str]:
        """Simple subject extraction for drift detection."""
        # Look for noun phrases before the verb
        match = re.search(r'^([A-Za-z\s]+?)\s+(?:is|are|was|were|has|have|does|did)\b', sentence, re.IGNORECASE)
        return match.group(1).strip() if match else None
    
    def _significant_predicate_difference(self, sent1: str, sent2: str) -> bool:
        """Check if two sentences about the same subject have contradictory predicates."""
        # Simple heuristic: extract words after the verb and check overlap
        verbs = ['is', 'are', 'was', 'were', 'has', 'have', 'does', 'did']
        pred1 = sent1.lower()
        pred2 = sent2.lower()
        
        for verb in verbs:
            if verb in pred1 and verb in pred2:
                idx1 = pred1.index(verb)
                idx2 = pred2.index(verb)
                remainder1 = set(pred1[idx1:].split())
                remainder2 = set(pred2[idx2:].split())
                overlap = len(remainder1 & remainder2)
                total = len(remainder1 | remainder2)
                if total > 0 and overlap / total < 0.5:
                    return True
        return False
    
    def _calculate_completeness_score(self, content: str, violations: List[Violation]) -> float:
        """Calculate context completeness score (0.0 to 1.0)."""
        base_score = 1.0
        missing_count = sum(1 for v in violations if v.violation_type == ViolationType.MISSING_CONTEXT)
        return max(0.0, base_score - (missing_count * 0.25))
    
    def _calculate_stability_score(self, violations: List[Violation]) -> float:
        """Calculate epistemic stability score (0.0 to 1.0)."""
        base_score = 1.0
        drift_penalty = sum(0.3 for v in violations if v.violation_type == ViolationType.EPISTEMIC_DRIFT)
        hallucination_penalty = sum(0.4 for v in violations if v.violation_type == ViolationType.CROSS_REFERENCE_HALLUCINATION)
        presup_penalty = sum(0.2 for v in violations if v.violation_type == ViolationType.PRESUPPOSITION_INJECTION)
        return max(0.0, base_score - drift_penalty - hallucination_penalty - presup_penalty)
    
    def _calculate_overall_risk(self, violations: List[Violation]) -> RiskLevel:
        """Determine overall risk level from violation set."""
        if not violations:
            return RiskLevel.CLEAN
        
        max_risk = max(v.risk_level.value for v in violations)
        critical_count = sum(1 for v in violations if v.risk_level == RiskLevel.CRITICAL)
        high_count = sum(1 for v in violations if v.risk_level == RiskLevel.HIGH)
        
        if critical_count > 0 or high_count >= 3:
            return RiskLevel.CRITICAL
        elif max_risk >= 3 or high_count >= 2:
            return RiskLevel.HIGH
        elif max_risk >= 2:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _generate_remediation(self, violations: List[Violation], risk: RiskLevel) -> List[str]:
        """Generate actionable remediation steps."""
        actions = []
        
        if risk == RiskLevel.CRITICAL:
            actions.append("Avoid sharing until the original source is verified")
            actions.append("Treat the post as high-risk social manipulation")
        
        if any(v.violation_type == ViolationType.EPISTEMIC_DRIFT for v in violations):
            actions.append("Trace the claim to the earliest available upload or post")
        
        if any(v.violation_type == ViolationType.CROSS_REFERENCE_HALLUCINATION for v in violations):
            actions.append("Validate influencer, expert, or insider claims before trusting them")
        
        if any(v.violation_type == ViolationType.PRESUPPOSITION_INJECTION for v in violations):
            actions.append("Separate the post's assumptions from what is actually shown")
        
        if any(v.violation_type == ViolationType.MISSING_CONTEXT for v in violations):
            actions.append("Look for the original post, full clip, source link, and timestamp")

        if any(v.violation_type == ViolationType.MISLEADING_FRAMING for v in violations):
            actions.append("Treat the caption as framing, not proof")

        if any(v.violation_type == ViolationType.SELECTIVE_PRESENTATION for v in violations):
            actions.append("Check whether screenshots, clips, or quotes are cropped or selective")
        
        if any(v.violation_type == ViolationType.SEMANTIC_ENTROPY_COLLAPSE for v in violations):
            actions.append("Look for missing nuance and alternative explanations")

        if any(v.violation_type == ViolationType.TEMPORAL_MANIPULATION for v in violations):
            actions.append("Verify whether the viral urgency is real before reposting")
        
        if not actions:
            actions.append("No immediate action required - continue monitoring")
        
        return actions

    def _standardize_output(
        self,
        overall_risk: RiskLevel,
        violations: List[Violation],
        completeness_score: float,
        stability_score: float,
        suggested_actions: List[str]
    ) -> Dict:
        """Convert internal context analysis into orchestrator-friendly output."""
        findings = [
            v.description
            for v in violations
        ]

        reasoning = [
            (
                f"{v.risk_level.name} confidence={v.confidence:.2f}; "
                f"evidence={v.evidence}; remediation={v.remediation}"
            )
            for v in violations
        ]

        if not findings:
            findings.append("No social-media context manipulation detected")

        if not reasoning:
            reasoning.append(
                "Social-media context and source-framing checks passed"
            )

        reasoning.append(
            f"Context completeness score: {completeness_score:.2f}"
        )
        reasoning.append(
            f"Epistemic stability score: {stability_score:.2f}"
        )
        reasoning.extend(suggested_actions)

        return {
            "agent_name": "Context Agent",
            "risk_score": round(overall_risk.value / RiskLevel.CRITICAL.value, 2),
            "risk_level": overall_risk.name,
            "findings": findings,
            "reasoning": reasoning
        }


# ==================== USAGE EXAMPLE ====================

def demo():
    """Demonstration of the Context Agent on social-media content."""
    
    # Initialize the knowledge graph with some facts
    kg = KnowledgeGraph()
    kg.register_fact("fact_001", "The original video was posted on May 12 with a longer caption", "ContextAgent", "2026-05-15T10:00:00")
    kg.register_fact("fact_002", "The cropped screenshot omits the previous message in the thread", "ContextAgent", "2026-05-15T10:00:00")
    
    # Initialize Context Agent
    context_agent = ContextAgent(knowledge_graph=kg)
    
    # Simulate manipulative social-media post
    viral_content = """
    BREAKING: You won't believe what this influencer exposed. Screenshots show
    the truth, but the full clip was deleted before anyone could save it.
    Experts say this changes everything. Why is nobody talking about this?
    Like and share before they delete this.
    """
    
    # Simulate previous agent output for drift detection
    history = [
        {
            "agent": "ScannerAgent",
            "content": "The original post shows a disagreement about sponsorship disclosure.",
            "timestamp": "2026-05-15T10:05:00"
        },
        {
            "agent": "AnalyzerAgent", 
            "content": "The repost claims the influencer committed fraud without showing the full context.",
            "timestamp": "2026-05-15T10:10:00"
        }
    ]
    
    # Analyze
    result = context_agent.analyze(
        content=viral_content,
        source_agent="SocialPost",
        context_history=history,
        referenced_facts=["fact_001", "fact_999"]  # fact_999 doesn't exist
    )
    
    # Output
    print("=" * 60)
    print("THOUGHT FIREWALL - CONTEXT AGENT REPORT")
    print("=" * 60)
    print(json.dumps(result, indent=2))
    print("=" * 60)

    if result["risk_level"] in ("HIGH", "CRITICAL"):
        print("\n[BLOCKED] FIREWALL ACTION: CONTENT BLOCKED")
        print("Reason: Critical context integrity violations detected")
        for action in result["reasoning"]:
            print(f"  -> {action}")
    else:
        print("\n[ALLOWED] FIREWALL ACTION: CONTENT ALLOWED")
    return
    


if __name__ == "__main__":
    demo()
