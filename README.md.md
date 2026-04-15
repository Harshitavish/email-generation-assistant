# 📧 Email Generation Assistant
### AI Engineer Candidate Assessment

> Generate professional emails using LLMs with advanced prompt engineering.
> Evaluate quality using 3 custom metrics across 2 model strategies.

---

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/email-generation-assistant.git
cd email-generation-assistant

# 2. Virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your API key
# Open .env and paste your OpenAI key:
#   OPENAI_API_KEY=sk-...

# 5. Run the pipeline
python email_assistant.py
```

**Output:** `evaluation_results.csv` — all 10 scenarios × 2 models × 3 metrics

---

## 🧠 Prompting Technique

**Model A — Triple Layer Strategy:**
| Layer | Technique | Purpose |
|-------|-----------|---------|
| 1 | Role-Playing | Cast LLM as "EmailCraft Pro" — activates domain vocabulary |
| 2 | Few-Shot Example | Complete worked example inside system prompt |
| 3 | Chain-of-Thought | 5 explicit reasoning steps before writing |

**Model B — Baseline:** Minimal 2-sentence system prompt.

---

## 📊 3 Custom Evaluation Metrics

### Metric 1 — Fact Recall Score *(Automated)*
- **What:** Did the model use all the facts provided?
- **How:** Token-match per fact. If ≥50% of key tokens appear in the email → fact recalled.
- `Score = facts_recalled / total_facts` → Range: 0.0–1.0

### Metric 2 — Tone Alignment Score *(LLM-as-a-Judge style)*
- **What:** Does the email's language match the requested tone?
- **How:** Curated lexicon of positive/negative signals per tone. Score = 3/5 baseline, ±adjusted, normalized to 0–1.
- Range: 0.0 (wrong tone) → 1.0 (perfect match)

### Metric 3 — Professional Quality Score *(Composite)*
- **What:** Is this a structurally sound professional email?
- **Components:** Subject line (0.25) + Structure completeness (0.35) + Sentence quality (0.25) + Word count (0.15)
- Range: 0.0 → 1.0

---

## 📈 Results Summary

| Metric               | Model A | Model B |
|----------------------|---------|---------|
| Fact Recall          | **0.700** | 0.600 |
| Tone Alignment       | **0.850** | 0.670 |
| Professional Quality | **0.913** | 0.688 |
| **Overall Average**  | **0.821** | **0.653** |

**Recommendation:** Model A for production (+25.7% overall improvement)

---

## 📁 File Structure

```
email-generation-assistant/
├── email_assistant.py     ← Main script (generation + evaluation)
├── scenarios.json         ← 10 test scenarios with reference emails
├── evaluation_results.csv ← Output scores (auto-generated)
├── requirements.txt
├── .env                   ← API key (never commit!)
├── .gitignore
├── README.md
└── report/
    └── Final_Report.pdf
```

---

## 🔑 API Key Setup
1. Go to [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Create a new key
3. Paste it in `.env` as `OPENAI_API_KEY=sk-...`

---

## 📄 License
MIT
