import re


def parse_questions(text):
    parsed_questions = []

    pattern = re.compile(

        r"Question\s+([A-Z]?\d+)\s*:(.*?)(?=Question\s+[A-Z]?\d+\s*:|End of Answer Sheet|$)",

        re.DOTALL | re.IGNORECASE

    )

    matches = pattern.findall(text)

    for index, match in enumerate(matches):

        question_no = match[0]

        block = match[1].strip()

        # -------------------------
        # SPLIT QUESTION / ANSWER
        # -------------------------

        parts = re.split(

            r"Answer\s*:",

            block,

            maxsplit=1,

            flags=re.IGNORECASE

        )

        question_text = ""

        answer_text = ""

        if len(parts) >= 1:

            question_text = parts[0].strip()

        if len(parts) == 2:
            answer_text = parts[1].strip()
            
        # Remove "End of Section" text and any following headers (like Section B / C)
        if answer_text:
            answer_text = re.sub(r'(?i)End of Section.*', '', answer_text, flags=re.DOTALL).strip()

        # Remove trailing separator lines (e.g. ------ or =====) from the answer
        if answer_text:
            answer_text = re.sub(r'[\s\-_\*#=]{3,}\s*$', '', answer_text)
            answer_text = answer_text.strip()
            
        # Remove separator lines
        if answer_text and all(c in '- ' for c in answer_text):
            answer_text = ""
        
        # If answer is just whitespace, make it truly empty
        if not answer_text or answer_text.isspace():
            answer_text = ""
        
        # -------------------------
        # SECTION
        # -------------------------

        if question_no.startswith("A"):

            section = "A"

        elif question_no.startswith("B"):

            section = "B"

        elif question_no.startswith("C"):

            section = "C"

        else:

            section = "Unknown"

        parsed_questions.append({

            "index": index + 1,

            "question_no": question_no,

            "section": section,

            "question": question_text,

            "answer": answer_text

        })

    return parsed_questions