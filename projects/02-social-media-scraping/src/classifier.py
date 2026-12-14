"""Campaign/pillar classification rules for content labels."""
from __future__ import annotations

import re

from shared.python.helpers import clean_text

CAMPAIGN_KEYWORDS: list[str] = ["campaign x", "promo", "launch"]


def find_matching_keywords(text, keywords):
    text_lower = clean_text(text).lower()
    return [kw for kw in keywords if kw.lower() in text_lower]


def make_classifier(campaign_keywords=None, orchestration_rules=None):
    campaign_keywords = campaign_keywords if campaign_keywords is not None else CAMPAIGN_KEYWORDS
    orchestration_rules = orchestration_rules or []

    def classify(text):
        text_clean = clean_text(text)
        text_lower = text_clean.lower()
        matched = find_matching_keywords(text_lower, campaign_keywords)

        for rule in orchestration_rules:
            for pattern in rule["patterns"]:
                if re.search(pattern, text_lower, flags=re.IGNORECASE):
                    return "Yes", rule["pillar"], f"rule_match: {pattern}", ", ".join(matched)

        if matched:
            return "Yes", "Need Manual Review", "keyword_match", ", ".join(matched)

        return "No", "Non-Campaign / Need Review", "no_keyword_detected", ""

    return classify
