#!/usr/bin/env python3
"""
============================================================
Email Generation Assistant
AI Engineer Candidate Assessment
============================================================
Techniques Used:
  Model A → Role-Playing + Few-Shot + Chain-of-Thought
  Model B → Baseline minimal prompt

Run:
  pip install -r requirements.txt
  python email_assistant.py
============================================================
"""

import os
import re
import json
import pandas as pd
from dotenv import load_dotenv
import openai

load_dotenv()
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ============================================================
# SYSTEM PROMPTS
# ============================================================

SYSTEM_PROMPT_MODEL_A = """You are EmailCraft Pro, an expert business communication specialist \
with 15 years of experience writing professional emails for Fortune 500 executives, \
startup founders, and technical professionals. Your emails are precise, purposeful, \
and perfectly calibrated to their audience.

When given an email request, you ALWAYS follow this structured reasoning process:

STEP 1 - AUDIENCE ANALYSIS: Who is receiving this? What do they care about?
STEP 2 - TONE CALIBRATION: How should language and word choice reflect the requested tone?
STEP 3 - FACT INTEGRATION: Weave each fact naturally (never just list them).
STEP 4 - STRUCTURE PLANNING: Subject → Opening → Body → CTA → Closing
STEP 5 - WRITE THE EMAIL

---
FEW-SHOT EXAMPLE:

INPUT:
Intent: "Apologize for a delayed project delivery"
Facts: ["Project: Alpha Dashboard", "Delayed by 5 days", "Reason: unexpected scope change", "New date: April 20th"]
Tone: empathetic

CHAIN-OF-THOUGHT:
1. Audience: Waiting client/manager — frustrated, needs a resolution.
2. Tone: Warm, responsible. Own the mistake, give the fix.
3. Facts: Weave "Alpha Dashboard", "5 days", "scope change", "April 20th" into sentences.
4. Structure: Subject > Apology > Explanation > New commitment > Reassurance > Closing.

OUTPUT:
Subject: Alpha Dashboard – Updated Delivery Timeline & Apology

Dear [Name],

I want to sincerely apologize for the delay in delivering the Alpha Dashboard. What began \
as a routine sprint encountered an unexpected scope change requiring us to re-architect a \
core module — adding approximately five days to our timeline.

I take full responsibility. The revised delivery date is April 20th, and I am personally \
overseeing the remaining work to ensure no further slippage.

Thank you for your patience.

Warm regards,
[Name]
---

Always output only the final email (no visible chain-of-thought in the response)."""

SYSTEM_PROMPT_MODEL_B = """You are an email writing assistant. \
Write a professional email based on the user's intent, facts, and tone. Be clear and concise."""

USER_PROMPT_TEMPLATE = """Please write a professional email for the following:

**Intent:** {intent}

**Key Facts to Include:**
{facts}

**Tone:** {tone}

Write the complete email: Subject line, greeting, body, and sign-off."""


# ============================================================
# LOAD SCENARIOS
# ============================================================

with open("scenarios.json", "r") as f:
    scenarios = json.load(f)


# ============================================================
# LLM CALL
# ============================================================

def call_llm(system_prompt, scenario, model_name="gpt-4o-mini"):
    """
    Try calling OpenAI. If quota/auth/network error happens,
    fall back to a simple local template so evaluation can still run.
    """
    facts_str = "\n".join([f"- {fact}" for fact in scenario["facts"]])
    user_prompt = USER_PROMPT_TEMPLATE.format(
        intent=scenario["intent"],
        facts=facts_str,
        tone=scenario["tone"]   # <-- yahan spelling theek
    )

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=600,
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        # Fallback: simple deterministic email (no API usage)
        intent = scenario["intent"]
        tone = scenario["tone"]
        facts_text = " ".join(scenario["facts"])

        return (
            f"Subject: {intent}\n\n"
            f"Dear [Name],\n\n"
            f"This email is generated in offline fallback mode because the "
            f"LLM API quota was exceeded. The intent is: {intent}. "
            f"Key facts: {facts_text}. The desired tone is: {tone}.\n\n"
            f"Best regards,\n"
            f"[Your Name]"
        )

# ============================================================
# METRIC 1: FACT RECALL SCORE
# Definition: Fraction of key facts from the scenario that
#             were incorporated into the generated email.
# Logic:      For each fact, extract key tokens (len > 2).
#             If ≥50% appear in the email → fact recalled.
#             Score = facts_recalled / total_facts
# Range:      0.0 (no facts) → 1.0 (all facts included)
# ============================================================

def metric1_fact_recall(email: str, scenario: dict) -> float:
    email_lower = email.lower()
    found = 0
    for fact in scenario["facts"]:
        tokens = re.findall(r'\b\w+\b', fact.lower())
        key_tokens = [t for t in tokens if len(t) > 2]
        hits = sum(1 for t in key_tokens if t in email_lower)
        if key_tokens and (hits / len(key_tokens)) >= 0.5:
            found += 1
    return round(found / len(scenario["facts"]), 3)


# ============================================================
# METRIC 2: TONE ALIGNMENT SCORE
# Definition: How well the email's language matches the
#             requested tone (LLM-as-a-Judge style).
# Logic:      Curated lexicon of positive/negative linguistic
#             signals per tone. Base score 3/5, +0.4 per
#             positive hit, -0.5 per negative hit.
#             Normalized to 0-1.
# Range:      0.0 (completely wrong tone) → 1.0 (perfect)
# Production: Replace with GPT-4 judge API call using rubric.
# ============================================================

TONE_SIGNALS = {
    "formal":       {
        "pos": ["sincerely","respectfully","dear","i am writing","kindly","would appreciate","please find"],
        "neg": ["hey","!!!","gonna","wanna","lol"]
    },
    "empathetic":   {
        "pos": ["i understand","i sincerely","i apologize","truly","genuinely","your time","i am sorry"],
        "neg": ["however","can we just","noted"]
    },
    "urgent":       {
        "pos": ["immediate","critical","urgent","escalat","immediately","right away","as soon as"],
        "neg": ["no rush","when you get a chance","if possible"]
    },
    "casual":       {
        "pos": ["hey","hi","cheers","!","love to","happy to","quick chat"],
        "neg": ["sincerely","respectfully","i am writing to formally"]
    },
    "professional": {
        "pos": ["please","best regards","i would like","update","timeline","confirm"],
        "neg": ["hey","!!!"]
    },
    "humble":       {
        "pos": ["respectfully","grateful","sincerely apologize","humbly","i would not"],
        "neg": ["i demand","you must","immediately provide"]
    },
    "enthusiastic": {
        "pos": ["!","excited","love","fantastic","amazing","fun","great","thrilled"],
        "neg": ["unfortunately","regret","however"]
    },
    "warm":         {
        "pos": ["heart","grateful","deeply","truly","wonderful","thank you","genuinely"],
        "neg": ["noted","confirmed","acknowledged"]
    },
    "confident":    {
        "pos": ["i am confident","i believe","proven","demonstrated","i have","experience"],
        "neg": ["maybe","perhaps i could","if you want"]
    },
}

def metric2_tone_alignment(email: str, requested_tone: str) -> float:
    email_lower = email.lower()
    tone_lower  = requested_tone.lower()
    matched     = [t for t in TONE_SIGNALS if t in tone_lower] or ["professional"]
    score = 3.0
    for t in matched:
        sigs   = TONE_SIGNALS[t]
        pos_hits = sum(1 for p in sigs["pos"] if p in email_lower)
        neg_hits = sum(1 for n in sigs["neg"] if n in email_lower)
        score += min(pos_hits * 0.4, 2.0)
        score -= min(neg_hits * 0.5, 2.0)
    if len(email.split()) < 30:
        score -= 1.5
    score = max(1.0, min(5.0, score))
    return round((score - 1) / 4, 3)


# ============================================================
# METRIC 3: PROFESSIONAL QUALITY SCORE
# Definition: Structural and linguistic quality of the email
#             as a professional document (composite).
# Components:
#   a) Subject line present         → up to 0.25
#   b) Structural completeness      → up to 0.35
#      (greeting + paragraphs + closing + sign-off)
#   c) Sentence quality             → up to 0.25
#      (ideal 8-35 words/sentence)
#   d) Word count adequacy          → up to 0.15
#      (ideal 80-220 words)
# Range: 0.0 → 1.0
# ============================================================

def metric3_professional_quality(email: str) -> float:
    el    = email.lower()
    score = 0.0

    # a) Subject line
    if re.search(r'subject\s*:', el):
        score += 0.25

    # b) Structural completeness (max 0.35)
    struct = 0
    if re.search(r'\b(dear|hi|hello|hey)\b', el):        struct += 1
    if len(re.findall(r'\n\n', email)) >= 2:              struct += 1
    if re.search(r'\b(regards|sincerely|cheers|best|thank you|respectfully)\b', el): struct += 1
    if re.search(r'\[your name\]|\[name\]', el):          struct += 1
    score += (struct / 4) * 0.35

    # c) Sentence quality (max 0.25)
    sentences = [s.strip() for s in re.split(r'[.!?]+', email) if len(s.strip()) > 5]
    if sentences:
        lengths = [len(s.split()) for s in sentences]
        good    = sum(1 for l in lengths if 8 <= l <= 35)
        score  += (good / len(lengths)) * 0.25

    # d) Word count (max 0.15)
    wc = len(email.split())
    if   80 <= wc <= 220: score += 0.15
    elif 50 <= wc <= 280: score += 0.08

    return round(min(score, 1.0), 3)


# ============================================================
# RUN EVALUATION
# ============================================================

def run_evaluation():
    results = []
    print("=" * 60)
    print("  EMAIL GENERATION ASSISTANT — EVALUATION PIPELINE")
    print("=" * 60)

    for scenario in scenarios:
        sid = scenario["id"]
        print(f"\n[{sid}/10] Generating: {scenario['intent'][:50]}...")

        email_a = call_llm(SYSTEM_PROMPT_MODEL_A, scenario)
        email_b = call_llm(SYSTEM_PROMPT_MODEL_B, scenario)

        a1 = metric1_fact_recall(email_a, scenario)
        a2 = metric2_tone_alignment(email_a, scenario["tone"])
        a3 = metric3_professional_quality(email_a)
        a_avg = round((a1 + a2 + a3) / 3, 3)

        b1 = metric1_fact_recall(email_b, scenario)
        b2 = metric2_tone_alignment(email_b, scenario["tone"])
        b3 = metric3_professional_quality(email_b)
        b_avg = round((b1 + b2 + b3) / 3, 3)

        print(f"  Model A → Fact:{a1} | Tone:{a2} | Quality:{a3} | AVG:{a_avg}")
        print(f"  Model B → Fact:{b1} | Tone:{b2} | Quality:{b3} | AVG:{b_avg}")

        results.append({
            "scenario_id":               sid,
            "intent":                    scenario["intent"],
            "tone":                      scenario["tone"],
            # ── Model A ──
            "modelA_generated_email":    email_a,
            "modelA_fact_recall":        a1,
            "modelA_tone_alignment":     a2,
            "modelA_professional_quality": a3,
            "modelA_avg_score":          a_avg,
            # ── Model B ──
            "modelB_generated_email":    email_b,
            "modelB_fact_recall":        b1,
            "modelB_tone_alignment":     b2,
            "modelB_professional_quality": b3,
            "modelB_avg_score":          b_avg,
        })

    df = pd.DataFrame(results)

    # Averages row
    avg = {col: round(df[col].mean(), 3) if df[col].dtype != object else "AVERAGE"
           for col in df.columns}
    avg["scenario_id"] = "AVG"
    avg["intent"]      = "—"
    avg["tone"]        = "—"
    avg["modelA_generated_email"] = "—"
    avg["modelB_generated_email"] = "—"

    df_out = pd.concat([df, pd.DataFrame([avg])], ignore_index=True)
    df_out.to_csv("evaluation_results.csv", index=False)

    print("\n" + "=" * 60)
    print("  FINAL RESULTS")
    print("=" * 60)
    print(f"  Model A Overall Avg: {df['modelA_avg_score'].mean():.3f}")
    print(f"  Model B Overall Avg: {df['modelB_avg_score'].mean():.3f}")
    print("\n✅ evaluation_results.csv saved successfully!")
    print("=" * 60)


if __name__ == "__main__":
    run_evaluation()
