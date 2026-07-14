def normalize_command(command):
    fixes = {
        # ============================================
        # NUMBER ALIASES (Misheard numbers)
        # ============================================
        
        "yo": "two",
        "tim": "ten",
        "then": "ten",
        "to": "two",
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
        "for": "four",           # ← This is CRITICAL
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
        "export excel":"export_excel",
        "export pdf":"export_pdf",
        "export to excel":"export_to_excel",
        
        # Commands
        "opener": "open",
        "given": "give",
        "but in": "question",
        "kitchen": "question",
        "questing": "question",
        "mor commands": "more",
        "mor command": "more",
        "more comma": "more",
        "more comma nd": "more",
        "more comma nds": "more",
        "moe": "more",
        
        # Yes/No
        "yep": "yes",
        "yeah": "yes",
        "yup": "yes",
        "nope": "no",
        "nah": "no",
    }
    
    command = command.lower()
    
    for wrong, correct in fixes.items():
        command = command.replace(wrong, correct)
    
    return command