"""
state_manager.py — Centralised session-state helpers for SafeSpace AI.

All mutable application state lives in st.session_state.
This module provides typed accessors and a canonical reset function.
"""
from __future__ import annotations
import streamlit as st
from typing import Any

# ── Step / page identifiers ────────────────────────────────────────────────────
STEPS = [
    "welcome",          # 0
    "narrative",        # 1  — free-text narrative input
    "context",          # 2  — relationship / contextual questions
    "safety_screen",    # 3  — immediate-safety triage
    "symptoms",         # 4  — symptom / experience selection
    "assessment",       # 5  — severity / risk result
    "formulation",      # 6  — preliminary case formulation
    "pathway",          # 7  — therapeutic / support pathway
    "chatbot",          # 8  — empathetic AI chatbot
]

STEP_LABELS = {
    "welcome":       "Welcome",
    "narrative":     "Your Situation",
    "context":       "Relationship Context",
    "safety_screen": "Immediate Safety",
    "symptoms":      "Experiences",
    "assessment":    "Assessment",
    "formulation":   "Case Formulation",
    "pathway":       "Support Pathway",
    "chatbot":       "SafeSpace Chat",
}

# ── Default / empty state ──────────────────────────────────────────────────────
_DEFAULTS: dict[str, Any] = {
    # navigation
    "current_step": 0,
    # narrative
    "narrative_text": "",
    "narrative_submitted": False,
    # context
    "relationship_type": "",
    "relationship_status": "",
    "living_together": False,
    "children_involved": False,
    "custody_concerns": False,
    "ongoing_contact": False,
    "financial_dependence": False,
    "currently_safe": True,
    "country": "",
    # safety screening
    "immediate_danger": False,
    "safety_flags": [],
    "safety_screened": False,
    # symptoms
    "nlp_suggested_symptoms": [],
    "selected_symptoms": [],
    "symptoms_confirmed": False,
    # assessment
    "risk_level": None,          # 1–4
    "risk_label": "",
    "risk_explanation": "",
    "risk_factors": [],
    "protective_factors": [],
    "assessment_done": False,
    # formulation
    "formulation": {},
    "formulation_done": False,
    # pathway
    "recommendations": [],
    "therapeutic_pathway": [],
    "legal_pathway_relevant": False,
    "pathway_done": False,
    # chatbot
    "chat_history": [],          # list of {"role": "user"|"assistant", "content": str}
    # misc
    "jurisdiction": "",
}


def init_state() -> None:
    """Initialise all keys with defaults if they don't exist yet."""
    for key, value in _DEFAULTS.items():
        if key not in st.session_state:
            if isinstance(value, list):
                st.session_state[key] = list(value)
            elif isinstance(value, dict):
                st.session_state[key] = dict(value)
            else:
                st.session_state[key] = value


def reset_state() -> None:
    """Clear all SafeSpace state and restart from the welcome screen."""
    for key, value in _DEFAULTS.items():
        if isinstance(value, list):
            st.session_state[key] = list(value)
        elif isinstance(value, dict):
            st.session_state[key] = dict(value)
        else:
            st.session_state[key] = value


def go_to(step_name: str) -> None:
    idx = STEPS.index(step_name)
    st.session_state["current_step"] = idx


def next_step() -> None:
    idx = st.session_state["current_step"]
    if idx < len(STEPS) - 1:
        st.session_state["current_step"] = idx + 1


def prev_step() -> None:
    idx = st.session_state["current_step"]
    if idx > 0:
        st.session_state["current_step"] = idx - 1


def current_step_name() -> str:
    return STEPS[st.session_state["current_step"]]


def get(key: str) -> Any:
    return st.session_state.get(key, _DEFAULTS.get(key))


def set_val(key: str, value: Any) -> None:
    st.session_state[key] = value
