# 🛡️ Thought Firewall

> AI-powered multi-agent social media threat detection system

A full-stack web application that uses **5 specialized AI agents** running in parallel to detect scams, manipulation, misinformation, and psychological exploitation in social media content.

---

## Architecture

```
POST /api/analyze
        │
        ▼
  OrchestratorAgent
        │
   ┌────┴────────────────────┐
   │         PARALLEL         │
   ▼         EXECUTION        ▼
EmotionAgent           ContextAgent
(35% weight)           (25% weight)
   │                         │
   └──────────┬──────────────┘
              │
         FactAgent
         (40% weight)
              │
              ▼
          JuryAgent
     (aggregates signals,
      produces verdict)
              │
              ▼
      SafetyAdvisorAgent
    (generates actionable
       safety guidance)
```

## Agents

| Agent | Role | Weight |
|-------|------|--------|
| **Emotion Agent** | Detects fear-bait, rage-bait, FOMO, panic amplification | 35% |
| **Fact Agent** | Flags crypto scams, fake giveaways, phishing, celebrity endorsements | 40% |
| **Context Agent** | Analyzes epistemic integrity, temporal manipulation, presupposition injection | 25% |
| **Jury Agent** | Aggregates signals, resolves conflicts, produces weighted risk verdict | — |
| **Safety Advisor** | Translates verdict into actionable safety recommendations | — |

---

## Local Development

### Prerequisites
- Node.js 18+
- Python 3.8+

### Setup

```bash
# Install frontend deps
npm install

# Start dev server (Next.js + Python API)
npm run dev
```

The app runs at **http://localhost:3000**

The Python agents run directly via subprocess when you call `/api/analyze`.

---

## Deploy to Vercel

### One-click deploy

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new)

### Manual deploy

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Deploy to production
vercel --prod
```

### Vercel Configuration

The `vercel.json` configures:
- Next.js for the frontend
- Python 3.9 serverless function for `/api/analyze`
- Max 30 second execution time for analysis

---

## Tech Stack

**Frontend**
- Next.js 14 (App Router)
- TypeScript
- CSS Modules
- Custom cyberpunk terminal UI

**Backend**
- Python 3 (stdlib only — zero external dependencies!)
- 5-agent parallel multi-threaded architecture
- ThreadPoolExecutor for concurrent agent execution

**Deployment**
- Vercel (Next.js + Python serverless)

---

## API Reference

### `POST /api/analyze`

**Request:**
```json
{
  "content": "URGENT: DM me to claim your crypto prize!"
}
```

**Response:**
```json
{
  "input": "...",
  "agent_results": {
    "emotion_agent": { ... },
    "fact_agent": { ... },
    "context_agent": { ... }
  },
  "jury_result": {
    "verdict": "SCAM RISK",
    "risk_score": 0.82,
    "findings": [...],
    "reasoning": [...]
  },
  "safety_advisor": {
    "agent_name": "Safety Advisor Agent",
    "advice": [...]
  },
  "final_verdict": {
    "status": "SCAM RISK",
    "risk_score": 0.82
  }
}
```

**Risk Score Levels:**
- `0.00 – 0.19` → CLEAN
- `0.20 – 0.44` → LOW RISK  
- `0.45 – 0.74` → MEDIUM RISK
- `0.75 – 1.00` → CRITICAL THREAT

---

## Project Structure

```
thoughtfirewall/
├── api/
│   ├── analyze.py          # Vercel Python serverless handler
│   └── lib/
│       ├── orchestrator.py # Multi-agent coordinator
│       ├── context_agent.py
│       ├── emotional_agent.py
│       ├── fact_agent.py
│       ├── jury_agent.py
│       └── safety_advisor.py
├── app/
│   ├── layout.tsx
│   ├── page.tsx            # Main UI
│   ├── page.module.css
│   ├── globals.css
│   └── api/analyze/
│       └── route.ts        # Next.js API route (local dev)
├── vercel.json
├── package.json
├── requirements.txt        # Empty — pure stdlib!
└── README.md
```

---

Built for the Agentic AI Cybersecurity Hackathon.
