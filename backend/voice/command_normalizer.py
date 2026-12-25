import re


def normalize_command(command: str) -> str:
    """Normalize misheard voice commands using word-boundary replacement."""
    phrase_fixes = {
        "export to excel": "export_excel",
        "export excel": "export_excel",
        "export pdf": "export_pdf",
        "but in": "question",
        "mor commands": "more",
        "mor command": "more",
        "more comma nds": "more",
        "more comma nd": "more",
        "more comma": "more",
    }

    word_fixes = {
        # Number aliases (misheard words)
        "yo": "two",
        "tim": "ten",
        "then": "ten",
        "too": "two",
        "tu": "two",
        "won": "one",
        "wan": "one",
        "wun": "one",
        "tree": "three",
        "free": "three",
        "thri": "three",
        "fower": "four",
        "fourr": "four",
        "for": "four",
        "fiv": "five",
        "faiv": "five",
        "sicks": "six",
        "sex": "six",
        "siks": "six",
        "sevin": "seven",
        "saven": "seven",
        "sewen": "seven",
        "eit": "eight",
        "aight": "eight",
        "nein": "nine",
        "nin": "nine",
        "nain": "nine",
        "tin": "ten",
        "tenn": "ten",
        "twin": "twenty",
        "tventy": "twenty",

        # Command aliases
        "opener": "open",
        "given": "give",
        "kitchen": "question",
        "questing": "question",
        "moe": "more",

        # Confirmation aliases
        "yep": "yes",
        "yeah": "yes",
        "yup": "yes",
        "nope": "no",
        "nah": "no",
    }

    normalized = command.lower().strip()

    for wrong, correct in phrase_fixes.items():
        normalized = re.sub(rf"\b{re.escape(wrong)}\b", correct, normalized)

    for wrong, correct in word_fixes.items():
        normalized = re.sub(rf"\b{re.escape(wrong)}\b", correct, normalized)

    return normalized