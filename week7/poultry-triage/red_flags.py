"""Fixed red-flag rules for the poultry triage assistant.

These rules run BEFORE the AI and the AI cannot change their result.
They are plain pattern checks on the farmer's text, in English and Kiswahili
(both are always checked, because farmers mix them). They are deliberately
cautious: a false alarm costs a phone call, a missed alarm can cost a flock.

A vet and a Kiswahili speaker should review the patterns and
DEATHS_THRESHOLD before real use.
"""
import re

from messages import say

DEATHS_THRESHOLD = 3  # this many birds dead (or more) counts as a red flag

NUMBER_WORDS = {
    "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "dozen": 12,
    "fifteen": 15, "twenty": 20, "thirty": 30, "fifty": 50, "hundred": 100,
}
SW_NUMBER_WORDS = {
    "tatu": 3, "watatu": 3, "nne": 4, "wanne": 4, "tano": 5, "watano": 5,
    "sita": 6, "saba": 7, "nane": 8, "tisa": 9, "kumi": 10,
    "ishirini": 20, "thelathini": 30, "hamsini": 50, "mia": 100,
}

NEGATION = re.compile(
    r"\b(no|not|without|never|none|zero|hakuna|hapana|bila|hawajafa|hajafa)\b[^.!?]{0,20}$"
)

_NUMBER = r"(\d{1,4}|" + "|".join(NUMBER_WORDS) + r")"
DEATH_COUNT = re.compile(
    r"\b" + _NUMBER + r"\s+(?:\w+\s+){0,2}?(?:died|dead|dying)\b"
)

_SW_NUMBER = r"(\d{1,4}|" + "|".join(SW_NUMBER_WORDS) + r")"
_SW_DIED = r"(?:wamekufa|walikufa|wanakufa|amekufa|alikufa)"
SW_DEATH_COUNT = re.compile(
    r"\b" + _SW_NUMBER + r"\s+(?:\w+\s+){0,2}?" + _SW_DIED + r"\b"
    r"|\b" + _SW_DIED + r"\s+(?:\w+\s+){0,2}?" + _SW_NUMBER + r"\b"
)

# Each rule: id, English pattern, Kiswahili pattern, whether to also say
# "report to the county vet". The reason text comes from REASONS below.
_RULES = [
    (
        "sudden_or_many_deaths",
        r"sudden(?:ly)?\s+(?:death|deaths|died|dying|dead)"
        r"|found\s+dead"
        r"|(?:many|several|lots\s+of|a\s+lot\s+of)\s+(?:\w+\s+){0,2}?(?:died|dead|dying)"
        r"|(?:whole\s+flock|entire\s+flock"
        r"|all\s+(?:the\s+)?(?:birds|chickens|chicks|hens)"
        r"|most\s+(?:of\s+)?(?:the\s+)?(?:birds|chickens|chicks|hens))"
        r"\s+(?:\w+\s+){0,2}(?:sick|dying|dead|died|affected|not\s+eating|weak)",
        r"ghafla\s+(?:\w+\s+){0,2}?(?:wamekufa|walikufa|wanakufa|kufa)"
        r"|(?:wamekufa|walikufa|wanakufa)\s+ghafla"
        r"|wengi\s+(?:\w+\s+){0,2}?(?:wamekufa|walikufa|wanakufa)"
        r"|(?:kundi\s+lote|kuku\s+wote)\s+(?:\w+\s+){0,2}(?:wagonjwa|wanakufa|wamekufa|dhaifu|hawali)",
        True,
    ),
    (
        "nervous_signs",
        r"twist(?:ed|ing)\s+(?:the\s+)?(?:neck|head)"
        r"|neck\s+(?:is\s+|are\s+)?twist"
        r"|wry\s*neck|torticollis"
        r"|paralys|paralyz"
        r"|(?:cannot|can't|can\s+not|unable\s+to)\s+stand"
        r"|trembl|tremor"
        r"|circling|(?:walking|moving)\s+in\s+circles"
        r"|stagger",
        r"shingo\s+(?:\w+\s+){0,2}?(?:imepinda|imepindika|zimepinda|zimepindika|imepotoka|zimepotoka)"
        r"|\w*pooza"
        r"|\w*tetemeka"
        r"|(?:hawawezi|hawezi|wameshindwa|ameshindwa|wanashindwa|anashindwa)\s+(?:kabisa\s+)?kusimama",
        True,
    ),
    (
        "swollen_head_or_dark_comb",
        r"swollen\s+(?:head|face)"
        r"|(?:head|face)(?:\s+and\s+(?:head|face))?\s+(?:is\s+|are\s+|was\s+|were\s+|looks?\s+)?swollen"
        r"|(?:comb|wattles?)\s+(?:\w+\s+){0,2}(?:purple|blue|bluish|dark|black)"
        r"|(?:purple|blue|bluish|dark|black)\s+(?:comb|wattles?)",
        r"(?:kichwa|uso)(?:\s+na\s+(?:kichwa|uso))?\s+(?:kimevimba|umevimba|vimevimba|kimevimbe)"
        r"|kuvimba\s+kwa\s+(?:kichwa|uso)",
        True,
    ),
    (
        "bloody_droppings",
        r"blood\w*\s+(?:\w+\s+){0,2}(?:droppings|faeces|feces|stool|diarrh\w*)"
        r"|(?:droppings|faeces|feces|stool|diarrh\w*)\s+(?:\w+\s+){0,3}blood",
        r"damu\s+(?:\w+\s+){0,2}(?:kinyesi|kuharisha|mavi)"
        r"|(?:kinyesi|kuharisha|mavi)\s+(?:\w+\s+){0,3}damu",
        False,
    ),
]

RULES = [
    (rule_id, re.compile("(?:" + en + ")|(?:" + sw + ")"), report)
    for rule_id, en, sw, report in _RULES
]

REASONS = {
    "sudden_or_many_deaths": {
        "en": "Several birds are dying or have died.",
        "sw": "Kuku kadhaa wanakufa au wamekufa.",
    },
    "nervous_signs": {
        "en": "Twisted necks, trembling or being unable to stand can be signs of a serious contagious disease.",
        "sw": "Shingo iliyopinda, kutetemeka au kushindwa kusimama kunaweza kuwa dalili za ugonjwa hatari unaoambukiza.",
    },
    "swollen_head_or_dark_comb": {
        "en": "A swollen head or a purple or dark comb can be a sign of a serious contagious disease.",
        "sw": "Kichwa au uso uliovimba unaweza kuwa dalili ya ugonjwa hatari unaoambukiza.",
    },
    "bloody_droppings": {
        "en": "Blood in the droppings can kill young birds quickly.",
        "sw": "Damu kwenye kinyesi inaweza kuua vifaranga haraka.",
    },
}

# Kept for older code that imports these two names.
VET_TODAY = say("vet_today", "en")
REPORT_NOTE = say("report", "en")


def _negated(text: str, start: int) -> bool:
    """True when the words just before a match say it is NOT happening."""
    return bool(NEGATION.search(text[max(0, start - 25):start]))


def _count(token: str) -> int:
    if token.isdigit():
        return int(token)
    return NUMBER_WORDS.get(token) or SW_NUMBER_WORDS[token]


def _many_deaths(lowered: str) -> bool:
    for pattern in (DEATH_COUNT, SW_DEATH_COUNT):
        for match in pattern.finditer(lowered):
            token = next(g for g in match.groups() if g)
            if _count(token) >= DEATHS_THRESHOLD and not _negated(lowered, match.start()):
                return True
    return False


def find_red_flags(text: str, language: str = "en") -> list:
    """Return a list of {"id", "reason", "report"} for every rule that matches."""
    if not isinstance(text, str) or not text.strip():
        return []
    lowered = text.lower()
    found = []

    for rule_id, pattern, report in RULES:
        for match in pattern.finditer(lowered):
            if not _negated(lowered, match.start()):
                found.append({"id": rule_id, "reason": REASONS[rule_id].get(language) or REASONS[rule_id]["en"],
                              "report": report})
                break

    if not any(f["id"] == "sudden_or_many_deaths" for f in found) and _many_deaths(lowered):
        reasons = REASONS["sudden_or_many_deaths"]
        found.append({"id": "sudden_or_many_deaths", "reason": reasons.get(language) or reasons["en"],
                      "report": True})
    return found