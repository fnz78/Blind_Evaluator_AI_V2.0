import re


def extract_student_details(text):

    details = {
        "student_name": "Unknown",
        "register_number": "Unknown",
        "subject": "Unknown"
    }

    # -------------------------
    # STUDENT NAME
    # -------------------------

    name_match = re.search(
        r"Student Name\s*:?\s*([^\n\r]+)",
        text,
        re.IGNORECASE
    )

    if name_match:

        name = name_match.group(1)

        name = re.split(
            r"Register Number|Date|SECTION|Question",
            name,
            flags=re.IGNORECASE
        )[0]

        details["student_name"] = name.strip()

    # -------------------------
    # REGISTER NUMBER
    # -------------------------

    reg_match = re.search(
        r"Register Number\s*:?\s*([^\n\r]+)",
        text,
        re.IGNORECASE
    )

    if reg_match:

        reg = reg_match.group(1)

        reg = re.split(
            r"Date|SECTION|Question",
            reg,
            flags=re.IGNORECASE
        )[0]

        details["register_number"] = reg.strip()

    # -------------------------
    # SUBJECT
    # -------------------------

    subject_match = re.search(
        r"SUBJECT\s*:?\s*([^\n\r]+)",
        text,
        re.IGNORECASE
    )

    if subject_match:

        subject = subject_match.group(1)

        subject = re.split(
            r"Student Name|Register Number|SECTION",
            subject,
            flags=re.IGNORECASE
        )[0]

        subject = subject.replace(
            "STUDENT ANSWER SHEET",
            ""
        )

        details["subject"] = subject.strip()

    return details