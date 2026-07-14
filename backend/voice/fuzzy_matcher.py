from rapidfuzz import fuzz


def search_commands(
    command,
    aliases
):

    best_match = None

    best_score = 0

    for intent, phrases in aliases.items():

        for phrase in phrases:

            score = fuzz.ratio(
                command,
                phrase
            )

            if score > best_score:

                best_score = score

                best_match = intent

    return best_match, best_score