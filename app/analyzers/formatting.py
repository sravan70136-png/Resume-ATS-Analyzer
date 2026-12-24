import re


# Standard resume sections and their alternative headings
STANDARD_SECTIONS = {
    "summary": [
        "summary",
        "professional summary",
        "career summary",
        "profile",
        "professional profile",
        "objective",
        "career objective",
    ],

    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
    ],

    "education": [
        "education",
        "academic background",
        "educational qualifications",
    ],

    "skills": [
        "skills",
        "technical skills",
        "core competencies",
        "technical competencies",
    ],

    "projects": [
        "projects",
        "personal projects",
        "academic projects",
        "project experience",
    ],

    "certifications": [
        "certifications",
        "certificates",
        "professional certifications",
    ],
}


def analyze_formatting(resume_text):
    """
    Analyze basic ATS readability and formatting indicators.
    """

    if not resume_text or not resume_text.strip():
        return {
            "missing_sections": list(STANDARD_SECTIONS.keys()),
            "missing_contact_information": [],
            "unusual_characters": [],
            "word_count": 0,
            "length_feedback": "Resume text is empty.",
            "heading_feedback": "No recognizable resume headings found.",
        }

    normalized_text = resume_text.casefold()

    # 1. Identify missing standard sections
    missing_sections = []

    lines = [
        line.strip().casefold()
        for line in resume_text.splitlines()
        if line.strip()
    ]

    for section, alternatives in STANDARD_SECTIONS.items():

        section_found = any(
            line in alternatives
            for line in lines
        )

        if not section_found:
            missing_sections.append(section)

    # 2. Check contact information
    missing_contact_information = []

    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

    phone_pattern = r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"

    if not re.search(email_pattern, resume_text):
        missing_contact_information.append("email")

    if not re.search(phone_pattern, resume_text):
        missing_contact_information.append("phone")

    # 3. Identify potentially unusual characters
    unusual_characters = sorted({
        character
        for character in resume_text
        if not (
            character.isalnum()
            or character.isspace()
            or character in ".,;:!?-_/()[]{}@#+%&'$₹"
        )
    })

    # 4. Calculate word count
    words = re.findall(r"\b[\w+#.-]+\b", normalized_text)

    word_count = len(words)

    if word_count < 200:
        length_feedback = "Resume appears unusually short."

    elif word_count > 1000:
        length_feedback = "Resume may be excessively long."

    else:
        length_feedback = "Resume length appears reasonable."

    # 5. Check recognizable section headings
    recognized_sections = (
        len(STANDARD_SECTIONS) - len(missing_sections)
    )

    if recognized_sections == 0:
        heading_feedback = "No recognizable standard section headings found."

    elif recognized_sections < 3:
        heading_feedback = "Some standard section headings may be missing."

    else:
        heading_feedback = "Resume contains recognizable section headings."

    return {
        "missing_sections": missing_sections,
        "missing_contact_information": missing_contact_information,
        "unusual_characters": unusual_characters,
        "word_count": word_count,
        "length_feedback": length_feedback,
        "heading_feedback": heading_feedback,
    }