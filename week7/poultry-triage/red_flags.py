"""Fixed red-flag rules for the poultry triage assistant.

These rules run BEFORE the AI and the AI cannot change their result.
They are plain pattern checks on the farmer's text. They are deliberately
cautious: a false alarm costs a phone call, a missed alarm can cost a flock.

A vet should review the patterns and DEATHS_THRESHOLD before real use.
"""
import re

DEATHS_THRESHOLD = 3  # this many birds dead (or more) counts as a red flag

NUMBER_WORDS = {
    "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "dozen": 12,
    "fifteen": 15, "twenty": 20, "thirty": 30, "fifty": 50, "hundred": 100,
}

NEGATION = re.compile(r"\b(no|not|without|never|none|zero)\b[^.!?]{0,20}$")

_NUMBER = r"(\d{1,4}|" + "|".join(NUMBER_WORDS) + r")"
DEATH_COUNT = re.compile(
    r"\b" + _NUMBER + r"\s+(?:\w+\s+){0,2}?(?:died|dead|dying)\b"
)

# (id, pattern, why it matters, whether to also say "report to the county vet")
RULES = [
    (
        "sudden_or_many_deaths",
        re.compile(
            r"sudden(?:ly)?\s+(?:death|deaths|died|dying|dead)"
            r"|found\s+dead"
            r"|(?:many|several|lots\s+of|a\s+lot\s+of)\s+(?:\w+\s+){0,2}?(?:died|dead|dying)"
            r"|(?:whole\s+flock|entire\s+flock"
            r"|all\s+(?:the\s+)?(?:birds|chickens|chicks|hens)"
            r"|most\s+(?:of\s+)?(?:the\s+)?(?:birds|chickens|chicks|hens))"
            r"\s+(?:\w+\s+){0,2}(?:sick|dying|dead|died|affected|not\s+eating|weak)"
        ),
        "Several birds are dying or have died.",
        True,
    ),
    (
        "nervous_signs",
        re.compile(
            r"twist(?:ed|ing)\s+(?:the\s+)?(?:neck|head)"
            r"|neck\s+(?:is\s+|are\s+)?twist"
            r"|wry\s*neck|torticollis"
            r"|paralys|paralyz"
            r"|(?:cannot|can't|can\s+not|unable\s+to)\s+stand"
            r"|trembl|tremor"
            r"|circling|(?:walking|moving)\s+in\s+circles"
            r"|stagger"
        ),
        "Twisted necks, trembling or being unable to stand can be signs of a serious contagious disease.",
        True,
    ),
    (
        "swollen_head_or_dark_comb",
        re.compile(
            r"swollen\s+(?:head|face)"
            r"|(?:head|face)(?:\s+and\s+(?:head|face))?\s+(?:is\s+|are\s+|was\s+|were\s+|looks?\s+)?swollen"
            r"|(?:comb|wattles?)\s+(?:\w+\s+){0,2}(?:purple|blue|bluish|dark|black)"
            r"|(?:purple|blue|bluish|dark|black)\s+(?:comb|wattles?)"
        ),
        "A swollen head or a purple or dark comb can be a sign of a serious contagious disease.",
        True,
    ),
    (
        "bloody_droppings",
        re.compile(
            r"blood\w*\s+(?:\w+\s+){0,2}(?:droppings|faeces|feces|stool|diarrh\w*)"
            r"|(?:droppings|faeces|feces|stool|diarrh\w*)\s+(?:\w+\s+){0,3}blood"
        ),
        "Blood in the droppings can kill young birds quickly.",
        False,
    ),
]

VET_TODAY = "Call a vet today."
REPORT_NOTE = (
    "If several birds are dying suddenly, or you see twisted necks, a swollen "
    "head or a purple comb, also report to your county veterinary office."
)


def _negated(text: str, start: int) -> bool:
    """True when the words just before a match say it is NOT happening."""
    return bool(NEGATION.search(text[max(0, start - 25):start]))


def _count(token: str) -> int:
    return int(token) if token.isdigit() else NUMBER_WORDS[token]


def find_red_flags(text: str) -> list:
    """Return a list of {"id", "reason", "report"} for every rule that matches."""
    if not isinstance(text, str) or not text.strip():
        return []
    lowered = text.lower()
    found = []

    for rule_id, pattern, reason, report in RULES:
        for match in pattern.finditer(lowered):
            if not _negated(lowered, match.start()):
                found.append({"id": rule_id, "reason": reason, "report": report})
                break

    if not any(f["id"] == "sudden_or_many_deaths" for f in found):
        for match in DEATH_COUNT.finditer(lowered):
            if _count(match.group(1)) >= DEATHS_THRESHOLD and not _negated(lowered, match.start()):
                found.append({
                    "id": "sudden_or_many_deaths",
                    "reason": RULES[0][2],
                    "report": True,
                })
                break
    return found