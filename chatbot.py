"""
chatbot.py — Empathetic AI chatbot for SafeSpace AI.

Provides a rule/pattern-based empathetic response system with
context awareness from the user's assessment.  No external API required.
"""
from __future__ import annotations
import re
import random
from dataclasses import dataclass

@dataclass
class ChatContext:
    risk_level: int = 0
    selected_symptoms: list = None
    relationship_type: str = ""
    safety_is_crisis: bool = False
    narrative_submitted: bool = False

    def __post_init__(self):
        if self.selected_symptoms is None:
            self.selected_symptoms = []


# ── Response patterns ──────────────────────────────────────────────────────────
# Each entry: (list_of_trigger_patterns, list_of_possible_responses)
# Patterns are matched in order; first match wins.

_SAFETY_TRIGGERS = [
    r"\b(kill|hurt|attack|danger|dying|emergency|help me|being hurt|physical|weapon|knife|gun)\b",
    r"\b(in danger|unsafe|afraid for my life|fear for my life|going to hurt)\b",
]

_PATTERNS: list[tuple[list[str], list[str]]] = [
    # Greetings
    (
        [r"^(hi|hello|hey|good morning|good afternoon|good evening)[\s,!.]*$"],
        [
            "Hello. I'm glad you're here. This is a safe space — you can share what's on your mind at your own pace.",
            "Hello. Welcome. There's no rush here — please share whatever feels comfortable.",
        ],
    ),
    # Gratitude
    (
        [r"\b(thank you|thanks|grateful|appreciate)\b"],
        [
            "You're very welcome. I'm here whenever you need to talk.",
            "Thank you for sharing that with me. Please continue whenever you're ready.",
        ],
    ),
    # What is gaslighting
    (
        [r"\b(what is|explain|tell me about|what does|what are)\b.{0,20}\bgaslighting\b"],
        [
            "Gaslighting is a form of psychological manipulation where someone causes you to question your own "
            "memory, perception, or sanity. It often involves denying events happened, telling you that you're "
            "'too sensitive' or 'crazy', or reframing situations to make you feel at fault. Over time, it can "
            "significantly erode confidence in your own judgement. You are not imagining it.",
        ],
    ),
    # What is coercive control
    (
        [r"\b(what is|explain|tell me about)\b.{0,30}\bcoercive control\b"],
        [
            "Coercive control is a pattern of behaviour — not just individual incidents — that an abusive person "
            "uses to dominate, isolate, and control another person. It can include monitoring your movements, "
            "controlling finances, isolating you from friends and family, using threats, and creating an "
            "atmosphere of fear. In many countries it is recognised as a criminal offence.",
        ],
    ),
    # Trauma bonding
    (
        [r"\b(trauma bond|why do i still love|why do i miss them|can't let go|still attached|still love them)\b"],
        [
            "What you're describing sounds like what's sometimes called a trauma bond. When a relationship "
            "involves cycles of fear, hurt, and moments of connection or relief, it can create a powerful "
            "emotional attachment that is very difficult to break — even when you understand intellectually "
            "that the relationship is harmful. This is a normal response to an abnormal situation, and it does "
            "not mean you are weak.",
        ],
    ),
    # Self-blame
    (
        [r"\b(my fault|blame myself|i caused|i made them|i deserved|should have|did something wrong)\b"],
        [
            "I want to gently reflect something back to you: the patterns you've described — including being told "
            "everything is your fault — are very common in abusive dynamics. Placing blame on you is a strategy, "
            "not an accurate reflection of reality. You did not cause someone else's abusive behaviour.",
            "Self-blame is one of the most common experiences after emotional or coercive abuse. The self-doubt "
            "you feel was most likely cultivated over time by the relationship dynamic. The fact that you're "
            "questioning yourself does not mean you were at fault.",
        ],
    ),
    # Am I crazy / imagining things
    (
        [r"\b(am i crazy|am i imagining|making it up|overreacting|too sensitive|going crazy|losing my mind)\b"],
        [
            "No. What you're experiencing — the self-doubt, the questioning of your own memory and perception — "
            "is a very common effect of sustained gaslighting. It is a form of psychological manipulation designed "
            "to make you question your own reality. Trust what you feel. Your experiences are real.",
        ],
    ),
    # Fear
    (
        [r"\b(scared|afraid|terrified|fear|frightened)\b"],
        [
            "It takes real courage to acknowledge fear. Your feelings are completely valid. "
            "Can you tell me a little more about what specifically feels most frightening right now?",
            "I hear that you're feeling scared. You're safe here. Would you like to talk about what's worrying you most?",
        ],
    ),
    # Why didn't I leave sooner
    (
        [r"\b(why didn.?t i leave|why did i stay|should have left|why didn.?t i see)\b"],
        [
            "Leaving — or recognising — an abusive relationship is rarely simple. There are often powerful "
            "psychological, emotional, financial, and safety-related reasons why people stay, or why it takes "
            "time to understand what is happening. Please be kind to yourself. You were doing your best with "
            "the information and resources you had at the time.",
        ],
    ),
    # Children / custody
    (
        [r"\b(children|kids|custody|child|parenting|co.?parent)\b"],
        [
            "Having children involved in this situation adds significant complexity. "
            "Your concern for them alongside your own situation reflects great care. "
            "If there are safety concerns related to the children, please consider contacting a "
            "family legal service or child welfare organisation who can guide you on your options.",
        ],
    ),
    # I want to leave
    (
        [r"\b(want to leave|thinking about leaving|planning to leave|going to leave|leave them)\b"],
        [
            "Thinking about leaving takes courage, and it's important to do so safely. "
            "If you haven't already, working with a domestic violence specialist to create a safety plan "
            "can significantly improve outcomes. This might include having important documents accessible, "
            "a trusted contact, and a plan for a safe moment to leave.",
        ],
    ),
    # No one believes me
    (
        [r"\b(no one believes me|nobody believes|won.?t believe|think i.?m lying|dismissed)\b"],
        [
            "Not being believed — especially by people close to you — is one of the most painful parts of "
            "these experiences. Your experiences are real, and you deserve to be heard and supported. "
            "Some professionals and organisations are specifically trained to understand and believe survivors.",
        ],
    ),
    # Boundaries
    (
        [r"\b(boundary|boundaries|how to say no|can.?t say no|don.?t know how to)\b"],
        [
            "Boundaries can feel very difficult to establish, especially after a relationship where your limits "
            "were repeatedly violated. The good news is that boundary-setting is a skill — it can be learned "
            "and practised. A therapist experienced in this area can help you develop this in a structured way.",
        ],
    ),
    # Therapy questions
    (
        [r"\b(therapist|therapy|counselling|counselor|counsellor|psychologist|psychiatrist|should i see)\b"],
        [
            "Seeking professional support is a really positive step. A therapist who specialises in trauma, "
            "abuse recovery, or relationship difficulties will be best placed to help. When looking for a "
            "therapist, it can be helpful to ask whether they have experience with coercive control or "
            "emotional abuse recovery. You deserve specialist support.",
        ],
    ),
    # Is this abuse
    (
        [r"\b(is this abuse|is it abuse|is that abuse|abusive relationship|count as abuse)\b"],
        [
            "That's an important question to sit with. Abuse takes many forms beyond physical violence — "
            "emotional abuse, psychological abuse, financial control, and coercive control are all recognised "
            "forms of abuse. If someone's behaviour repeatedly makes you feel afraid, worthless, confused about "
            "your own reality, or controlled, that is worth taking seriously regardless of what label is used.",
        ],
    ),
    # Help / what can I do
    (
        [r"\b(what can i do|how do i|where do i start|what should i|where can i get help|help me)\b"],
        [
            "It's hard to know where to begin, and the fact that you're asking is an important first step. "
            "Based on what you've shared, the assessment section of this tool can suggest some personalised "
            "pathways. A good starting point is often a domestic violence helpline — they are confidential, "
            "non-judgmental, and can help you think through options without pressure.",
        ],
    ),
    # Feeling hopeless
    (
        [r"\b(hopeless|no hope|give up|can.?t go on|pointless|no point|no future|nothing will change)\b"],
        [
            "What you're feeling makes complete sense given what you've been through. When we've been in a "
            "difficult situation for a long time, it can genuinely feel like things can never improve. "
            "But recovery from these experiences is possible. Many people have been in a similar place and "
            "have rebuilt their sense of self and their lives. You are not alone in this.",
        ],
    ),
    # Affirmation / doing ok
    (
        [r"\b(doing ok|doing okay|feeling ok|feeling better|good today|had a good day)\b"],
        [
            "I'm really glad to hear that. Those moments matter. "
            "Is there anything specific that helped today that we could reflect on?",
        ],
    ),
    # Narcissist label
    (
        [r"\b(narcissist|narcissistic personality|NPD|narcissism|is he a narcissist|is she a narcissist)\b"],
        [
            "It's very understandable to look for explanations for painful behaviour. "
            "I'm not able to diagnose or label someone else's personality — that requires professional evaluation. "
            "What I can say is that the patterns you're describing — the control, the manipulation, the "
            "invalidation — are genuinely harmful regardless of what they're called. "
            "Focusing on the impact on you and your recovery is often more useful than labelling the other person.",
        ],
    ),
]

_FALLBACK_RESPONSES = [
    "Thank you for sharing that with me. Could you tell me a little more about what you mean?",
    "I hear you. This sounds really difficult. Would it help to tell me more about what's been happening?",
    "Thank you for trusting me with this. I'm here to listen without judgement. Please continue.",
    "That sounds really hard. I want to understand better — could you share a little more about that?",
    "I'm here with you. Take your time. What feels most important to share right now?",
]

_EMPATHY_OPENERS = [
    "Thank you for sharing that. ",
    "I hear you. ",
    "That sounds incredibly difficult. ",
    "What you're describing makes a lot of sense. ",
    "Your feelings are completely valid. ",
]

_SAFETY_RESPONSE = (
    "⚠️ **Your safety is the priority.**\n\n"
    "If you are in immediate danger, please contact emergency services (such as 999, 911, or 112) or leave if it is safe to do so.\n\n"
    "Domestic violence helplines are available 24/7 in most countries and are confidential. "
    "You can search for '[your country] domestic violence helpline' to find local numbers.\n\n"
    "Please reach out — you do not have to face this alone."
)


def _check_safety(text: str) -> bool:
    norm = text.lower()
    for pat in _SAFETY_TRIGGERS:
        if re.search(pat, norm):
            return True
    return False


def get_response(user_message: str, context: ChatContext) -> str:
    """Generate an empathetic response to the user's message."""
    norm = user_message.lower().strip()

    # Safety override
    if _check_safety(norm) or context.safety_is_crisis:
        if any(word in norm for word in ["hurt", "kill", "danger", "emergency", "help me now",
                                          "being attacked", "being hurt"]):
            return _SAFETY_RESPONSE

    # Pattern matching
    for patterns, responses in _PATTERNS:
        for pat in patterns:
            if re.search(pat, norm):
                response = random.choice(responses)
                # Add contextual awareness if assessment was done
                if context.risk_level >= 3 and "please" not in response.lower():
                    response += (
                        "\n\nGiven what was shared in your assessment, please do consider reaching out "
                        "to a professional support service when you feel ready."
                    )
                return response

    # Contextual fallbacks based on symptoms/level
    if context.risk_level >= 4:
        return (
            random.choice(_EMPATHY_OPENERS)
            + "Given the level of concern in your assessment, I want to gently remind you that "
            "specialist support is available. A domestic violence helpline can provide confidential, "
            "non-judgmental support whenever you're ready. "
            + "\n\nIs there anything specific I can help you think through right now?"
        )

    if context.risk_level >= 2 and "isolat" in " ".join(context.selected_symptoms):
        return (
            random.choice(_EMPATHY_OPENERS)
            + "Feeling isolated is one of the most painful effects of the kind of dynamics you've described. "
            "You are not alone, even when it feels that way. Is there someone in your life — even one person — "
            "who might be a source of support?"
        )

    # Generic fallback
    return random.choice(_EMPATHY_OPENERS) + random.choice(_FALLBACK_RESPONSES)


def get_welcome_message(context: ChatContext) -> str:
    if context.narrative_submitted and context.risk_level > 0:
        return (
            "Hello. I've been following what you've shared in your assessment today. "
            "I'm here to listen, to help you make sense of your experiences, and to answer any questions. "
            "What would you like to talk about?"
        )
    return (
        "Hello. I'm the SafeSpace AI Assistant. I'm here to listen, to support you, and to help you "
        "make sense of your experiences — without judgement. "
        "Please share whatever feels right. What's on your mind today?"
    )
