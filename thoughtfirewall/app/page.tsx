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
  if (score >= 0.75) return "var(--danger)";
  if (score >= 0.45) return "var(--warning)";
  if (score >= 0.2) return "var(--info)";
  return "var(--success)";
};

const getRiskLabel = (score: number): string => {
  if (score >= 0.75) return "CRITICAL THREAT";
  if (score >= 0.45) return "MEDIUM RISK";
  if (score >= 0.2) return "LOW RISK";
  return "CLEAN";
};

const getRiskGlow = (score: number): string => {
  if (score >= 0.75) return "var(--danger-glow)";
  if (score >= 0.45) return "var(--warning-glow)";
  if (score >= 0.2) return "var(--info-glow)";
  return "var(--success-glow)";
};

const EXAMPLE_TEXTS = [
  "URGENT: This crypto giveaway is going viral! DM me NOW to double your Bitcoin before they delete this post! Elon Musk is backing this!",
  "Scientists just discovered that drinking fluoride causes memory loss. Share before they hide this! The media won't tell you this. Open your eyes people.",
  "Congratulations! You've been selected as our lucky winner. Click this link to claim your $5000 prize. Act fast before it expires!",
  "Did you know they banned this documentary in 14 countries? Watch it now before it disappears. They don't want you to know the truth.",
];

// ─── SVG Icons ────────────────────────────────────────────────────────────────

const ShieldIcon = () => (
  <svg viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="shieldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="var(--accent)" stopOpacity="0.8" />
        <stop offset="100%" stopColor="var(--accent)" stopOpacity="0.3" />
      </linearGradient>
    </defs>
    <path
      d="M24 4L42 12V24C42 34.5 34 41 24 44C14 41 6 34.5 6 24V12L24 4Z"
      stroke="var(--accent)"
      strokeWidth="1.5"
      fill="url(#shieldGrad)"
      fillOpacity="0.15"
    />
    <path
      d="M24 10L36 16V24C36 31 30 36 24 38C18 36 12 31 12 24V16L24 10Z"
      stroke="var(--accent)"
      strokeWidth="1"
      strokeOpacity="0.5"
      fill="none"
      strokeDasharray="4 3"
    />
    <circle cx="24" cy="23" r="6" stroke="var(--accent)" strokeWidth="2" fill="none" />
    <path d="M24 17V23L28 27" stroke="var(--accent)" strokeWidth="2" strokeLinecap="round" />
  </svg>
);

// ─── Subcomponents ────────────────────────────────────────────────────────────

function AgentStatusBadge({ name, data }: { name: string; data: unknown }) {
  const hasData = data != null;
  const label = name.replace("_agent", "").replace("_", " ").toUpperCase();
  return (
    <div className={styles.agentBadge}>
      <span
        className={styles.agentDot}
        style={{ background: hasData ? "var(--success)" : "var(--text-dim)" }}
      />
      <span className={styles.agentLabel}>{label}</span>
      <span className={styles.agentStatus}>
        {hasData ? "COMPLETE" : "PENDING"}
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
        <span className={styles.riskTitle}>Threat Level</span>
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
            boxShadow: `0 0 20px ${color}`,
          }}
        />
        <div className={styles.marker} style={{ left: "20%" }} />
        <div className={styles.marker} style={{ left: "45%" }} />
        <div className={styles.marker} style={{ left: "75%" }} />
      </div>
      <div className={styles.riskZones}>
        <span style={{ color: "var(--success)" }}>Clean</span>
        <span style={{ color: "var(--info)" }}>Low</span>
        <span style={{ color: "var(--warning)" }}>Medium</span>
        <span style={{ color: "var(--danger)" }}>Critical</span>
      </div>
    </div>
  );
}

function FindingsList({ findings }: { findings: string[] }) {
  return (
    <ul className={styles.findingsList}>
      {findings.map((f, i) => (
        <li key={i} className={styles.findingItem}>
          <span className={styles.findingBullet}>
            <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
              <path d="M6 1L11 3.5V8.5L6 11L1 8.5V3.5L6 1Z" fill="currentColor" fillOpacity="0.3" stroke="currentColor" strokeWidth="1"/>
            </svg>
          </span>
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
    "Initializing Neural Agents...",
    "Running Emotion Scanner...",
    "Running Fact Verifier...",
    "Running Context Analyzer...",
    "Jury Deliberation in Progress...",
    "Generating Safety Report...",
    "Compiling Final Verdict...",
  ];

  useEffect(() => {
    if (!loading) { setScanPhase(0); return; }
    let i = 0;
    const iv = setInterval(() => {
      i = (i + 1) % SCAN_PHASES.length;
      setScanPhase(i);
    }, 900);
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
        {Array.from({ length: 30 }).map((_, i) => (
          <span key={i} className={styles.particle} style={{
            left: `${Math.random() * 100}%`,
            top: `${Math.random() * 100}%`,
            animationDelay: `${Math.random() * 8}s`,
            animationDuration: `${8 + Math.random() * 12}s`,
          }} />
        ))}
      </div>

      {/* ── Header ── */}
      <header className={styles.header}>
        <div className={styles.headerInner}>
          <div className={styles.logo}>
            <div className={styles.logoIcon}>
              <ShieldIcon />
            </div>
            <div className={styles.logoText}>
              <div className={styles.logoBrand}>Thought Firewall</div>
              <div className={styles.logoSub}>Agentic Threat Detection System</div>
            </div>
          </div>
          <div className={styles.headerMeta}>
            <div className={styles.statusPill}>
              <span className={styles.statusDot} />
              System Online
            </div>
            <div className={styles.headerVersion}>v1.0.0 · 5 Agents Active</div>
          </div>
        </div>
      </header>

      {/* ── Main Content ── */}
      <main className={styles.main}>

        {/* ── Hero Section ── */}
        <section className={styles.hero}>
          <div className={styles.heroLabel}>Real-Time Social Media Threat Analysis</div>
          <h1 className={styles.heroTitle}>
            <span className={styles.heroTitleLine1}>Detect.</span>
            <span className={styles.heroTitleLine2}>Analyze.</span>
            <span className={styles.heroTitleLine3}>Protect.</span>
          </h1>
          <p className={styles.heroDesc}>
            Five specialized AI agents work in parallel to identify scams, manipulation,
            misinformation, and psychological exploitation in social media content.
          </p>
        </section>

        {/* ── Agent Architecture Display ── */}
        <section className={styles.architecture}>
          {[
            { icon: "🧠", name: "Emotion Agent", desc: "Detects fear-bait, rage-bait & FOMO tactics" },
            { icon: "🔍", name: "Fact Agent", desc: "Flags scam patterns & false claims" },
            { icon: "📡", name: "Context Agent", desc: "Analyzes epistemic integrity violations" },
            { icon: "⚖️", name: "Jury Agent", desc: "Aggregates signals into risk verdict" },
            { icon: "🛡️", name: "Safety Advisor", desc: "Generates actionable safety guidance" },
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
            <span className={styles.sectionLabel}>Input Terminal</span>
            <div className={styles.sectionLine} />
          </div>

          {/* Example texts */}
          <div className={styles.examples}>
            <span className={styles.examplesLabel}>Load Sample Threat:</span>
            {EXAMPLE_TEXTS.map((ex, i) => (
              <button
                key={i}
                className={styles.exampleBtn}
                onClick={() => loadExample(ex)}
              >
                Sample {String(i + 1).padStart(2, "0")}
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
              placeholder="Paste suspicious social media content here..."
              rows={6}
              maxLength={2000}
              disabled={loading}
            />
            <div className={styles.textareaFooter}>
              <span className={styles.charCount}>
                {content.length}/2000 characters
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
                  Analyzing...
                </>
              ) : (
                "Run Threat Analysis"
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
              <span className={styles.errorIcon}>
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <circle cx="10" cy="10" r="9" stroke="currentColor" strokeWidth="1.5"/>
                  <path d="M10 6V11M10 14V14.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
                </svg>
              </span>
              {error}
            </div>
          )}
        </section>

        {/* ── Results ── */}
        {result && (
          <section className={styles.results} ref={resultsRef}>
            <div className={styles.sectionHeader}>
              <div className={styles.sectionLine} />
              <span className={styles.sectionLabel}>Threat Analysis Report</span>
              <div className={styles.sectionLine} />
            </div>

            {/* Verdict Banner */}
            <div
              className={styles.verdictBanner}
              style={{
                borderColor: riskColor,
                boxShadow: `0 0 60px ${getRiskGlow(riskScore)}, inset 0 0 60px ${getRiskGlow(riskScore)}`,
              }}
            >
              <div className={styles.verdictLeft}>
                <div className={styles.verdictLabel}>Final Verdict</div>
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
                <div className={styles.panelTitle}>Agent Pipeline Status</div>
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
                      <div className={styles.subPanelTitle}>Emotional Manipulation Flags</div>
                      <div className={styles.tagCloud}>
                        {triggers.map((t, i) => (
                          <span key={i} className={styles.tag} style={{ borderColor: "var(--warning)", color: "var(--warning)" }}>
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
                      <div className={styles.subPanelTitle}>Scam Pattern Matches</div>
                      <div className={styles.tagCloud}>
                        {cats.map((c, i) => (
                          <span key={i} className={styles.tag} style={{ borderColor: "var(--danger)", color: "var(--danger)" }}>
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
                <div className={styles.panelTitle}>Jury Analysis</div>

                {result.jury_result.findings?.length > 0 && (
                  <div className={styles.subPanel}>
                    <div className={styles.subPanelTitle}>Threat Indicators Detected</div>
                    <FindingsList findings={result.jury_result.findings} />
                  </div>
                )}

                {result.jury_result.reasoning?.length > 0 && (
                  <div className={styles.subPanel}>
                    <div className={styles.subPanelTitle}>Reasoning Chain</div>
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
                    <span className={styles.confidenceLabel}>Jury Confidence</span>
                    <span className={styles.confidenceValue} style={{ color: "var(--accent)" }}>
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
                  Safety Advisor Recommendations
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
                View Raw Agent Output (JSON)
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
            <span className={styles.sectionLabel}>System Architecture</span>
            <div className={styles.sectionLine} />
          </div>
          <div className={styles.infoGrid}>
            {[
              {
                icon: "⚡",
                title: "Parallel Processing",
                body: "Emotion, Fact, and Context agents run simultaneously using multi-threaded execution for sub-second analysis.",
              },
              {
                icon: "🔬",
                title: "Multi-Signal Fusion",
                body: "The Jury Agent weighs emotional (35%), factual (40%), and contextual (25%) signals to produce a calibrated risk score.",
              },
              {
                icon: "🔎",
                title: "Pattern Library",
                body: "50+ scam patterns including crypto fraud, fake giveaways, phishing language, fake celebrity endorsements, and more.",
              },
              {
                icon: "🛡️",
                title: "Actionable Safety",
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
          <span className={styles.footerBrand}>Thought Firewall</span>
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
