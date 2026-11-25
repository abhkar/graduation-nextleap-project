"""Codebook: the themes every item is tagged with.

The same definitions are shown to Claude (classify_llm.py), used by the rule
baseline (classify_rules.py) and given to the human labeller for the golden set,
so agreement numbers compare like with like.

Themes are framed around the 90-day repeat-booking question: what pushes a
customer away from, or keeps them coming back for, a *second* booking.
"""

THEMES: dict[str, dict] = {
    "SERVICE_QUALITY": {
        "label": "Service quality let down",
        "definition": "The job itself was poor, incomplete, damaged something, or did not fix the problem (e.g. AC stopped cooling again, cleaning missed areas, bad haircut).",
        "keywords": ["poor service", "not clean", "damaged", "broke", "worst service", "not working again", "incomplete", "bad job", "pathetic", "not satisfied", "unprofessional work"],
        "in_scope": True,
    },
    "PRO_RELIABILITY": {
        "label": "Professional reliability",
        "definition": "Professional was late, did not show up, cancelled, was rude, upsold aggressively, or asked to deal outside the app.",
        "keywords": ["late", "no show", "didn't show", "did not come", "cancelled by", "rude", "behaviour", "behavior", "upsell", "outside the app", "directly", "never arrived"],
        "in_scope": False,
    },
    "PRICE_VALUE": {
        "label": "Price / value perception",
        "definition": "Customer finds it too expensive, feels overcharged, surprised by extra charges, or compares price unfavourably with local options.",
        "keywords": ["expensive", "overpriced", "costly", "overcharged", "extra charge", "hidden", "price", "rates", "charges", "fees", "money"],
        "in_scope": False,
    },
    "BOOKING_FRICTION": {
        "label": "Booking / app friction",
        "definition": "Hard to book: no slots, app bugs, payment failures, forced reschedules, confusing flow, OTP/login problems.",
        "keywords": ["no slot", "slots", "not available", "app crash", "bug", "payment failed", "reschedule", "login", "otp", "glitch", "unable to book", "can't book"],
        "in_scope": True,
    },
    "SUPPORT_RESOLUTION": {
        "label": "Support / complaint resolution",
        "definition": "Problem with customer care, refunds, warranty claims, complaint not resolved, bot-only support.",
        "keywords": ["customer care", "support", "refund", "warranty", "complaint", "no response", "chatbot", "helpline", "resolution", "escalat"],
        "in_scope": True,
    },
    "TRUST_SAFETY": {
        "label": "Trust & safety at home",
        "definition": "Concerns about letting a stranger in, theft, harassment, hygiene or safety of the household.",
        "keywords": ["safety", "safe", "theft", "stole", "trust", "harass", "security", "stranger"],
        "in_scope": True,
    },
    "LOW_NEED_FREQUENCY": {
        "label": "Need is naturally infrequent",
        "definition": "The service is a one-off or rare need (deep cleaning, appliance install, pest control), so there is no reason to book again soon.",
        "keywords": ["once a year", "one time", "rarely", "occasional", "only needed", "once in", "yearly", "annual"],
        "in_scope": True,
    },
    "NO_TRIGGER_FORGOT": {
        "label": "No trigger / forgot UC",
        "definition": "Customer simply didn't think of UC when the need came back, forgot the app, uninstalled it, or had no reminder at the right time.",
        "keywords": ["forgot", "uninstall", "didn't think", "remind", "reminder", "notification", "deleted the app", "never opened"],
        "in_scope": True,
    },
    "LOCAL_ALTERNATIVE": {
        "label": "Switched to local / direct option",
        "definition": "Went back to a local salon, building helper, known electrician, or hired the UC professional directly / via another app.",
        "keywords": ["local", "nearby", "my own", "society", "building", "maid", "direct", "housejoy", "competitor", "other app", "neighbourhood"],
        "in_scope": True,
    },
    "CATEGORY_UNAWARE": {
        "label": "Unaware of other services",
        "definition": "Customer only knows UC for one category and does not realise it offers others they need (e.g. used only for salon, unaware of AC/plumbing).",
        "keywords": ["didn't know", "did not know", "didn't realise", "also offer", "only for", "never knew", "came to know"],
        "in_scope": True,
    },
    "POSITIVE_HABIT": {
        "label": "Repeat / habit driver (positive)",
        "definition": "Signals of why people DO come back: consistent quality, favourite professional, subscription/plan, convenience, habit of booking monthly.",
        "keywords": ["every month", "regular", "always use", "again and again", "repeat", "favourite", "favorite", "same professional", "subscription", "plus member", "habit", "consistent", "reliable"],
        "in_scope": True,
    },
    "OTHER": {
        "label": "Other / not about repeat use",
        "definition": "Generic praise or complaint with no usable reason, off-topic, spam, or about UC as an employer / investment.",
        "keywords": [],
        "in_scope": True,
    },
}

THEME_IDS = list(THEMES)

# Whether the item says anything about coming back.
REBOOK_SIGNALS = {
    "WONT_RETURN": "Explicitly says they will not book again / uninstalled / switched away.",
    "WILL_RETURN": "Explicitly says they will book again or recommends repeat use.",
    "REPEAT_USER": "Describes themselves as an existing repeat customer.",
    "UNCLEAR": "No signal about future bookings.",
}

SERVICE_CATEGORIES = [
    "salon_women", "salon_men", "spa_massage", "cleaning", "pest_control",
    "ac_appliance_repair", "electrician_plumber_carpenter", "painting",
    "water_purifier", "smart_locks_products", "other", "unknown",
]


def codebook_text() -> str:
    """Human-readable codebook, used in the LLM prompt and the golden-set sheet."""
    lines = ["PRIMARY THEME (pick exactly one; the main reason expressed):"]
    for tid, t in THEMES.items():
        lines.append(f"- {tid}: {t['definition']}")
    lines.append("\nREBOOK SIGNAL (pick one):")
    for sid, d in REBOOK_SIGNALS.items():
        lines.append(f"- {sid}: {d}")
    lines.append("\nSERVICE CATEGORY: one of " + ", ".join(SERVICE_CATEGORIES))
    return "\n".join(lines)
