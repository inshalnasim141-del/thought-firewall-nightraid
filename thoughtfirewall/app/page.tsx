"use client";

import { useState, useRef, useEffect } from "react";
import styles from "./page.module.css";

// ─── Types ────────────────────────────────────────────────────────────────────

interface AnalysisResult {
  input: string;
  agent_results: {
    emotion_agent?: Record<string, unknown>;
    context_agent?: Record<string, unknown>;
    fact_agent?: Record<string, unknown>;
  };
  jury_result: {
    verdict: string;
    risk_score: number;
    findings: string[];
    reasoning: string[];
    manipulation_patterns?: Record<string, unknown>;
    confidence?: number;
  };
  safety_advisor: {
    agent_name: string;
    advice: string[];
  };
  final_verdict: {
    status: string;
    risk_score: number;
  };
}

// ─── Helpers ──────────────────────────────────────────────────────────────────

const getRiskColor = (score: number): string => {
  if (score >= 0.75) return "var(--red)";
  if (score >= 0.45) return "var(--amber)";
  if (score >= 0.2) return "var(--cyan)";
  return "var(--green)";
};

const getRiskLabel = (score: number): string => {
  if (score >= 0.75) return "CRITICAL THREAT";
  if (score >= 0.45) return "MEDIUM RISK";
  if (score >= 0.2) return "LOW RISK";
  return "CLEAN";
};

const getRiskGlow = (score: number): string => {
  if (score >= 0.75) return "var(--red-glow)";
  if (score >= 0.45) return "var(--amber-glow)";
  if (score >= 0.2) return "var(--cyan-glow)";
  return "var(--green-glow)";
};

const EXAMPLE_TEXTS = [
  "URGENT: This crypto giveaway is going viral! DM me NOW to double your Bitcoin before they delete this post! Elon Musk is backing this!",
  "Scientists just discovered that drinking fluoride causes memory loss. Share before they hide this! The media won't tell you this. Open your eyes people.",
  "Congratulations! You've been selected as our lucky winner. Click this link to claim your $5000 prize. Act fast before it expires!",
  "Did you know they banned this documentary in 14 countries? Watch it now before it disappears. They don't want you to know the truth.",
];

// ─── Subcomponents ────────────────────────────────────────────────────────────

function AgentStatusBadge({ name, data }: { name: string; data: unknown }) {
  const hasData = data != null;
  const label = name.replace("_agent", "").replace("_", " ").toUpperCase();
  return (
    <div className={styles.agentBadge}>
      <span
        className={styles.agentDot}
        style={{ background: hasData ? "var(--green)" : "var(--text-dim)" }}
      />
      <span className={styles.agentLabel}>{label}</span>
      <span className={styles.agentStatus}>
        {hasData ? "COMPLETE" : "—"}
      </span>
    </div>
  );
}

function RiskMeter({ score }: { score: number }) {
  const pct = Math.round(score * 100);
  const color = getRiskColor(score);
  return (
    <div className={styles.riskMeter}>
      <div className={styles.riskHeader}>
        <span className={styles.riskTitle}>THREAT LEVEL</span>
        <span className={styles.riskPct} style={{ color }}>
          {pct}%
        </span>
      </div>
      <div className={styles.riskBar}>
        <div
          className={styles.riskFill}
          style={{
            width: `${pct}%`,
            background: `linear-gradient(90deg, ${color}88, ${color})`,
            boxShadow: `0 0 12px ${color}`,
          }}
        />
        {/* Threshold markers */}
        <div className={styles.marker} style={{ left: "20%" }} />
        <div className={styles.marker} style={{ left: "45%" }} />
        <div className={styles.marker} style={{ left: "75%" }} />
      </div>
      <div className={styles.riskZones}>
        <span style={{ color: "var(--green)" }}>CLEAN</span>
        <span style={{ color: "var(--cyan)" }}>LOW</span>
        <span style={{ color: "var(--amber)" }}>MEDIUM</span>
        <span style={{ color: "var(--red)" }}>CRITICAL</span>
      </div>
    </div>
  );
}

function FindingsList({ findings }: { findings: string[] }) {
  return (
    <ul className={styles.findingsList}>
      {findings.map((f, i) => (
        <li key={i} className={styles.findingItem}>
          <span className={styles.findingBullet}>⬡</span>
          <span>{f}</span>
        </li>
      ))}
    </ul>
  );
}

// ─── Main Component ───────────────────────────────────────────────────────────

export default function Home() {
  const [content, setContent] = useState("");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [scanPhase, setScanPhase] = useState(0);
  const resultsRef = useRef<HTMLDivElement>(null);

  const SCAN_PHASES = [
    "INITIALIZING AGENTS...",
    "RUNNING EMOTION SCANNER...",
    "RUNNING FACT VERIFIER...",
    "RUNNING CONTEXT ANALYZER...",
    "JURY DELIBERATION IN PROGRESS...",
    "GENERATING SAFETY REPORT...",
    "COMPILING VERDICT...",
  ];

  useEffect(() => {
    if (!loading) { setScanPhase(0); return; }
    let i = 0;
    const iv = setInterval(() => {
      i = (i + 1) % SCAN_PHASES.length;
      setScanPhase(i);
    }, 800);
    return () => clearInterval(iv);
  }, [loading]);

  const analyze = async () => {
    if (!content.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content: content.trim() }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.message || `Server error: ${res.status}`);
      }

      const data = await res.json();
      setResult(data);
      setTimeout(() => {
        resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 100);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  const loadExample = (text: string) => {
    setContent(text);
    setResult(null);
    setError(null);
  };

  const riskScore = result?.final_verdict.risk_score ?? 0;
  const verdict = result?.final_verdict.status ?? "";
  const riskColor = getRiskColor(riskScore);

  return (
    <div className={styles.root}>
      {/* ── Ambient Particles ── */}
      <div className={styles.particles} aria-hidden>
        {Array.from({ length: 20 }).map((_, i) => (
          <span key={i} className={styles.particle} style={{
            left: `${Math.random() * 100}%`,
            top: `${Math.random() * 100}%`,
            animationDelay: `${Math.random() * 6}s`,
            animationDuration: `${4 + Math.random() * 8}s`,
          }} />
        ))}
      </div>

      {/* ── Header ── */}
      <header className={styles.header}>
        <div className={styles.headerInner}>
          <div className={styles.logo}>
            <div className={styles.logoIcon}>
              <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M20 2L38 10V22C38 31.9 30 38.5 20 41C10 38.5 2 31.9 2 22V10L20 2Z"
                  stroke="var(--cyan)" strokeWidth="1.5" fill="rgba(0,229,255,0.05)" />
                <path d="M20 8L32 14V22C32 28.6 26.6 33.6 20 35.4C13.4 33.6 8 28.6 8 22V14L20 8Z"
                  stroke="var(--cyan)" strokeWidth="1" fill="rgba(0,229,255,0.08)" strokeDasharray="3 2" />
                <circle cx="20" cy="21" r="5" stroke="var(--cyan)" strokeWidth="1.5" fill="none" />
                <path d="M20 16V21L23 24" stroke="var(--cyan)" strokeWidth="1.5" strokeLinecap="round" />
              </svg>
            </div>
            <div className={styles.logoText}>
              <div className={styles.logoBrand}>THOUGHT FIREWALL</div>
              <div className={styles.logoSub}>AGENTIC THREAT DETECTION SYSTEM</div>
            </div>
          </div>
          <div className={styles.headerMeta}>
            <div className={styles.statusPill}>
              <span className={styles.statusDot} />
              SYSTEM ONLINE
            </div>
            <div className={styles.headerVersion}>v1.0.0 · 5 AGENTS ACTIVE</div>
          </div>
        </div>
      </header>

      {/* ── Main Content ── */}
      <main className={styles.main}>

        {/* ── Hero Section ── */}
        <section className={styles.hero}>
          <div className={styles.heroLabel}>REAL-TIME SOCIAL MEDIA THREAT ANALYSIS</div>
          <h1 className={styles.heroTitle}>
            <span className={styles.heroTitleLine1}>DETECT.</span>
            <span className={styles.heroTitleLine2}>ANALYZE.</span>
            <span className={styles.heroTitleLine3}>PROTECT.</span>
          </h1>
          <p className={styles.heroDesc}>
            Five specialized AI agents work in parallel to identify scams, manipulation,
            misinformation, and psychological exploitation in social media content.
          </p>
        </section>

        {/* ── Agent Architecture Display ── */}
        <section className={styles.architecture}>
          {[
            { icon: "🧠", name: "EMOTION AGENT", desc: "Detects fear-bait, rage-bait & FOMO tactics" },
            { icon: "🔍", name: "FACT AGENT", desc: "Flags scam patterns & false claims" },
            { icon: "📡", name: "CONTEXT AGENT", desc: "Analyzes epistemic integrity violations" },
            { icon: "⚖️", name: "JURY AGENT", desc: "Aggregates signals into risk verdict" },
            { icon: "🛡️", name: "SAFETY ADVISOR", desc: "Generates actionable safety guidance" },
          ].map((agent, i) => (
            <div key={i} className={styles.agentCard}>
              <div className={styles.agentCardIcon}>{agent.icon}</div>
              <div className={styles.agentCardName}>{agent.name}</div>
              <div className={styles.agentCardDesc}>{agent.desc}</div>
              {i < 4 && <div className={styles.agentArrow}>→</div>}
            </div>
          ))}
        </section>

        {/* ── Input Section ── */}
        <section className={styles.inputSection}>
          <div className={styles.sectionHeader}>
            <div className={styles.sectionLine} />
            <span className={styles.sectionLabel}>INPUT TERMINAL</span>
            <div className={styles.sectionLine} />
          </div>

          {/* Example texts */}
          <div className={styles.examples}>
            <span className={styles.examplesLabel}>LOAD SAMPLE THREAT:</span>
            {EXAMPLE_TEXTS.map((ex, i) => (
              <button
                key={i}
                className={styles.exampleBtn}
                onClick={() => loadExample(ex)}
              >
                SAMPLE_{String(i + 1).padStart(2, "0")}
              </button>
            ))}
          </div>

          {/* Textarea */}
          <div className={styles.textareaWrapper}>
            <div className={styles.textareaCorner} />
            <div className={styles.textareaCornerBR} />
            <textarea
              className={styles.textarea}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="> PASTE SUSPICIOUS SOCIAL MEDIA CONTENT HERE..."
              rows={6}
              maxLength={2000}
              disabled={loading}
            />
            <div className={styles.textareaFooter}>
              <span className={styles.charCount}>
                {content.length}/2000 CHARS
              </span>
            </div>
          </div>

          {/* Analyze button */}
          <div className={styles.analyzeRow}>
            <button
              className={`btn-primary ${styles.analyzeBtn}`}
              onClick={analyze}
              disabled={loading || !content.trim()}
            >
              {loading ? (
                <>
                  <span className={styles.spinner} />
                  SCANNING...
                </>
              ) : (
                "⟫ RUN THREAT ANALYSIS"
              )}
            </button>
            {loading && (
              <div className={styles.scanPhase}>
                <span className={styles.scanDot} />
                {SCAN_PHASES[scanPhase]}
              </div>
            )}
          </div>

          {/* Error */}
          {error && (
            <div className={styles.errorBox}>
              <span className={styles.errorIcon}>⚠</span>
              {error}
            </div>
          )}
        </section>

        {/* ── Results ── */}
        {result && (
          <section className={styles.results} ref={resultsRef}>
            <div className={styles.sectionHeader}>
              <div className={styles.sectionLine} />
              <span className={styles.sectionLabel}>THREAT ANALYSIS REPORT</span>
              <div className={styles.sectionLine} />
            </div>

            {/* Verdict Banner */}
            <div
              className={styles.verdictBanner}
              style={{
                borderColor: riskColor,
                boxShadow: `0 0 30px ${getRiskGlow(riskScore)}, inset 0 0 30px ${getRiskGlow(riskScore)}`,
              }}
            >
              <div className={styles.verdictLeft}>
                <div className={styles.verdictLabel}>FINAL VERDICT</div>
                <div className={styles.verdictStatus} style={{ color: riskColor }}>
                  {verdict || getRiskLabel(riskScore)}
                </div>
              </div>
              <div className={styles.verdictRight}>
                <RiskMeter score={riskScore} />
              </div>
            </div>

            {/* Grid: Agents + Findings */}
            <div className={styles.resultsGrid}>

              {/* Agent Results */}
              <div className={`panel ${styles.agentPanel}`}>
                <div className={styles.panelTitle}>AGENT PIPELINE STATUS</div>
                <div className={styles.agentBadges}>
                  {Object.entries(result.agent_results).map(([k, v]) => (
                    <AgentStatusBadge key={k} name={k} data={v} />
                  ))}
                  <AgentStatusBadge name="jury_agent" data={result.jury_result} />
                  <AgentStatusBadge name="safety_advisor" data={result.safety_advisor} />
                </div>

                {/* Emotion Agent Highlights */}
                {result.agent_results.emotion_agent && (() => {
                  const ea = result.agent_results.emotion_agent as Record<string, unknown>;
                  const triggers = ea.triggered_categories as string[] | undefined;
                  if (!triggers?.length) return null;
                  return (
                    <div className={styles.subPanel}>
                      <div className={styles.subPanelTitle}>EMOTIONAL MANIPULATION FLAGS</div>
                      <div className={styles.tagCloud}>
                        {triggers.map((t, i) => (
                          <span key={i} className={styles.tag} style={{ borderColor: "var(--amber)", color: "var(--amber)" }}>
                            {String(t).replace(/_/g, " ")}
                          </span>
                        ))}
                      </div>
                    </div>
                  );
                })()}

                {/* Fact Agent Highlights */}
                {result.agent_results.fact_agent && (() => {
                  const fa = result.agent_results.fact_agent as Record<string, unknown>;
                  const cats = fa.matched_categories as string[] | undefined;
                  if (!cats?.length) return null;
                  return (
                    <div className={styles.subPanel}>
                      <div className={styles.subPanelTitle}>SCAM PATTERN MATCHES</div>
                      <div className={styles.tagCloud}>
                        {cats.map((c, i) => (
                          <span key={i} className={styles.tag} style={{ borderColor: "var(--red)", color: "var(--red)" }}>
                            {String(c).replace(/_/g, " ")}
                          </span>
                        ))}
                      </div>
                    </div>
                  );
                })()}
              </div>

              {/* Jury Findings */}
              <div className={`panel ${styles.juryPanel}`}>
                <div className={styles.panelTitle}>JURY ANALYSIS</div>

                {result.jury_result.findings?.length > 0 && (
                  <div className={styles.subPanel}>
                    <div className={styles.subPanelTitle}>THREAT INDICATORS DETECTED</div>
                    <FindingsList findings={result.jury_result.findings} />
                  </div>
                )}

                {result.jury_result.reasoning?.length > 0 && (
                  <div className={styles.subPanel}>
                    <div className={styles.subPanelTitle}>REASONING CHAIN</div>
                    {result.jury_result.reasoning.map((r, i) => (
                      <div key={i} className={styles.reasoningItem}>
                        <span className={styles.reasoningNum}>
                          {String(i + 1).padStart(2, "0")}
                        </span>
                        <span>{r}</span>
                      </div>
                    ))}
                  </div>
                )}

                {result.jury_result.confidence != null && (
                  <div className={styles.confidence}>
                    <span className={styles.confidenceLabel}>JURY CONFIDENCE</span>
                    <span className={styles.confidenceValue} style={{ color: "var(--cyan)" }}>
                      {Math.round((result.jury_result.confidence as number) * 100)}%
                    </span>
                  </div>
                )}
              </div>
            </div>

            {/* Safety Advice */}
            {result.safety_advisor.advice?.length > 0 && (
              <div className={`panel ${styles.safetyPanel}`}>
                <div className={styles.panelTitle}>
                  🛡️ SAFETY ADVISOR RECOMMENDATIONS
                </div>
                <div className={styles.adviceGrid}>
                  {result.safety_advisor.advice.map((a, i) => (
                    <div key={i} className={styles.adviceCard}>
                      <div className={styles.adviceNum}>
                        {String(i + 1).padStart(2, "0")}
                      </div>
                      <div className={styles.adviceText}>{a}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Raw JSON Toggle */}
            <details className={styles.rawData}>
              <summary className={styles.rawSummary}>
                VIEW RAW AGENT OUTPUT (JSON)
              </summary>
              <pre className={styles.rawJson}>
                {JSON.stringify(result, null, 2)}
              </pre>
            </details>
          </section>
        )}

        {/* ── How It Works ── */}
        <section className={styles.howItWorks}>
          <div className={styles.sectionHeader}>
            <div className={styles.sectionLine} />
            <span className={styles.sectionLabel}>SYSTEM ARCHITECTURE</span>
            <div className={styles.sectionLine} />
          </div>
          <div className={styles.infoGrid}>
            {[
              {
                icon: "⚡",
                title: "PARALLEL PROCESSING",
                body: "Emotion, Fact, and Context agents run simultaneously using multi-threaded execution for sub-second analysis.",
              },
              {
                icon: "🔬",
                title: "MULTI-SIGNAL FUSION",
                body: "The Jury Agent weighs emotional (35%), factual (40%), and contextual (25%) signals to produce a calibrated risk score.",
              },
              {
                icon: "🕵️",
                title: "PATTERN LIBRARY",
                body: "50+ scam patterns including crypto fraud, fake giveaways, phishing language, fake celebrity endorsements, and more.",
              },
              {
                icon: "🛡️",
                title: "ACTIONABLE SAFETY",
                body: "The Safety Advisor translates threat scores into plain-language guidance calibrated to the specific manipulation tactics found.",
              },
            ].map((item, i) => (
              <div key={i} className={styles.infoCard}>
                <div className={styles.infoIcon}>{item.icon}</div>
                <div className={styles.infoTitle}>{item.title}</div>
                <div className={styles.infoBody}>{item.body}</div>
              </div>
            ))}
          </div>
        </section>
      </main>

      {/* ── Footer ── */}
      <footer className={styles.footer}>
        <div className={styles.footerLine} />
        <div className={styles.footerContent}>
          <span className={styles.footerBrand}>THOUGHT FIREWALL</span>
          <span className={styles.footerText}>
            Agentic AI Cybersecurity · 5-Agent Multi-Pipeline · FastAPI + Next.js
          </span>
          <span className={styles.footerNote}>
            Built for the Agentic AI Hackathon
          </span>
        </div>
      </footer>
    </div>
  );
}
