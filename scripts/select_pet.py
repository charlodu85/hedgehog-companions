#!/usr/bin/env python3
"""Suggest a catalog slug from one message. No settings or network access."""

import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
# Preserve word boundaries when removing accents, apostrophes, or punctuation.
WORD = re.compile(r"[a-z0-9]+")
QUOTED = re.compile(r'(?:"[^"\n]*"|«[^»\n]*»|“[^”\n]*”)')


def tokens(text):
    folded = unicodedata.normalize("NFKD", text.casefold())
    folded = "".join(c for c in folded if not unicodedata.combining(c))
    return WORD.findall(folded)


def phrased(text):
    return " " + " ".join(tokens(text)) + " "


def load_config():
    with (ROOT / "catalog.json").open(encoding="utf-8") as file:
        catalog = json.load(file)
    with (ROOT / "topic_rules.json").open(encoding="utf-8") as file:
        config = json.load(file)
    return {entry["slug"] for entry in catalog["companions"]}, config


def recommend(text, current, available, config):
    """Return a change recommendation only for a clear, available match."""
    current = current if current in available else None
    match_text = phrased(QUOTED.sub(" ", text))
    ranked = []
    for slug, groups in config["rules"].items():
        if slug not in available:
            continue
        scores = [
            weight for weight, *phrases in groups
            if any(phrased(phrase) in match_text for phrase in phrases)
        ]
        if scores:
            # Do not reward repetition or multiple synonyms for the same topic.
            ranked.append((max(scores), slug))
    ranked.sort(reverse=True)
    if not ranked or ranked[0][0] < config["minimum_score"]:
        return {"action": "keep", "slug": current, "reason": "low_confidence"}
    best, slug = ranked[0]
    if len(ranked) > 1 and best - ranked[1][0] < config["minimum_margin"]:
        return {"action": "keep", "slug": current, "reason": "ambiguous"}
    if slug == current:
        return {"action": "keep", "slug": current, "reason": "already_selected"}
    return {"action": "select", "slug": slug, "reason": "clear_topic"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current", metavar="SLUG", help="currently active companion")
    parser.add_argument("message", help="one English or French request; use - for stdin")
    args = parser.parse_args()
    available, config = load_config()
    text = sys.stdin.read() if args.message == "-" else args.message
    print(json.dumps(recommend(text, args.current, available, config)))


if __name__ == "__main__":
    main()
