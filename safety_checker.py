"""
safety_checker.py — Immediate safety screening for SafeSpace AI.

Evaluates safety-related flags from user responses and narrative text
and returns a structured safety assessment.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field

SAFETY_INDICATORS = [
    {
        "id": "immediate_threat",
        "label": "There is an immediate threat of serious harm",
        "keywords": ["going to hurt me", "will kill me", "is going to kill", "in danger right now",
                     "immediate danger", "going to attack", "coming after me"],
        "severity": "critical",
    },
    {
        "id": "physical_violence_now",
        "label": "I am currently experiencing physical violence",
        "keywords": ["hitting me now", "beating me", "physically attacking", "currently hitting",
                     "physically hurting me now"],
        "severity": "critical",
    },
    {
        "id": "sexual_violence",
        "label": "I am experiencing or have experienced sexual violence",
        "keywords": ["sexually assault", "rape", "sexual violence", "sexually abuse", "forced sex",
                     "non-consensual"],
        "severity": "critical",
    },
    {
        "id": "threats_made",
        "label": "I have received explicit threats",
        "keywords": ["threatened me", "threatened to hurt", "threatened to kill", "made threats",
                     "explicit threat", "said they would hurt"],
        "severity": "high",
    },
    {
        "id": "severe_coercion",
        "label": "I am being prevented from leaving or seeking help",
        "keywords": ["won't let me leave", "locked in", "trapped", "can't leave", "prevented from leaving",
                     "not allowed to go"],
        "severity": "high",
    },
    {
        "id": "fear_safety",
        "label": "I fear for my personal safety",
        "keywords": ["fear for my safety", "afraid for my life", "scared for my life", "not safe",
                     "unsafe at home", "afraid to go home"],
        "severity": "high",
    },
    {
        "id": "child_safety",
        "label": "I have concerns about child safety",
        "keywords": ["children are in danger", "child is unsafe", "hurting my children", "hurt my child",
                     "children not safe", "child abuse", "children at risk"],
        "severity": "high",
    },
    {
        "id": "weapon",
        "label": "A weapon has been used or threatened",
        "keywords": ["weapon", "knife", "gun", "firearm", "armed", "threatened with a weapon"],
        "severity": "critical",
    },
    {
        "id": "escalating",
        "label": "The situation has been escalating recently",
        "keywords": ["getting worse", "escalating", "more violent", "more aggressive", "increasingly dangerous"],
        "severity": "moderate",
    },
    {
        "id": "strangulation",
        "label": "Strangulation or choking has occurred",
        "keywords": ["choked me", "strangled", "strangulation", "hands around my neck"],
        "severity": "critical",
    },
]


@dataclass
class SafetyAssessment:
    is_immediate_crisis: bool = False
    is_high_risk: bool = False
    flagged_indicators: list[str] = field(default_factory=list)  # indicator IDs
    user_checked_flags: list[str] = field(default_factory=list)  # IDs checked by user
    narrative_flags: list[str] = field(default_factory=list)
    priority_message: str = ""
    resources_needed: list[str] = field(default_factory=list)


def screen_narrative(text: str) -> list[str]:
    """Return list of safety indicator IDs found in narrative text."""
    found = []
    norm = text.lower()
    for ind in SAFETY_INDICATORS:
        for kw in ind["keywords"]:
            if re.search(re.escape(kw), norm):
                found.append(ind["id"])
                break
    return found


def evaluate_safety(
    user_checked: list[str],
    narrative_flags: list[str],
    currently_safe: bool,
) -> SafetyAssessment:
    """Combine user-checked flags and narrative flags into a safety assessment."""
    all_flagged = list(set(user_checked + narrative_flags))

    critical_ids = {i["id"] for i in SAFETY_INDICATORS if i["severity"] == "critical"}
    high_ids = {i["id"] for i in SAFETY_INDICATORS if i["severity"] == "high"}

    is_critical = bool(set(all_flagged) & critical_ids)
    is_high = bool(set(all_flagged) & high_ids)

    if not currently_safe:
        is_critical = True

    resources: list[str] = []
    if is_critical:
        resources = [
            "Emergency services (e.g. 999 / 911 / 112)",
            "Domestic violence hotline",
            "Local shelter or refuge",
            "Trusted person who can assist immediately",
        ]
        message = (
            "Your safety is the immediate priority. "
            "Please reach out to emergency services or a trusted person if you are in immediate danger. "
            "You do not need to face this alone."
        )
    elif is_high:
        resources = [
            "Domestic violence helpline",
            "Local support organisation",
            "Legal advice service",
        ]
        message = (
            "There are indicators suggesting your situation may involve significant risk. "
            "Please consider contacting a support service as soon as you feel safe to do so."
        )
    else:
        message = (
            "No immediate crisis indicators were identified at this time. "
            "Please continue at your own pace."
        )

    return SafetyAssessment(
        is_immediate_crisis=is_critical,
        is_high_risk=is_high or is_critical,
        flagged_indicators=all_flagged,
        user_checked_flags=user_checked,
        narrative_flags=narrative_flags,
        priority_message=message,
        resources_needed=resources,
    )


def get_all_indicators() -> list[dict]:
    return SAFETY_INDICATORS
