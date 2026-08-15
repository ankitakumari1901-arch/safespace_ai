"""
recommendation_engine.py — Personalised support pathway and recommendations.

Generates tailored recommendations and a structured therapeutic pathway
based on the user's risk level, symptoms, and context.
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class Recommendation:
    id: str
    title: str
    description: str
    priority: int   # 1 = highest


@dataclass
class TherapeuticPhase:
    number: int
    title: str
    focus: list[str]
    rationale: str


THERAPEUTIC_PHASES = [
    TherapeuticPhase(
        1, "Phase 1 — Safety & Stabilisation",
        [
            "Grounding techniques for managing distress",
            "Emotional regulation strategies",
            "Safety planning (if relevant)",
            "Identifying and activating support systems",
            "Establishing a sense of safety in daily life",
        ],
        "Before any deeper work, it is important to feel physically and emotionally safe. "
        "This phase focuses on stabilising your day-to-day experience.",
    ),
    TherapeuticPhase(
        2, "Phase 2 — Cognitive Work",
        [
            "Exploring and challenging self-blame and guilt",
            "Understanding shame responses",
            "Identifying and examining unhelpful beliefs about yourself",
            "Psychoeducation about trauma responses",
            "Distinguishing accurate self-reflection from internalised criticism",
        ],
        "This phase addresses the cognitive patterns — particularly self-blame, guilt, and shame — "
        "that often develop in response to abusive or controlling relationships.",
    ),
    TherapeuticPhase(
        3, "Phase 3 — Boundary Development",
        [
            "Recognising what healthy and unhealthy boundaries look like",
            "Understanding your right to set limits",
            "Practising establishing boundaries",
            "Maintaining boundaries under pressure",
            "Managing guilt or fear around boundary-setting",
        ],
        "Developing and maintaining boundaries is a skill that can be learned and practised. "
        "This phase focuses on building that capacity.",
    ),
    TherapeuticPhase(
        4, "Phase 4 — Rebuilding Self-Efficacy",
        [
            "Reconnecting with your own values and identity",
            "Building autonomy and confidence in decision-making",
            "Trusting your own perceptions and judgements",
            "Rediscovering personal strengths",
            "Setting goals and pursuing activities that reinforce identity",
        ],
        "Controlling and abusive dynamics often erode self-confidence and a sense of identity. "
        "This phase focuses on rebuilding who you are and your trust in yourself.",
    ),
    TherapeuticPhase(
        5, "Phase 5 — Interpersonal Work, Integration & Future Prevention",
        [
            "Exploring patterns in relationships",
            "Building skills for healthy interpersonal connections",
            "Understanding future risk awareness",
            "Developing strategies to prevent re-entry into harmful dynamics",
            "Integrating learning into an ongoing, sustainable recovery",
        ],
        "This final phase focuses on the broader picture — how the experiences fit into your life story, "
        "and how to move forward with confidence and resilience.",
    ),
]


_ALL_RECOMMENDATIONS = [
    Recommendation(
        "psychoeducation", "Psychoeducation",
        "Learning about narcissistic, emotional, and coercive abuse dynamics — including gaslighting, "
        "trauma bonding, and coercive control — can help make sense of confusing experiences and reduce self-blame.",
        priority=3,
    ),
    Recommendation(
        "counselling", "Counselling / Talking Therapy",
        "Individual counselling with a therapist familiar with relationship abuse and coercive control "
        "can provide a safe space to process experiences, build coping strategies, and plan next steps.",
        priority=2,
    ),
    Recommendation(
        "trauma_therapy", "Trauma-Informed Psychological Therapy",
        "For significant trauma responses, evidence-based therapies such as Trauma-Focused CBT, "
        "EMDR, or Somatic therapy delivered by a qualified professional are recommended.",
        priority=2,
    ),
    Recommendation(
        "professional_assessment", "Professional Psychological Assessment",
        "A formal assessment by a psychologist or mental health professional can clarify what you "
        "are experiencing and guide appropriate treatment.",
        priority=1,
    ),
    Recommendation(
        "safety_planning", "Safety Planning",
        "Working with a professional or specialist service to develop a personalised safety plan — "
        "including what to do in an emergency, safe communication strategies, and key contacts.",
        priority=1,
    ),
    Recommendation(
        "social_support", "Social Support Network",
        "Re-connecting with trusted friends, family, or peer support groups can help reduce isolation "
        "and provide practical and emotional support.",
        priority=3,
    ),
    Recommendation(
        "legal_info", "Legal Information Pathway",
        "Understanding your legal rights and options (including protective orders, evidence-gathering, "
        "and legal processes) may be relevant given the reported experiences.",
        priority=2,
    ),
    Recommendation(
        "child_custody", "Child and Custody Support",
        "If children are involved, specialist advice from family law professionals and child welfare services "
        "may be important to ensure both your safety and theirs.",
        priority=1,
    ),
    Recommendation(
        "urgent_support", "Urgent Professional / Emergency Support",
        "Given the level of concern identified, please contact a domestic violence helpline, "
        "crisis service, or emergency services as soon as it is safe to do so.",
        priority=1,
    ),
    Recommendation(
        "financial_support", "Financial Independence Support",
        "Accessing advice about financial independence, benefits, and housing can increase "
        "your practical options and reduce vulnerability.",
        priority=2,
    ),
]


def generate_recommendations(
    risk_level: int,
    selected_symptoms: list[str],
    children_involved: bool,
    custody_concerns: bool,
    financial_dependence: bool,
    safety_is_crisis: bool,
    safety_is_high: bool,
    safety_flagged: list[str],
    relationship_status: str,
) -> list[Recommendation]:
    """Return a prioritised, personalised list of recommendations."""
    recs: list[str] = []   # IDs

    physical_ids = {"physical_violence", "threat_physical", "sexual_abuse", "fear_harm"}
    coercive_ids = {"coercive_control", "isolation", "manipulation", "gaslighting",
                    "blame_shifting", "threats", "intimidation"}
    trauma_ids = {"nightmares", "hypervigilance", "intrusive_mem", "emotional_react",
                  "sleep_disturb", "avoidance"}

    has_physical = bool(set(selected_symptoms) & physical_ids)
    has_coercive = bool(set(selected_symptoms) & coercive_ids)
    has_trauma = bool(set(selected_symptoms) & trauma_ids)

    # Level 4 / crisis
    if risk_level == 4 or safety_is_crisis:
        recs.extend(["urgent_support", "safety_planning"])

    # Level 3+
    if risk_level >= 3:
        recs.append("professional_assessment")
        if has_physical or "threats_made" in safety_flagged:
            recs.append("safety_planning")

    # Level 2+
    if risk_level >= 2:
        recs.append("counselling")

    # Trauma symptoms
    if has_trauma and risk_level >= 2:
        recs.append("trauma_therapy")

    # Level 1 — always at minimum psychoeducation
    recs.append("psychoeducation")

    # Coercive / legal
    if has_coercive or has_physical:
        recs.append("legal_info")

    # Children
    if children_involved:
        recs.append("child_custody")

    # Financial
    if financial_dependence:
        recs.append("financial_support")

    # Social isolation
    if "isolation" in selected_symptoms:
        recs.append("social_support")
    elif risk_level >= 2:
        recs.append("social_support")

    # De-duplicate while preserving order
    seen = set()
    unique_ids = []
    for rid in recs:
        if rid not in seen:
            seen.add(rid)
            unique_ids.append(rid)

    # Map to objects, sort by priority
    rec_map = {r.id: r for r in _ALL_RECOMMENDATIONS}
    result = [rec_map[rid] for rid in unique_ids if rid in rec_map]
    result.sort(key=lambda r: r.priority)
    return result


def get_therapeutic_pathway(
    risk_level: int,
    selected_symptoms: list[str],
) -> list[TherapeuticPhase]:
    """Return the full therapeutic pathway; mark especially relevant phases."""
    # For now return all phases for level 2+, abbreviated for level 1
    if risk_level == 1:
        return THERAPEUTIC_PHASES[:2]
    return THERAPEUTIC_PHASES


LEGAL_TOPICS = [
    {
        "id": "protective_orders",
        "title": "Protective / Restraining Orders",
        "description": (
            "In many jurisdictions you can apply for a legal order that restricts an abusive person from "
            "contacting or approaching you. This is often available without needing a criminal conviction. "
            "Contact a local legal aid service or domestic violence organisation for guidance in your country."
        ),
        "relevant_symptoms": {"threats", "coercive_control", "physical_violence", "threat_physical"},
    },
    {
        "id": "coercive_control_law",
        "title": "Coercive Control Legislation",
        "description": (
            "A number of countries (including the UK, Ireland, Scotland, Australia, and others) have specific "
            "criminal offences related to coercive and controlling behaviour in intimate relationships. "
            "This may apply even without physical violence."
        ),
        "relevant_symptoms": {"coercive_control", "isolation", "financial_control", "monitoring"},
    },
    {
        "id": "evidence",
        "title": "Documenting Evidence",
        "description": (
            "Keeping a private, contemporaneous record of incidents (dates, times, what was said or done) "
            "can be important if legal action becomes appropriate. Store records safely and privately."
        ),
        "relevant_symptoms": {"threats", "coercive_control", "physical_violence", "gaslighting"},
    },
    {
        "id": "child_arrangements",
        "title": "Child Arrangements and Custody",
        "description": (
            "Where children are involved, family court processes can establish legally binding arrangements "
            "about where children live and how contact is managed. In cases involving abuse, courts consider "
            "the safety of both you and the children."
        ),
        "relevant_symptoms": set(),   # shown when children_involved
    },
    {
        "id": "financial_rights",
        "title": "Financial Rights and Protection",
        "description": (
            "Financial abuse (controlling money, running up debts in your name, preventing you from working) "
            "may have legal remedies including emergency financial orders or protections during separation. "
            "Contact a legal aid service or citizens advice bureau."
        ),
        "relevant_symptoms": {"financial_control"},
    },
    {
        "id": "stalking_harassment",
        "title": "Stalking and Harassment",
        "description": (
            "Stalking and harassment are criminal offences in most jurisdictions. This can include repeated "
            "unwanted contact, monitoring your location, showing up uninvited, and online harassment."
        ),
        "relevant_symptoms": {"monitoring", "threats"},
    },
]


def get_relevant_legal_topics(
    selected_symptoms: list[str],
    children_involved: bool,
) -> list[dict]:
    """Return the legal topics relevant to the user's situation."""
    relevant = []
    sym_set = set(selected_symptoms)
    for topic in LEGAL_TOPICS:
        if topic["id"] == "child_arrangements" and children_involved:
            relevant.append(topic)
        elif topic["relevant_symptoms"] & sym_set:
            relevant.append(topic)
    return relevant
