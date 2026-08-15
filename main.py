"""
main.py — SafeSpace AI — Primary entry point.

Run with:
    streamlit run main.py

Architecture:
    state_manager.py      — session state helpers
    symptom_analyzer.py   — NLP keyword extraction + symptom catalogue
    safety_checker.py     — immediate safety screening
    risk_assessment.py    — indicative risk/severity engine
    case_formulation.py   — 4P preliminary formulation generator
    recommendation_engine.py — personalised pathways and recommendations
    chatbot.py            — empathetic AI chatbot
    utils.py              — UI helpers, CSS, palette
"""
from __future__ import annotations
import sys
import os

# Ensure the safespace_ai package directory is on the path when running from parent
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st

# ── Module imports ─────────────────────────────────────────────────────────────
import state_manager as sm
import utils as ui
from symptom_analyzer import (
    analyze_narrative,
    get_symptoms_by_category,
    get_symptom_by_id,
    CATEGORY_ORDER,
)
from safety_checker import (
    screen_narrative as scan_narrative_for_safety,
    evaluate_safety,
    get_all_indicators,
)
from risk_assessment import assess_risk, LEVEL_META
from case_formulation import generate_formulation
from recommendation_engine import (
    generate_recommendations,
    get_therapeutic_pathway,
    get_relevant_legal_topics,
)
from chatbot import get_response, get_welcome_message, ChatContext

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SafeSpace AI",
    page_icon="🛡",
    layout="centered",
    initial_sidebar_state="collapsed",
)


# ═══════════════════════════════════════════════════════════════════════════════
# SCREEN RENDERERS
# ═══════════════════════════════════════════════════════════════════════════════

def screen_welcome() -> None:
    ui.section_header(
        "Welcome to SafeSpace AI",
        "A safe, private space to explore and understand your experiences.",
    )
    st.markdown(
        """
        <div class="ss-card">
            <div class="ss-card-title">About this tool</div>
            <p style="margin:0; line-height:1.7; color:#334155;">
            SafeSpace AI is an <strong>academic support tool</strong> designed to help people
            who are experiencing or recovering from emotional, psychological, or coercive abuse.
            It offers empathetic support, early pattern identification, and personalised support pathways.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """<div class="ss-card" style="text-align:center;">
            <div style="font-size:1.6rem;">🔒</div>
            <div class="ss-card-title">Private</div>
            <p style="font-size:0.85rem;color:#4a6080;">Nothing is stored beyond your session.</p>
            </div>""",
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """<div class="ss-card" style="text-align:center;">
            <div style="font-size:1.6rem;">💙</div>
            <div class="ss-card-title">Non-judgmental</div>
            <p style="font-size:0.85rem;color:#4a6080;">All experiences are treated with respect and compassion.</p>
            </div>""",
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """<div class="ss-card" style="text-align:center;">
            <div style="font-size:1.6rem;">🎓</div>
            <div class="ss-card-title">Informational</div>
            <p style="font-size:0.85rem;color:#4a6080;">This is a support tool, not a clinical service.</p>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="ss-alert-info" style="margin-top:0.5rem;">
        <strong>Important:</strong> If you are in immediate danger, please contact emergency services
        (999 / 911 / 112) or a local domestic violence helpline immediately. This tool is not a crisis service.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="ss-card">
            <div class="ss-card-title">What this tool is NOT</div>
            <ul style="color:#334155;margin:0;line-height:1.8;padding-left:1.2rem;">
                <li>Not a clinical diagnostic tool</li>
                <li>Not a replacement for professional mental health, medical, or legal services</li>
                <li>Not an emergency service</li>
                <li>Not a court or legal authority</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    if st.button("Begin Assessment →", type="primary", use_container_width=True):
        sm.next_step()
        st.rerun()


def screen_narrative() -> None:
    ui.section_header(
        "Describe Your Situation",
        "In your own words, please share what you have been experiencing. "
        "There is no right or wrong way to describe it.",
    )
    st.markdown(
        """
        <div class="ss-alert-info">
        <strong>Your privacy:</strong> What you write here is only used within this session
        to help identify relevant experiences and generate a personalised assessment.
        </div>
        """,
        unsafe_allow_html=True,
    )

    narrative = st.text_area(
        "Your situation (in your own words):",
        value=st.session_state.get("narrative_text", ""),
        height=200,
        placeholder=(
            'For example: "My partner constantly tells me that everything is my fault. '
            "Whenever I disagree, they say I'm crazy and threaten to take my children away. "
            'I have started doubting myself and find it hard to make decisions."'
        ),
        key="narrative_input",
    )
    sm.set_val("narrative_text", narrative)

    word_count = len(narrative.split()) if narrative.strip() else 0
    st.caption(f"Word count: {word_count}")

    if word_count < 10 and narrative.strip():
        st.warning("Please share a little more detail to help with the analysis (at least 10 words).")

    col_back, col_space, col_next = st.columns([1, 4, 1])
    with col_back:
        if st.button("← Back", key="nar_back"):
            sm.prev_step()
            st.rerun()
    with col_next:
        btn_label = "Analyse & Continue →"
        if st.button(
            btn_label,
            key="nar_next",
            type="primary",
            disabled=(word_count < 5),
        ):
            if narrative.strip():
                # Run NLP analysis
                suggested = analyze_narrative(narrative)
                sm.set_val("nlp_suggested_symptoms", suggested)
                # Pre-fill selected symptoms with suggestions
                current_selected = st.session_state.get("selected_symptoms", [])
                # Merge without duplicates
                merged = list(set(current_selected) | set(suggested))
                sm.set_val("selected_symptoms", merged)
                # Screen narrative for safety flags
                nar_safety = scan_narrative_for_safety(narrative)
                sm.set_val("safety_flags", nar_safety)
                sm.set_val("narrative_submitted", True)
                sm.next_step()
                st.rerun()
            else:
                st.error("Please describe your situation before continuing.")


def screen_context() -> None:
    ui.section_header(
        "Relationship & Context",
        "This information helps generate a more accurate and relevant assessment.",
    )

    st.markdown("#### Who is this about?")
    rel_options = {
        "romantic_partner": "Romantic partner",
        "husband": "Husband",
        "wife": "Wife",
        "former_partner": "Former partner",
        "parent": "Parent",
        "mother": "Mother",
        "father": "Father",
        "other": "Other close relationship",
    }
    rel_keys = list(rel_options.keys())
    rel_labels = list(rel_options.values())
    current_rel = st.session_state.get("relationship_type", "")
    rel_idx = rel_keys.index(current_rel) if current_rel in rel_keys else 0
    selected_rel = st.selectbox(
        "My relationship to the person of concern:",
        options=rel_labels,
        index=rel_idx,
        key="ctx_rel_type",
    )
    sm.set_val("relationship_type", rel_keys[rel_labels.index(selected_rel)])

    st.markdown("#### Relationship status")
    status_options = {"current": "Currently ongoing", "ended": "Has ended"}
    current_status = st.session_state.get("relationship_status", "current")
    rel_status = st.radio(
        "Is this relationship:",
        options=list(status_options.values()),
        index=0 if current_status == "current" else 1,
        horizontal=True,
        key="ctx_rel_status",
    )
    sm.set_val(
        "relationship_status",
        "current" if rel_status == "Currently ongoing" else "ended",
    )

    st.markdown("#### Current situation")
    living = st.checkbox(
        "We are currently living together",
        value=st.session_state.get("living_together", False),
        key="ctx_living",
    )
    sm.set_val("living_together", living)

    ongoing = st.checkbox(
        "There is ongoing contact with this person",
        value=st.session_state.get("ongoing_contact", False),
        key="ctx_contact",
    )
    sm.set_val("ongoing_contact", ongoing)

    financial = st.checkbox(
        "I am financially dependent on this person",
        value=st.session_state.get("financial_dependence", False),
        key="ctx_financial",
    )
    sm.set_val("financial_dependence", financial)

    # ── Children — conditional questions ──────────────────────────────────────
    st.markdown("#### Children")
    children = st.checkbox(
        "Children are involved in this situation",
        value=st.session_state.get("children_involved", False),
        key="ctx_children",
    )
    sm.set_val("children_involved", children)

    if children:
        custody = st.checkbox(
            "I have custody / co-parenting concerns",
            value=st.session_state.get("custody_concerns", False),
            key="ctx_custody",
        )
        sm.set_val("custody_concerns", custody)
    else:
        sm.set_val("custody_concerns", False)

    # ── Safety ─────────────────────────────────────────────────────────────────
    st.markdown("#### Your current safety")
    safe_options = {True: "Yes, I currently feel physically safe", False: "No, I do not currently feel safe"}
    currently_safe = st.radio(
        "Do you currently feel physically safe?",
        options=list(safe_options.values()),
        index=0 if st.session_state.get("currently_safe", True) else 1,
        horizontal=False,
        key="ctx_safe",
    )
    is_safe = (currently_safe == "Yes, I currently feel physically safe")
    sm.set_val("currently_safe", is_safe)

    if not is_safe:
        st.markdown(
            """
            <div class="ss-alert-critical">
            <strong>⚠️ Your safety matters most.</strong><br>
            If you are in immediate danger, please contact emergency services (999 / 911 / 112)
            or a domestic violence helpline now. This tool is not an emergency service.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Country / jurisdiction ─────────────────────────────────────────────────
    st.markdown("#### Country / Region (optional)")
    st.caption(
        "This helps provide jurisdiction-relevant legal information. "
        "Leave blank if you prefer not to share."
    )
    country = st.text_input(
        "Your country or region:",
        value=st.session_state.get("country", ""),
        placeholder="e.g. United Kingdom, Australia, Canada...",
        key="ctx_country",
    )
    sm.set_val("country", country)

    col_b, _, col_n = st.columns([1, 4, 1])
    with col_b:
        if st.button("← Back", key="ctx_back"):
            sm.prev_step()
            st.rerun()
    with col_n:
        if st.button("Continue →", type="primary", key="ctx_next"):
            sm.next_step()
            st.rerun()


def screen_safety() -> None:
    ui.section_header(
        "Immediate Safety Check",
        "Before we continue, we want to make sure you are safe right now.",
    )

    narrative = st.session_state.get("narrative_text", "")
    nar_flags = st.session_state.get("safety_flags", scan_narrative_for_safety(narrative))
    sm.set_val("safety_flags", nar_flags)

    st.markdown(
        """
        <div class="ss-alert-info">
        Please select any of the following that apply to your situation right now.
        You do not have to select anything if none of them apply.
        </div>
        """,
        unsafe_allow_html=True,
    )

    indicators = get_all_indicators()
    current_checked = st.session_state.get("safety_flags", [])
    new_checked: list[str] = []

    for ind in indicators:
        # Pre-check if flagged from narrative
        default_val = ind["id"] in current_checked
        checked = st.checkbox(
            ind["label"],
            value=default_val,
            key=f"safety_{ind['id']}",
        )
        if checked:
            new_checked.append(ind["id"])

    sm.set_val("safety_flags", new_checked)

    currently_safe = st.session_state.get("currently_safe", True)
    safety_result = evaluate_safety(new_checked, nar_flags, currently_safe)

    if safety_result.is_immediate_crisis:
        st.markdown(
            f"""
            <div class="ss-alert-critical">
            <strong>⚠️ IMMEDIATE SAFETY CONCERN IDENTIFIED</strong><br><br>
            {safety_result.priority_message}<br><br>
            <strong>Please consider:</strong><br>
            {"<br>".join(f"• {r}" for r in safety_result.resources_needed)}
            </div>
            """,
            unsafe_allow_html=True,
        )
        sm.set_val("immediate_danger", True)
    elif safety_result.is_high_risk:
        st.markdown(
            f"""
            <div class="ss-alert-info" style="border-color:#ea580c;background:#fff7ed;">
            <strong>⚠️ Safety Note</strong><br>
            {safety_result.priority_message}
            </div>
            """,
            unsafe_allow_html=True,
        )
        sm.set_val("immediate_danger", False)
    else:
        st.success(safety_result.priority_message)
        sm.set_val("immediate_danger", False)

    sm.set_val("safety_screened", True)

    col_b, _, col_n = st.columns([1, 4, 1])
    with col_b:
        if st.button("← Back", key="saf_back"):
            sm.prev_step()
            st.rerun()
    with col_n:
        lbl = "Continue to Assessment →" if not safety_result.is_immediate_crisis else "Continue (Safety Pathway) →"
        if st.button(lbl, type="primary", key="saf_next"):
            sm.next_step()
            st.rerun()


def screen_symptoms() -> None:
    ui.section_header(
        "Your Experiences",
        "Based on your narrative, we've pre-selected some potentially relevant experiences. "
        "Please review, adjust, and add or remove any items.",
    )

    suggested = st.session_state.get("nlp_suggested_symptoms", [])
    selected = list(st.session_state.get("selected_symptoms", []))

    if suggested:
        suggested_labels = [
            get_symptom_by_id(s).label
            for s in suggested
            if get_symptom_by_id(s)
        ]
        chips_html = "".join(
            f'<span class="ss-chip-selected">{lbl}</span>'
            for lbl in suggested_labels
        )
        st.markdown(
            f"""
            <div class="ss-card">
                <div class="ss-card-title">🔍 Identified from your narrative</div>
                <p style="font-size:0.85rem;color:#4a6080;margin:0 0 0.5rem;">
                These were identified from what you shared. Please review and adjust below.
                </p>
                {chips_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("#### Select all that apply to your situation:")
    st.caption(
        "Check any experiences that resonate with you. "
        "You can select, deselect, and change these at any point."
    )

    by_category = get_symptoms_by_category()
    new_selected: list[str] = []

    for category in CATEGORY_ORDER:
        symptoms_in_cat = by_category.get(category, [])
        if not symptoms_in_cat:
            continue

        with st.expander(f"**{category}**", expanded=True):
            # Use a grid of checkboxes
            n_cols = 2
            rows = [symptoms_in_cat[i:i+n_cols] for i in range(0, len(symptoms_in_cat), n_cols)]
            for row in rows:
                cols = st.columns(n_cols)
                for j, sym in enumerate(row):
                    with cols[j]:
                        is_checked = sym.id in selected
                        checked = st.checkbox(
                            sym.label,
                            value=is_checked,
                            key=f"sym_{sym.id}",
                        )
                        if checked:
                            new_selected.append(sym.id)

    sm.set_val("selected_symptoms", new_selected)

    # Summary
    count = len(new_selected)
    if count > 0:
        cat_counts: dict[str, int] = {}
        for sid in new_selected:
            s = get_symptom_by_id(sid)
            if s:
                cat_counts[s.category] = cat_counts.get(s.category, 0) + 1

        summary_parts = [f"{v} {k}" for k, v in cat_counts.items()]
        st.info(
            f"✓ {count} experience{'s' if count != 1 else ''} selected: "
            + " · ".join(summary_parts)
        )
    else:
        st.info("No experiences selected yet. You can continue with the assessment if none apply.")

    col_b, _, col_n = st.columns([1, 4, 1])
    with col_b:
        if st.button("← Back", key="sym_back"):
            sm.prev_step()
            st.rerun()
    with col_n:
        if st.button("Run Assessment →", type="primary", key="sym_next"):
            sm.set_val("symptoms_confirmed", True)
            # Run the risk assessment now
            safety_flags = st.session_state.get("safety_flags", [])
            currently_safe = st.session_state.get("currently_safe", True)
            safety_result = evaluate_safety(safety_flags, safety_flags, currently_safe)
            result = assess_risk(
                selected_symptoms=new_selected,
                relationship_type=st.session_state.get("relationship_type", ""),
                relationship_status=st.session_state.get("relationship_status", "current"),
                living_together=st.session_state.get("living_together", False),
                children_involved=st.session_state.get("children_involved", False),
                custody_concerns=st.session_state.get("custody_concerns", False),
                financial_dependence=st.session_state.get("financial_dependence", False),
                currently_safe=currently_safe,
                safety_is_immediate_crisis=safety_result.is_immediate_crisis,
                safety_is_high_risk=safety_result.is_high_risk,
                safety_flagged=safety_flags,
                narrative=st.session_state.get("narrative_text", ""),
            )
            sm.set_val("risk_level", result.level)
            sm.set_val("risk_label", result.label)
            sm.set_val("risk_explanation", result.explanation)
            sm.set_val("risk_factors", result.contributing_factors)
            sm.set_val("protective_factors", result.protective_factors)
            sm.set_val("assessment_done", True)
            sm.next_step()
            st.rerun()


def screen_assessment() -> None:
    ui.section_header(
        "Assessment Result",
        "Based on the information you've provided, here is your indicative assessment.",
    )

    level = st.session_state.get("risk_level", 1)
    label = st.session_state.get("risk_label", "")
    factors = st.session_state.get("risk_factors", [])
    protective = st.session_state.get("protective_factors", [])
    meta = LEVEL_META.get(level, LEVEL_META[1])

    # ── Gauge ──────────────────────────────────────────────────────────────────
    st.markdown(
        '<div class="ss-card"><div class="ss-card-title">Indicative Level</div>',
        unsafe_allow_html=True,
    )
    ui.render_risk_gauge(level, 0.0)
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Summary ────────────────────────────────────────────────────────────────
    fg, bg = ui.LEVEL_COLOURS.get(level, ("#333", "#eee"))
    st.markdown(
        f"""
        <div style="background:{bg}; border:2px solid {fg}; border-radius:0.75rem;
                    padding:1rem 1.25rem; margin-bottom:1rem;">
            <div style="font-weight:700;font-size:1rem;color:{fg};">{meta['emoji']} {label}</div>
            <p style="margin:0.5rem 0 0;color:#334155;line-height:1.6;">{meta['summary']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Disclaimer ────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="ss-disclaimer">
        ⚠️ <strong>This is an indicative result for educational and support purposes only.</strong>
        It is not a clinical diagnosis, a prediction of future events, or a legal assessment.
        Please seek professional support for a formal evaluation.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Contributing factors ───────────────────────────────────────────────────
    if factors:
        st.markdown("#### Why was this level assigned?")
        for f in factors:
            st.markdown(f"- {f}")

    # ── Protective factors ─────────────────────────────────────────────────────
    if protective:
        st.markdown("#### Protective factors identified:")
        for p in protective:
            st.markdown(f"- ✅ {p}")

    # ── Focus areas ───────────────────────────────────────────────────────────
    st.markdown("#### Recommended focus areas:")
    for area in meta["focus"]:
        st.markdown(f"- {area}")

    # ── Immediate safety override ──────────────────────────────────────────────
    if level == 4:
        st.markdown(
            """
            <div class="ss-alert-critical">
            <strong>🔴 Immediate Safety Priority</strong><br>
            Please contact emergency services (999 / 911 / 112) or a domestic violence helpline
            if you are in immediate danger. You do not have to face this alone.
            </div>
            """,
            unsafe_allow_html=True,
        )

    col_b, _, col_n = st.columns([1, 4, 1])
    with col_b:
        if st.button("← Back", key="ass_back"):
            sm.prev_step()
            st.rerun()
    with col_n:
        if st.button("View Case Formulation →", type="primary", key="ass_next"):
            # Generate formulation
            formulation = generate_formulation(
                narrative=st.session_state.get("narrative_text", ""),
                selected_symptoms=st.session_state.get("selected_symptoms", []),
                relationship_type=st.session_state.get("relationship_type", ""),
                relationship_status=st.session_state.get("relationship_status", "current"),
                living_together=st.session_state.get("living_together", False),
                children_involved=st.session_state.get("children_involved", False),
                custody_concerns=st.session_state.get("custody_concerns", False),
                financial_dependence=st.session_state.get("financial_dependence", False),
                currently_safe=st.session_state.get("currently_safe", True),
                risk_level=level,
                safety_flagged=st.session_state.get("safety_flags", []),
            )
            sm.set_val("formulation", {
                "predisposing": formulation.predisposing,
                "precipitating": formulation.precipitating,
                "perpetuating": formulation.perpetuating,
                "protective": formulation.protective,
                "summary": formulation.summary,
                "disclaimer": formulation.disclaimer,
            })
            sm.set_val("formulation_done", True)
            sm.next_step()
            st.rerun()


def screen_formulation() -> None:
    ui.section_header(
        "Preliminary Case Formulation",
        "An AI-assisted exploration of the factors in your situation.",
    )

    formulation = st.session_state.get("formulation", {})

    if not formulation:
        st.warning("Formulation not yet generated. Please complete the assessment first.")
        if st.button("← Back"):
            sm.prev_step()
            st.rerun()
        return

    st.markdown(
        f"""
        <div class="ss-alert-info">
        <strong>📋 {formulation.get('disclaimer', '')}</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(f"**Summary:** {formulation.get('summary', '')}")
    st.markdown("---")

    sections = [
        ("predisposing", "Predisposing Factors", "#2563eb",
         "Background vulnerabilities and earlier experiences that may have set the context."),
        ("precipitating", "Precipitating Factors", "#0f766e",
         "The specific events, behaviours, or situations that triggered the current difficulties."),
        ("perpetuating", "Perpetuating Factors", "#ea580c",
         "The factors that are currently maintaining or prolonging the difficulties."),
        ("protective", "Protective Factors & Strengths", "#16a34a",
         "Your strengths, resources, and factors that support recovery."),
    ]

    for key, title, colour, description in sections:
        items = formulation.get(key, [])
        if not items:
            continue

        items_html = "".join(
            f"<li style='margin-bottom:0.5rem;line-height:1.6;'>{item}</li>"
            for item in items
        )
        st.markdown(
            f"""
            <div class="ss-4p-box" style="border-left-color:{colour};">
                <div class="ss-4p-label" style="color:{colour};">{title}</div>
                <p style="font-size:0.82rem;color:#4a6080;margin:0 0 0.5rem;">{description}</p>
                <ul style="margin:0;padding-left:1.2rem;">{items_html}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="ss-disclaimer">
        Items labelled <strong>[User-reported]</strong> reflect information you provided directly.
        Items labelled <strong>[Hypothesis]</strong> are AI-generated possibilities for exploration —
        they are not clinical conclusions.
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_b, _, col_n = st.columns([1, 4, 1])
    with col_b:
        if st.button("← Back", key="form_back"):
            sm.prev_step()
            st.rerun()
    with col_n:
        if st.button("View Support Pathway →", type="primary", key="form_next"):
            # Generate recommendations and pathway
            level = st.session_state.get("risk_level", 1)
            selected = st.session_state.get("selected_symptoms", [])
            safety_flags = st.session_state.get("safety_flags", [])
            safety_result = evaluate_safety(safety_flags, safety_flags,
                                            st.session_state.get("currently_safe", True))
            recs = generate_recommendations(
                risk_level=level,
                selected_symptoms=selected,
                children_involved=st.session_state.get("children_involved", False),
                custody_concerns=st.session_state.get("custody_concerns", False),
                financial_dependence=st.session_state.get("financial_dependence", False),
                safety_is_crisis=safety_result.is_immediate_crisis,
                safety_is_high=safety_result.is_high_risk,
                safety_flagged=safety_flags,
                relationship_status=st.session_state.get("relationship_status", "current"),
            )
            pathway = get_therapeutic_pathway(level, selected)
            sm.set_val("recommendations", [
                {"id": r.id, "title": r.title, "description": r.description, "priority": r.priority}
                for r in recs
            ])
            sm.set_val("therapeutic_pathway", [
                {"number": p.number, "title": p.title, "focus": p.focus, "rationale": p.rationale}
                for p in pathway
            ])
            # Legal pathway relevance
            legal_topics = get_relevant_legal_topics(selected, st.session_state.get("children_involved", False))
            sm.set_val("legal_pathway_relevant", bool(legal_topics))
            sm.set_val("pathway_done", True)
            sm.next_step()
            st.rerun()


def screen_pathway() -> None:
    ui.section_header(
        "Support Pathway",
        "Personalised recommendations and a structured therapeutic pathway for your situation.",
    )

    level = st.session_state.get("risk_level", 1)
    recs = st.session_state.get("recommendations", [])
    pathway = st.session_state.get("therapeutic_pathway", [])
    selected = st.session_state.get("selected_symptoms", [])
    children_involved = st.session_state.get("children_involved", False)
    safety_flags = st.session_state.get("safety_flags", [])

    # ── Immediate safety banner ────────────────────────────────────────────────
    if level == 4:
        st.markdown(
            """
            <div class="ss-alert-critical">
            🔴 <strong>Immediate Safety Priority:</strong>
            Please contact emergency services (999 / 911 / 112) or a domestic violence helpline
            if you are in immediate danger.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Recommendations ────────────────────────────────────────────────────────
    st.markdown("### 📋 Recommended Support")
    if recs:
        for rec in recs:
            priority_label = "⚡ Urgent" if rec["priority"] == 1 else ("🔶 Recommended" if rec["priority"] == 2 else "💡 Consider")
            st.markdown(
                f"""
                <div class="ss-card">
                    <div class="ss-card-title">{priority_label} — {rec['title']}</div>
                    <p style="margin:0;color:#334155;line-height:1.6;">{rec['description']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No specific recommendations generated. Please complete the assessment.")

    # ── Therapeutic pathway ────────────────────────────────────────────────────
    if pathway:
        st.markdown("### 🛤 Trauma-Informed Therapeutic Pathway")
        st.caption(
            "This pathway is provided for educational purposes. "
            "Actual therapy must be individualised and delivered by a qualified professional."
        )
        for phase in pathway:
            focus_html = "".join(
                f"<li style='margin-bottom:0.3rem;'>{item}</li>"
                for item in phase["focus"]
            )
            st.markdown(
                f"""
                <div class="ss-phase">
                    <div class="ss-phase-num">Phase {phase['number']}</div>
                    <div style="font-weight:600;font-size:1rem;color:#1a2433;margin:0.25rem 0;">{phase['title']}</div>
                    <p style="color:#4a6080;font-size:0.88rem;margin:0 0 0.5rem;">{phase['rationale']}</p>
                    <ul style="margin:0;padding-left:1.2rem;font-size:0.88rem;">
                        {focus_html}
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ── Legal pathway ──────────────────────────────────────────────────────────
    legal_relevant = st.session_state.get("legal_pathway_relevant", False)
    if legal_relevant:
        with st.expander("⚖️ Legal Information Pathway (click to expand)"):
            legal_topics = get_relevant_legal_topics(selected, children_involved)
            country = st.session_state.get("country", "")
            if country:
                st.info(
                    f"Note: Legal systems vary. The information below is general guidance. "
                    f"For jurisdiction-specific advice in **{country}**, please consult a "
                    f"qualified legal professional or a local legal aid service."
                )
            else:
                st.info(
                    "Legal systems vary by jurisdiction. The information below is general guidance. "
                    "Please consult a qualified legal professional or a local legal aid service "
                    "for advice specific to your country."
                )
            st.caption(
                "⚠️ This is general information only, not legal advice. "
                "Always consult a qualified legal professional for advice on your specific situation."
            )
            for topic in legal_topics:
                st.markdown(
                    f"""
                    <div class="ss-card">
                        <div class="ss-card-title">⚖️ {topic['title']}</div>
                        <p style="margin:0;color:#334155;line-height:1.6;">{topic['description']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    col_b, _, col_n = st.columns([1, 4, 1])
    with col_b:
        if st.button("← Back", key="path_back"):
            sm.prev_step()
            st.rerun()
    with col_n:
        if st.button("Open SafeSpace Chat →", type="primary", key="path_next"):
            sm.next_step()
            st.rerun()


def screen_chatbot() -> None:
    ui.section_header(
        "SafeSpace AI Assistant",
        "A safe, empathetic space to talk through your experiences.",
    )

    # Build chatbot context from session
    level = st.session_state.get("risk_level", 0)
    selected = st.session_state.get("selected_symptoms", [])
    safety_crisis = st.session_state.get("immediate_danger", False)
    rel_type = st.session_state.get("relationship_type", "")
    nar_submitted = st.session_state.get("narrative_submitted", False)

    ctx = ChatContext(
        risk_level=level,
        selected_symptoms=selected,
        relationship_type=rel_type,
        safety_is_crisis=safety_crisis,
        narrative_submitted=nar_submitted,
    )

    # Initialise chat history with welcome message if empty
    if not st.session_state.get("chat_history"):
        welcome = get_welcome_message(ctx)
        sm.set_val("chat_history", [{"role": "assistant", "content": welcome}])

    # ── Chat display ───────────────────────────────────────────────────────────
    chat_history = st.session_state.get("chat_history", [])

    chat_html = ""
    for msg in chat_history:
        if msg["role"] == "user":
            chat_html += (
                f'<div class="ss-chat-user"><strong>You:</strong> {msg["content"]}</div>'
            )
        else:
            content = msg["content"].replace("\n", "<br>")
            chat_html += (
                f'<div class="ss-chat-bot"><strong>SafeSpace AI:</strong> {content}</div>'
            )

    st.markdown(
        f'<div style="max-height:420px;overflow-y:auto;padding:0.5rem 0;">{chat_html}</div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ── Crisis banner ──────────────────────────────────────────────────────────
    if safety_crisis or level == 4:
        st.markdown(
            """
            <div class="ss-alert-critical">
            ⚠️ <strong>Safety reminder:</strong> If you are in immediate danger,
            please contact emergency services (999 / 911 / 112).
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Input ──────────────────────────────────────────────────────────────────
    st.markdown("#### Send a message")
    user_input = st.text_area(
        "Type your message here:",
        value="",
        height=100,
        placeholder="What's on your mind? You can ask about your assessment, "
                     "relationship dynamics, or just share how you're feeling...",
        key=f"chat_input_{len(chat_history)}",
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Send Message", type="primary", use_container_width=True, key=f"send_{len(chat_history)}"):
            if user_input.strip():
                # Add user message
                history = st.session_state.get("chat_history", [])
                history.append({"role": "user", "content": user_input.strip()})
                # Get response
                response = get_response(user_input.strip(), ctx)
                history.append({"role": "assistant", "content": response})
                sm.set_val("chat_history", history)
                st.rerun()
            else:
                st.warning("Please type a message before sending.")

    col_b, col_space, col_r = st.columns([1, 3, 1])
    with col_b:
        if st.button("← Back", key="chat_back"):
            sm.prev_step()
            st.rerun()
    with col_r:
        if st.button("Clear Chat", key="chat_clear"):
            sm.set_val("chat_history", [])
            st.rerun()

    st.markdown(
        """
        <div class="ss-disclaimer">
        The SafeSpace AI Assistant provides general support and information only.
        It does not replace professional mental health, medical, legal, or emergency services.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════

def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("## 🛡 SafeSpace AI")
        st.markdown("---")

        # Navigation links
        current = sm.current_step_name()
        for i, step in enumerate(sm.STEPS):
            label = sm.STEP_LABELS[step]
            is_current = step == current
            prefix = "▶ " if is_current else "  "
            if st.button(
                f"{prefix}{label}",
                key=f"nav_{step}",
                use_container_width=True,
                type="primary" if is_current else "secondary",
            ):
                sm.go_to(step)
                st.rerun()

        st.markdown("---")

        # Assessment summary (if done)
        if st.session_state.get("assessment_done"):
            level = st.session_state.get("risk_level", 0)
            label = st.session_state.get("risk_label", "")
            fg, bg = ui.LEVEL_COLOURS.get(level, ("#333", "#eee"))
            st.markdown(
                f'<div style="background:{bg};color:{fg};border:1px solid {fg};'
                f'border-radius:0.5rem;padding:0.5rem 0.75rem;font-size:0.85rem;font-weight:600;">'
                f'{label}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(" ")

        # Reset
        st.markdown("---")
        if st.button("🔄 New Assessment", use_container_width=True):
            sm.reset_state()
            st.rerun()

        st.markdown("---")
        st.markdown(
            "<p style='font-size:0.75rem;color:#64748b;'>"
            "SafeSpace AI — Academic Project<br>"
            "Not a clinical or emergency service.<br>"
            "Emergency: 999 / 911 / 112"
            "</p>",
            unsafe_allow_html=True,
        )


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    sm.init_state()
    ui.render_css()
    render_sidebar()
    ui.render_header()

    step = sm.current_step_name()
    total = len(sm.STEPS)
    current_idx = sm.STEPS.index(step)
    ui.render_progress(current_idx, total)

    screen_map = {
        "welcome":       screen_welcome,
        "narrative":     screen_narrative,
        "context":       screen_context,
        "safety_screen": screen_safety,
        "symptoms":      screen_symptoms,
        "assessment":    screen_assessment,
        "formulation":   screen_formulation,
        "pathway":       screen_pathway,
        "chatbot":       screen_chatbot,
    }

    renderer = screen_map.get(step, screen_welcome)
    renderer()


if __name__ == "__main__":
    main()
