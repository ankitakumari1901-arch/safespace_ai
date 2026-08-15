# SafeSpace AI

An academic Python-based AI application providing empathetic support, early identification of abuse-related patterns, indicative risk assessment, preliminary case formulation, and appropriate support pathways for people experiencing or recovering from narcissistic, emotional, psychological, or coercive abuse.

---

## Technology

- **Python 3.9+**
- **Streamlit** — interactive web framework
- No external AI API dependencies (fully self-contained)

---

## Installation

```bash
cd safespace_ai
pip install -r requirements.txt
```

---

## Running the Application

```bash
cd safespace_ai
streamlit run main.py
```

The application will open in your browser at `http://localhost:8501`.

---

## Module Architecture

| Module | Responsibility |
|---|---|
| `main.py` | Primary entry point; all screen renderers; routing |
| `state_manager.py` | Centralised session state management; navigation helpers |
| `symptom_analyzer.py` | NLP keyword extraction; symptom catalogue (40+ symptoms); weighted scoring |
| `safety_checker.py` | Immediate safety screening; safety indicator detection |
| `risk_assessment.py` | Indicative 4-level risk/severity engine with explainability |
| `case_formulation.py` | AI-assisted 4P preliminary case formulation generator |
| `recommendation_engine.py` | Personalised recommendations; therapeutic pathway; legal topics |
| `chatbot.py` | Empathetic rule-based AI chatbot with context awareness |
| `utils.py` | CSS injection; UI components; colour palette; shared helpers |

---

## Application Flow

```
Welcome → Narrative → Relationship Context → Safety Screening
→ Symptom Selection → Risk Assessment → Case Formulation
→ Support Pathway (+ Legal) → SafeSpace Chat
```

Each step persists to session state. Navigation (Back/Continue) preserves all previously entered data. The sidebar provides direct navigation to any step and a Reset function.

---

## Features

### User Input & NLP Analysis
- Large free-text narrative input
- Keyword/phrase-based NLP extracts relevant symptoms automatically
- Suggested symptoms pre-populated for user review

### Relationship Context
- 8 relationship types
- Current/ended status
- Living together, financial dependence, ongoing contact
- Children and custody concerns (conditional questions)
- Country/region for jurisdiction-sensitive legal info

### Safety Screening
- 10 safety indicators with critical/high/moderate severity levels
- Narrative automatically scanned for safety keywords
- Immediate crisis pathway when critical indicators present

### Risk Assessment Engine
- 4 levels: Lower → Moderate → High → Immediate Safety
- Weighted symptom scoring
- Context modifiers (cohabitation, financial dependence, children, etc.)
- Fully explainable: lists contributing factors and protective factors
- No black-box decisions

### Case Formulation (4P Model)
- Predisposing, Precipitating, Perpetuating, Protective factors
- Clearly distinguishes user-reported vs AI-hypothesised content
- Labelled as educational support tool output only

### Recommendation Engine
- Personalised recommendations based on actual assessment
- Priority-ranked (Urgent / Recommended / Consider)
- 10 recommendation types: psychoeducation, counselling, trauma therapy, safety planning, legal, child/custody, financial, emergency

### Therapeutic Pathway
- 5-phase trauma-informed pathway
- Phase 1: Safety & Stabilisation
- Phase 2: Cognitive Work
- Phase 3: Boundary Development
- Phase 4: Rebuilding Self-Efficacy
- Phase 5: Interpersonal Work, Integration & Future Prevention
- Clearly labelled as requiring professional individualisation

### Legal Information
- Jurisdiction-sensitive (asks for country)
- Topics: protective orders, coercive control law, evidence, child arrangements, financial rights, stalking/harassment
- Clearly labelled as information, not legal advice

### Empathetic Chatbot
- Pattern-based empathetic responses (40+ patterns)
- Context-aware (uses assessment results)
- Safety-override responses for crisis language
- Topics: gaslighting, coercive control, trauma bonding, self-blame, boundaries, therapy, leaving safely
- No diagnosing; no labelling; non-directional

### Visualisation
- Animated gradient risk gauge with needle indicator
- Colour-coded level badges
- Progress bar across all steps
- Symptom chips showing NLP suggestions

---

## Ethics & Limitations

- Does NOT diagnose narcissistic personality disorder or any other condition
- Does NOT diagnose the perpetrator
- Does NOT provide definitive legal advice
- Does NOT replace emergency services, mental health professionals, or legal services
- Clearly labelled as educational/support tool
- No persistent storage of sensitive information
- Emergency contact information (999/911/112) displayed throughout

---

## Testing — Recommended Synthetic Cases

1. **Minimal symptoms**: "I feel my relationship has been difficult lately." → Expected: Level 1
2. **Moderate emotional abuse**: Narrative with guilt, self-doubt, blame-shifting, silent treatment → Expected: Level 2
3. **High coercive control**: Narrative with coercive control, isolation, financial control, living together → Expected: Level 3
4. **Physical safety**: Narrative with physical violence + current relationship → Expected: Level 4
5. **Immediate crisis**: Check "I do not feel safe" + immediate threat → Expected: Level 4, crisis pathway
6. **Child custody concern**: Children involved + custody threats → Legal pathway triggered
7. **Former relationship**: Ended relationship, no cohabitation, post-separation symptoms → Protective factors noted
8. **All symptoms selected**: Full selection → Level 4 + all recommendations

---

## Academic Context

Built as an academic demonstration of:
- Python + AI/NLP application development
- Explainable AI / Decision Support Systems
- Empathetic Conversational AI
- Psychology-Informed System Design
- Trauma-Informed Practice (digital)
- Ethical AI in sensitive domains

---

*SafeSpace AI — Academic Project — Not a clinical, legal, or emergency service.*
