"""Fixed wording the app shows, in English and Kiswahili.

The AI does not write any of this. Have a Kiswahili speaker and a vet read the
Kiswahili lines before real farmers use them.
"""

LANGUAGES = ("en", "sw")

TEXT = {
    "vet_today": {
        "en": "Call a vet today.",
        "sw": "Piga simu kwa daktari wa mifugo leo.",
    },
    "report": {
        "en": (
            "If several birds are dying suddenly, or you see twisted necks, a swollen "
            "head or a purple comb, also report to your county veterinary office."
        ),
        "sw": (
            "Ikiwa kuku wengi wanakufa ghafla, au unaona shingo zilizopinda au kichwa "
            "kilichovimba, toa taarifa pia kwa ofisi ya mifugo ya kaunti yako."
        ),
    },
    "always": {
        "en": (
            "This is guidance, not a diagnosis. Your vet may find something different. "
            "Follow your vet's advice over this tool. Ask your vet or agrovet for the "
            "right product and dose, and check the withdrawal period for eggs and meat."
        ),
        "sw": (
            "Huu ni mwongozo tu, si uchunguzi wa daktari. Daktari wako anaweza kupata "
            "tatizo tofauti. Fuata ushauri wa daktari wa mifugo kuliko zana hii. Muulize "
            "daktari au muuzaji wa dawa za mifugo dawa na kipimo sahihi, na uangalie muda "
            "wa kusubiri kabla ya kuuza mayai au nyama."
        ),
    },
    "serious_reason": {
        "en": "The likely disease is a serious contagious one that a vet must confirm.",
        "sw": "Ugonjwa unaowezekana ni hatari na unaambukiza. Daktari wa mifugo lazima athibitishe.",
    },
    "ai_unavailable": {
        "en": "The AI could not be reached just now.",
        "sw": "AI haipatikani kwa sasa.",
    },
    "no_vets": {
        "en": "Contact a veterinary officer or your nearest agrovet today.",
        "sw": "Wasiliana na afisa wa mifugo au duka lako la dawa za mifugo lililo karibu leo.",
    },
    "type_symptoms": {
        "en": "Please type the symptoms you see.",
        "sw": "Tafadhali andika dalili unazoziona.",
    },
    "say_more": {
        "en": "Please say a little more. For example: how old the birds are, what you see, and how many are sick.",
        "sw": "Tafadhali eleza zaidi. Kwa mfano: umri wa kuku, unachoona, na wangapi ni wagonjwa.",
    },
    "too_long": {
        "en": "Please keep it under {n} characters.",
        "sw": "Tafadhali andika chini ya herufi {n}.",
    },
    "bad_language": {
        "en": "Please choose English or Kiswahili.",
        "sw": "Tafadhali chagua Kiingereza au Kiswahili.",
    },
    "photo_type": {
        "en": "Please send a photo (JPG, PNG, WEBP or GIF).",
        "sw": "Tafadhali tuma picha (JPG, PNG, WEBP au GIF).",
    },
    "photo_big": {
        "en": "The photo is too big. Please use a smaller photo.",
        "sw": "Picha ni kubwa sana. Tafadhali tumia picha ndogo.",
    },
    "limit_daily": {
        "en": "The helper has reached its limit for today. Please try again tomorrow.",
        "sw": "Huduma imefikia kikomo cha leo. Tafadhali jaribu tena kesho.",
    },
    "limit_hourly": {
        "en": "You have asked several times in the last hour. Please wait a little and try again.",
        "sw": "Umeuliza mara nyingi katika saa moja iliyopita. Tafadhali subiri kidogo kisha ujaribu tena.",
    },
    "busy": {
        "en": "The service is busy. Please try again in a minute. If you see serious signs, call a vet now.",
        "sw": "Huduma ina shughuli nyingi. Tafadhali jaribu tena baada ya dakika moja. Ukiona dalili hatari, piga simu kwa daktari wa mifugo sasa.",
    },
    "failed": {
        "en": "Something went wrong on our side. Please try again. If you see serious signs, call a vet now.",
        "sw": "Kuna tatizo upande wetu. Tafadhali jaribu tena. Ukiona dalili hatari, piga simu kwa daktari wa mifugo sasa.",
    },
}


def say(key: str, language: str = "en", **values) -> str:
    entry = TEXT[key]
    text = entry.get(language) or entry["en"]
    return text.format(**values) if values else text