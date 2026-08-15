"""
case_formulation.py — Preliminary AI-assisted case formulation generator.

Generates a 4P formulation (Predisposing, Precipitating, Perpetuating, Protective)
from the user's actual information.  All outputs are clearly labelled as
educational hypotheses, not clinical diagnoses.
"""
from __future__ import annotations
from dataclasses import dataclass, field

@dataclass
class CaseFormulation:
    predisposing: list[str] = field(default_factory=list)
    precipitating: list[str] = field(default_factory=list)
    perpetuating: list[str] = field(default_factory=list)
    protective: list[str] = field(default_factory=list)
    summary: str = ""
    disclaimer: str = (
        "AI-generated preliminary formulation for educational and support purposes — "
        "not a formal clinical formulation. Actual therapy must be individualised by a qualified professional."
    )


def generate_formulation(
    narrative: str,
    selected_symptoms: list[str],
    relationship_type: str,
    relationship_status: str,
    living_together: bool,
    children_involved: bool,
    custody_concerns: bool,
    financial_dependence: bool,
    currently_safe: bool,
    risk_level: int,
    safety_flagged: list[str],
) -> CaseFormulation:
    """Generate a preliminary 4P case formulation from the provided information."""

    predisposing: list[str] = []
    precipitating: list[str] = []
    perpetuating: list[str] = []
    protective: list[str] = []

    # ── Predisposing — background vulnerability factors (AI-hypothesised) ──────
    predisposing.append(
        "[Hypothesis] Individuals who have experienced controlling or invalidating relationships "
        "may develop reduced confidence in their own perceptions and judgements."
    )
    if "self_doubt" in selected_symptoms or "trust_perception" in selected_symptoms:
        predisposing.append(
            "[User-reported] Reported difficulty trusting own perception and self-doubt, "
            "which may reflect earlier experiences of invalidation."
        )
    if "anxiety" in selected_symptoms or "fear" in selected_symptoms:
        predisposing.append(
            "[User-reported] Anxiety and/or fear reported, which may have been present before "
            "or developed in response to the current or prior relationship."
        )
    predisposing.append(
        "[Hypothesis] Relationship scripts and attachment patterns formed in earlier life "
        "may influence the current relationship dynamic."
    )

    # ── Precipitating — what triggered current difficulties ───────────────────
    rel_map = {
        "romantic_partner": "romantic partner",
        "husband": "husband",
        "wife": "wife",
        "former_partner": "former partner",
        "parent": "parent",
        "mother": "mother",
        "father": "father",
        "other": "a close person",
    }
    rel_label = rel_map.get(relationship_type, "a person in a close relationship")

    precipitating.append(
        f"[User-reported] The situation involves a {rel_label} "
        f"({'currently ongoing' if relationship_status == 'current' else 'now ended'} relationship)."
    )

    coercive_ids = {"gaslighting", "blame_shifting", "coercive_control", "manipulation",
                    "intimidation", "isolation", "financial_control", "threats", "monitoring"}
    physical_ids = {"physical_violence", "threat_physical", "sexual_abuse", "fear_harm"}

    present_coercive = list(set(selected_symptoms) & coercive_ids)
    present_physical = list(set(selected_symptoms) & physical_ids)

    if present_coercive:
        from symptom_analyzer import get_symptom_by_id
        labels = [get_symptom_by_id(s).label for s in present_coercive if get_symptom_by_id(s)]
        precipitating.append(
            "[User-reported] Controlling and/or emotionally abusive behaviours reported, including: "
            + ", ".join(labels[:5]) + "."
        )

    if present_physical:
        from symptom_analyzer import get_symptom_by_id
        labels = [get_symptom_by_id(s).label for s in present_physical if get_symptom_by_id(s)]
        precipitating.append(
            "[User-reported] Physical or sexual safety concerns reported: "
            + ", ".join(labels) + "."
        )

    if children_involved:
        precipitating.append(
            "[User-reported] Children are involved, which adds complexity and may have increased distress."
        )
        if custody_concerns:
            precipitating.append(
                "[User-reported] Custody-related concerns or threats reported, which may be an additional stressor."
            )

    if financial_dependence:
        precipitating.append(
            "[User-reported] Financial dependence on the person of concern may limit perceived options."
        )

    # ── Perpetuating — what is maintaining the current difficulties ────────────
    if living_together:
        perpetuating.append(
            "[User-reported] Currently living with the person of concern, which maintains ongoing exposure."
        )
    if relationship_status == "current":
        perpetuating.append(
            "[User-reported] The relationship is currently ongoing, maintaining continued exposure to the reported dynamics."
        )
    if "self_doubt" in selected_symptoms or "trust_perception" in selected_symptoms:
        perpetuating.append(
            "[User-reported] Self-doubt and difficulty trusting own perception may make it harder to act on concerns."
        )
    if "guilt" in selected_symptoms or "responsibility" in selected_symptoms:
        perpetuating.append(
            "[User-reported] Feelings of guilt and responsibility for the relationship may perpetuate the situation."
        )
    if "fear_leaving" in selected_symptoms:
        perpetuating.append(
            "[User-reported] Fear of leaving is a significant barrier to change."
        )
    if "isolation" in selected_symptoms:
        perpetuating.append(
            "[User-reported] Social isolation may reduce access to support and alternative perspectives."
        )
    if financial_dependence:
        perpetuating.append(
            "[User-reported] Financial dependence constrains practical options."
        )
    if "persistent_attach" in selected_symptoms:
        perpetuating.append(
            "[User-reported] Persistent emotional attachment to the person of concern may make disengagement more difficult."
        )

    trauma_ids = {"nightmares", "hypervigilance", "intrusive_mem", "emotional_react", "avoidance"}
    if set(selected_symptoms) & trauma_ids:
        perpetuating.append(
            "[User-reported] Trauma-related symptoms (hypervigilance, intrusive memories, avoidance) "
            "may maintain ongoing distress."
        )

    if not perpetuating:
        perpetuating.append(
            "[Hypothesis] Factors maintaining the current difficulties will become clearer "
            "through therapeutic exploration."
        )

    # ── Protective — strengths and resources ──────────────────────────────────
    if relationship_status == "ended":
        protective.append("[User-reported] The relationship has ended.")
    if not living_together:
        protective.append("[User-reported] No longer living with the person of concern.")
    if currently_safe:
        protective.append("[User-reported] Currently feeling physically safe.")
    if not financial_dependence:
        protective.append("[User-reported] No financial dependence reported.")
    protective.append(
        "[User action] Seeking information and support — engaging with this resource demonstrates "
        "self-awareness and a desire for change."
    )
    protective.append(
        "[Hypothesis] Resilience and the capacity to reflect are important protective factors "
        "that will support recovery."
    )

    # ── Summary ────────────────────────────────────────────────────────────────
    level_descriptions = {
        1: "lower levels of current distress",
        2: "moderate emotional distress",
        3: "significant distress and risk indicators",
        4: "immediate safety concerns",
    }
    summary = (
        f"This preliminary formulation reflects {level_descriptions.get(risk_level, 'reported experiences')} "
        f"in the context of a relationship with a {rel_label}. "
        f"The reported experiences suggest a pattern of {'controlling and emotionally abusive behaviours' if present_coercive else 'interpersonal difficulties'}. "
        f"Multiple factors appear to be maintaining the current situation, and several protective factors "
        f"are present that can support recovery."
    )

    return CaseFormulation(
        predisposing=predisposing,
        precipitating=precipitating,
        perpetuating=perpetuating,
        protective=protective,
        summary=summary,
    )
