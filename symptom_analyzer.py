"""
symptom_analyzer.py — NLP-based symptom suggestion from free-text narrative.

Uses keyword / phrase matching (no external model dependency) to suggest
relevant symptoms from the user's narrative.  Selected symptoms are stored
in session state and drive the downstream risk engine.
"""
from __future__ import annotations
import re
from typing import NamedTuple

# ── Symptom catalogue ──────────────────────────────────────────────────────────

class Symptom(NamedTuple):
    id: str
    label: str
    category: str
    keywords: list[str]      # lower-case trigger phrases
    weight: float            # contribution to risk score (0–1)

SYMPTOM_CATALOGUE: list[Symptom] = [
    # ── Emotional / Cognitive ──────────────────────────────────────────────────
    Symptom("self_doubt",       "Self-doubt",                          "Emotional/Cognitive",
            ["doubt myself", "second-guess", "second guess", "unsure of myself", "question myself", "doubting myself"], 0.4),
    Symptom("guilt",            "Excessive guilt",                     "Emotional/Cognitive",
            ["feel guilty", "my fault", "blame myself", "blaming myself", "feel responsible", "always my fault"], 0.5),
    Symptom("shame",            "Shame",                               "Emotional/Cognitive",
            ["ashamed", "shame", "humiliated", "embarrassed", "worthless"], 0.5),
    Symptom("anxiety",          "Anxiety",                             "Emotional/Cognitive",
            ["anxious", "anxiety", "nervous", "panic", "on edge", "worried", "dread", "apprehensive"], 0.4),
    Symptom("fear",             "Fear",                                "Emotional/Cognitive",
            ["afraid", "scared", "terrified", "fear", "frightened", "petrified"], 0.6),
    Symptom("emotional_dysreg", "Emotional dysregulation",             "Emotional/Cognitive",
            ["can't control my emotions", "emotional outbursts", "overwhelmed", "break down", "crying all the time"], 0.4),
    Symptom("low_confidence",   "Loss of confidence",                  "Emotional/Cognitive",
            ["lost confidence", "no confidence", "feel stupid", "feel useless", "feel like nothing"], 0.4),
    Symptom("decision_diff",    "Difficulty making decisions",         "Emotional/Cognitive",
            ["can't decide", "difficulty making decisions", "hard to decide", "paralysed", "indecisive", "can't make decisions"], 0.4),
    Symptom("responsibility",   "Feeling responsible for the relationship", "Emotional/Cognitive",
            ["responsible for", "my responsibility", "my job to fix", "keep the peace", "walk on eggshells"], 0.5),
    Symptom("trust_perception", "Difficulty trusting own perception",  "Emotional/Cognitive",
            ["doubt my perception", "reality", "am i overreacting", "am i crazy", "crazy", "making things up", "imagining things"], 0.6),

    # ── Abuse-Related Patterns ─────────────────────────────────────────────────
    Symptom("gaslighting",      "Gaslighting",                         "Abuse-Related Patterns",
            ["gaslight", "told me i'm crazy", "told me i was crazy", "deny what happened", "deny what they did",
             "make me feel crazy", "question my memory", "never happened", "didn't happen"], 0.7),
    Symptom("blame_shifting",   "Blame shifting",                      "Abuse-Related Patterns",
            ["everything is my fault", "always my fault", "twist everything", "turn it around", "blame me for",
             "my fault whenever", "blames me for everything"], 0.6),
    Symptom("devaluation",      "Devaluation",                         "Abuse-Related Patterns",
            ["worthless", "useless", "stupid", "pathetic", "inferior", "nothing", "put me down", "criticise me",
             "criticize me", "belittle", "humiliate me"], 0.6),
    Symptom("love_bombing",     "Love bombing / devaluation cycle",    "Abuse-Related Patterns",
            ["love bomb", "hot and cold", "idealise", "idealize", "pedestal", "perfect then horrible",
             "amazing then mean", "cycle of", "pattern of"], 0.5),
    Symptom("silent_treatment", "Silent treatment",                    "Abuse-Related Patterns",
            ["silent treatment", "ignoring me", "ignore me", "stonewalling", "refuse to speak", "won't talk to me"], 0.5),
    Symptom("manipulation",     "Manipulation",                        "Abuse-Related Patterns",
            ["manipulate", "manipulation", "twisted", "playing games", "mind games", "uses against me"], 0.7),
    Symptom("intimidation",     "Intimidation",                        "Abuse-Related Patterns",
            ["intimidate", "intimidation", "threaten", "threatening", "threaten to", "scare me", "looming",
             "aggressive body language"], 0.7),
    Symptom("coercive_control", "Coercive control",                    "Abuse-Related Patterns",
            ["control", "controlling", "coercive", "monitors", "checks my phone", "tracks me", "can't leave",
             "won't let me", "not allowed", "permission", "dictate"], 0.8),
    Symptom("isolation",        "Isolation",                           "Abuse-Related Patterns",
            ["isolat", "cut off from friends", "cut off from family", "not allowed to see", "keeps me away",
             "no friends", "no family", "alone"], 0.7),
    Symptom("financial_control","Financial control",                   "Abuse-Related Patterns",
            ["financial control", "controls the money", "controls money", "no access to money", "no money of my own",
             "economic abuse", "financial abuse", "allowance"], 0.7),
    Symptom("threats",          "Threats",                             "Abuse-Related Patterns",
            ["threaten", "threatened", "threats", "take the children", "take my kids", "kill me", "hurt me",
             "destroy me", "ruin me", "report me"], 0.8),
    Symptom("monitoring",       "Excessive monitoring",                "Abuse-Related Patterns",
            ["tracks my location", "checks my messages", "reads my texts", "spy", "spying", "surveillance",
             "monitors everything", "check my phone", "go through my phone"], 0.7),

    # ── Trauma-Related ─────────────────────────────────────────────────────────
    Symptom("nightmares",       "Nightmares",                          "Trauma-Related",
            ["nightmares", "bad dreams", "wake up screaming", "wake up frightened"], 0.5),
    Symptom("sleep_disturb",    "Sleep disturbance",                   "Trauma-Related",
            ["can't sleep", "insomnia", "sleep problems", "not sleeping", "wake up at night", "disturbed sleep"], 0.4),
    Symptom("hypervigilance",   "Hypervigilance",                      "Trauma-Related",
            ["hypervigilant", "always on guard", "jumpy", "startle", "always alert", "scanning", "tense all the time"], 0.5),
    Symptom("avoidance",        "Avoidance",                           "Trauma-Related",
            ["avoid", "avoiding", "stay away from", "can't go near", "triggers", "reminded of"], 0.4),
    Symptom("intrusive_mem",    "Intrusive memories",                  "Trauma-Related",
            ["intrusive", "flashback", "flash back", "keep remembering", "can't stop thinking about",
             "reliving", "memories come back"], 0.5),
    Symptom("emotional_react",  "Emotional reactivity",                "Trauma-Related",
            ["overreact", "triggered", "snap", "react badly", "react strongly", "intense reactions"], 0.4),
    Symptom("concentration",    "Difficulty concentrating",            "Trauma-Related",
            ["can't concentrate", "difficulty concentrating", "can't focus", "foggy", "brain fog", "forgetful"], 0.4),

    # ── Physical / Sexual Safety ───────────────────────────────────────────────
    Symptom("physical_violence","Physical violence",                   "Physical/Sexual Safety",
            ["hit me", "hits me", "pushed me", "shoved", "slapped", "punched", "kicked", "physical violence",
             "physically hurt", "physically abused", "choked", "strangled"], 0.95),
    Symptom("threat_physical",  "Threat of physical violence",        "Physical/Sexual Safety",
            ["threatened to hit", "threatened to hurt", "will hurt me", "threatened to kill", "kill me",
             "fear for my life", "fear for my safety"], 0.9),
    Symptom("sexual_abuse",     "Sexual coercion / abuse",            "Physical/Sexual Safety",
            ["forced me", "sexual", "rape", "sexually abused", "coerced into sex", "pressured into sex",
             "didn't consent", "unwanted sex", "sexual violence"], 0.95),
    Symptom("fear_harm",        "Fear of physical harm",              "Physical/Sexual Safety",
            ["afraid they will hurt me", "scared they will hurt me", "fear of being hurt", "not safe physically"], 0.85),

    # ── Post-Relationship Difficulties ────────────────────────────────────────
    Symptom("boundary_estab",   "Difficulty establishing boundaries", "Post-Relationship",
            ["can't set boundaries", "hard to set boundaries", "don't know how to say no", "difficulty saying no"], 0.4),
    Symptom("boundary_maint",   "Difficulty maintaining boundaries",  "Post-Relationship",
            ["can't maintain", "keep giving in", "boundaries collapse", "can't hold boundaries"], 0.4),
    Symptom("fear_leaving",     "Fear of leaving",                    "Post-Relationship",
            ["afraid to leave", "scared to leave", "fear of leaving", "can't leave", "too scared to go"], 0.7),
    Symptom("trust_others",     "Difficulty trusting others",         "Post-Relationship",
            ["don't trust anyone", "hard to trust", "trust issues", "struggle to trust", "can't trust people"], 0.4),
    Symptom("new_relationships","Difficulty forming new relationships","Post-Relationship",
            ["can't form relationships", "avoid relationships", "scared of relationships", "don't want a relationship"], 0.4),
    Symptom("persistent_attach","Persistent attachment",              "Post-Relationship",
            ["can't stop thinking about them", "still attached", "miss them", "can't let go", "obsessed", "check their social media"], 0.4),
    Symptom("identity_loss",    "Difficulty rebuilding identity",     "Post-Relationship",
            ["lost myself", "don't know who i am", "lost my identity", "feel empty", "no sense of self", "don't recognise myself"], 0.5),
]

CATEGORY_ORDER = [
    "Emotional/Cognitive",
    "Abuse-Related Patterns",
    "Trauma-Related",
    "Physical/Sexual Safety",
    "Post-Relationship",
]


def _normalise(text: str) -> str:
    return text.lower().replace("\u2019", "'").replace("\u2018", "'")


def analyze_narrative(narrative: str) -> list[str]:
    """
    Return a list of symptom IDs whose keywords match the narrative.
    """
    norm = _normalise(narrative)
    suggested: list[str] = []
    for sym in SYMPTOM_CATALOGUE:
        for kw in sym.keywords:
            if re.search(re.escape(kw), norm):
                suggested.append(sym.id)
                break
    return suggested


def get_symptom_by_id(sid: str) -> Symptom | None:
    for s in SYMPTOM_CATALOGUE:
        if s.id == sid:
            return s
    return None


def get_symptoms_by_category() -> dict[str, list[Symptom]]:
    result: dict[str, list[Symptom]] = {cat: [] for cat in CATEGORY_ORDER}
    for sym in SYMPTOM_CATALOGUE:
        result.setdefault(sym.category, []).append(sym)
    return result


def compute_symptom_score(selected_ids: list[str]) -> float:
    """
    Return a raw weighted score for the selected symptoms (0–10 scale).
    """
    total = sum(
        s.weight for s in SYMPTOM_CATALOGUE if s.id in selected_ids
    )
    return round(min(total, 10.0), 2)
