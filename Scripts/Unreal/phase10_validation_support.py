"""Expected copy and scores for the final campaign's three new visits."""
import json
from pathlib import Path

from phase5a_reaction_content import CATALOGUE

CUSTOMERS = json.loads(Path(__file__).with_name("phase10_customer_content.json").read_text(encoding="utf-8"))
CLASSES = dict(zip("DEF", ("BP_Customer04", "BP_Customer05", "BP_Customer06"), strict=True))


def final_score(identity, rid):
    _, _, genre, mood, theme, _, _ = CATALOGUE[rid]
    return sum(expected == actual for expected, actual in zip(CUSTOMERS[identity]["tags"], (mood, genre, theme), strict=True))
