"""
risk_assessment.py — Indicative severity/risk assessment engine for SafeSpace AI.

Aggregates signals from:
  - selected symptoms (weighted)
  - relationship context flags
  - safety screening results
  - narrative analysis

Returns a RiskResult with level (1–4), label, explanation, and contributing factors.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from symptom_analyzer import compute_symptom_score, get_symptom_by_id

# ── Risk level descriptors ─────────────────────────────────────────────────────

LEVEL_META = {
    1: {
        "label":    "Level 1 — Lower Current Concern",
        "colour":   "#22c55e",   # green
        "emoji":    "🟢",
        "summary":  (
            "The information provided suggests lower levels of current distress or risk. "
            "Psychoeducation, self-awareness, and emotional support are the primary focus."
        ),
        "focus": [
            "Psychoeducation about relationship dynamics",
            "Emotional support and validation",
            "Self-awareness and reflection",
            "Healthy coping strategies",
            "Monitoring and check-in",
        ],
    },
    2: {
        "label":    "Level 2 — Moderate Concern",
        "colour":   "#eab308",   # yellow
        "emoji":    "🟡",
        "summary":  (
            "The information provided indicates moderate emotional distress and/or ongoing problematic "
            "relationship dynamics. Professional counselling and structured support are recommended."
        ),
        "focus": [
            "Professional counselling",
            "Psychological support",
            "Coping strategies",
            "Boundary development",
            "Support network building",
        ],
    },
    3: {
        "label":    "Level 3 — High Concern",
        "colour":   "#f97316",   # orange
        "emoji":    "🟠",
        "summary":  (
            "The information provided indicates significant distress, controlling behaviour, or indicators "
            "that warrant professional assessment. Safety planning is also recommended."
        ),
        "focus": [
            "Professional psychological assessment",
            "Safety planning",
            "Trauma-informed psychological support",
            "Social support activation",
            "Legal information where relevant",
        ],
    },
    4: {
        "label":    "Level 4 — Immediate Safety Concern",
        "colour":   "#ef4444",   # red
        "emoji":    "🔴",
        "summary":  (
            "The information provided indicates immediate safety concerns. "
            "Your safety is the priority. Please reach out to emergency services or a domestic violence "
            "helpline as soon as it is safe to do so."
        ),
        "focus": [
            "Immediate safety",
            "Emergency or crisis support",
            "Safety planning",
            "Local crisis resources",
            "Protective measures",
        ],
    },
}


@dataclass
class RiskResult:
    level: int
    label: str
    colour: str
    emoji: str
    summary: str
    focus_areas: list[str]
    score: float
    contributing_factors: list[str]
    protective_factors: list[str]
    explanation: str


def _build_explanation(factors: list[str], level: int) -> str:
    if not factors:
        return "No strong risk indicators were identified based on the information provided."
    lines = ["The following indicators contributed to this assessment:\n"]
    for f in factors:
        lines.append(f"• {f}")
    lines.append(
        f"\nThis places the current assessment at {LEVEL_META[level]['emoji']} {LEVEL_META[level]['label']}."
    )
    lines.append(
        "\nThis is an indicative result for educational and support purposes — "
        "it is not a clinical diagnosis or a prediction of future events."
    )
    return "\n".join(lines)


def assess_risk(
    selected_symptoms: list[str],
    relationship_type: str,
    relationship_status: str,
    living_together: bool,
    children_involved: bool,
    custody_concerns: bool,
    financial_dependence: bool,
    currently_safe: bool,
    safety_is_immediate_crisis: bool,
    safety_is_high_risk: bool,
    safety_flagged: list[str],
    narrative: str = "",
) -> RiskResult:
    """
    Compute the risk level from the aggregated signals.
    Returns a fully populated RiskResult.
    """
    factors: list[str] = []
    protective: list[str] = []
    score = 0.0

    # ── Hard override: immediate safety concern ────────────────────────────────
    if safety_is_immediate_crisis:
        factors.append("Immediate safety concern identified")
        return RiskResult(
            level=4,
            label=LEVEL_META[4]["label"],
            colour=LEVEL_META[4]["colour"],
            emoji=LEVEL_META[4]["emoji"],
            summary=LEVEL_META[4]["summary"],
            focus_areas=LEVEL_META[4]["focus"],
            score=10.0,
            contributing_factors=factors,
            protective_factors=protective,
            explanation=_build_explanation(factors, 4),
        )

    # ── Symptom score ──────────────────────────────────────────────────────────
    sym_score = compute_symptom_score(selected_symptoms)
    score += sym_score

    # Categorise selected symptoms into factors
    physical_safety_ids = {"physical_violence", "threat_physical", "sexual_abuse", "fear_harm"}
    coercive_ids = {"coercive_control", "isolation", "financial_control", "threats", "monitoring",
                    "intimidation", "manipulation", "gaslighting", "blame_shifting"}
    trauma_ids = {"nightmares", "sleep_disturb", "hypervigilance", "avoidance",
                  "intrusive_mem", "emotional_react", "concentration"}

    has_physical = bool(set(selected_symptoms) & physical_safety_ids)
    has_coercive = bool(set(selected_symptoms) & coercive_ids)
    has_trauma = bool(set(selected_symptoms) & trauma_ids)

    if has_physical:
        factors.append("Physical or sexual safety concerns reported")
        score += 2.5

    if has_coercive:
        coercive_present = [
            get_symptom_by_id(sid).label
            for sid in selected_symptoms
            if sid in coercive_ids
        ]
        factors.append(
            "Coercive or controlling behaviours reported: "
            + ", ".join(coercive_present[:4])
        )
        score += 1.5

    if has_trauma:
        factors.append("Trauma-related symptoms reported (sleep, hypervigilance, intrusive memories, etc.)")
        score += 0.5

    emotional_count = sum(
        1 for sid in selected_symptoms
        if (s := get_symptom_by_id(sid)) and s.category == "Emotional/Cognitive"
    )
    if emotional_count >= 3:
        factors.append(f"{emotional_count} significant emotional/cognitive symptoms reported")
        score += 0.5

    # ── Context flags ──────────────────────────────────────────────────────────
    if safety_is_high_risk:
        factors.append("High-risk safety indicators identified during screening")
        score += 1.5

    if "threats" in safety_flagged:
        factors.append("Explicit threats reported")
        score += 1.0

    if living_together and has_coercive:
        factors.append("Currently living with person engaging in controlling behaviour")
        score += 1.0

    if living_together and has_physical:
        factors.append("Currently living with person where physical safety concerns exist")
        score += 1.5

    if children_involved:
        factors.append("Children are involved in the situation")
        score += 0.5
        if custody_concerns:
            factors.append("Custody or child-related threats reported")
            score += 0.5

    if financial_dependence:
        factors.append("Financial dependence on the person of concern")
        score += 0.5

    if not currently_safe:
        factors.append("User reports not currently feeling safe")
        score += 2.0

    if relationship_status == "current":
        factors.append("The relationship is currently ongoing")
        score += 0.3

    # ── Protective factors ─────────────────────────────────────────────────────
    if relationship_status == "ended":
        protective.append("The relationship has ended")
    if not living_together:
        protective.append("No longer living with the person of concern")
    if not financial_dependence:
        protective.append("No reported financial dependence")
    if currently_safe:
        protective.append("User reports currently feeling safe")

    # ── Determine level ────────────────────────────────────────────────────────
    if score < 3.0:
        level = 1
    elif score < 5.5:
        level = 2
    elif score < 8.0:
        level = 3
    else:
        level = 4

    if not factors:
        factors.append("Limited information provided — result reflects minimal reported indicators")

    meta = LEVEL_META[level]
    return RiskResult(
        level=level,
        label=meta["label"],
        colour=meta["colour"],
        emoji=meta["emoji"],
        summary=meta["summary"],
        focus_areas=meta["focus"],
        score=round(min(score, 10.0), 2),
        contributing_factors=factors,
        protective_factors=protective,
        explanation=_build_explanation(factors, level),
    )
