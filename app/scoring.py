import re


# Agreed scoring weights
SCORING_WEIGHTS = {
    "keyword_matching": 40,
    "section_completeness": 15,
    "ats_formatting": 20,
    "content_quality": 15,
    "contact_information": 10,
}


# Important resume sections
REQUIRED_SECTIONS = [
    "summary",
    "experience",
    "education",
    "skills",
    "projects",
    "certifications",
]

SECTION_ALIASES = {
    "summary": [
        "summary",
        "professional_summary",
    ],
    "experience": [
        "experience",
        "work_experience",
    ],
    "education": [
        "education",
    ],
    "skills": [
        "skills",
    ],
    "projects": [
        "projects",
    ],
    "certifications": [
        "certifications",
    ],
}


def calculate_keyword_score(job_keywords, matched_keywords):
    """Calculate keyword matching percentage."""

    if not job_keywords:
        return 0.0

    total_frequency = sum(job_keywords.values())

    if total_frequency == 0:
        return 0.0

    matched_frequency = sum(matched_keywords.values())

    return round(
        (matched_frequency / total_frequency) * 100,
        2
    )


def analyze_section_completeness(detected_sections):
    """
    Analyze the presence of required resume sections.

    Supports alternative section names returned by
    the section detection module.
    """

    present_sections = []
    missing_sections = []

    detected_sections = detected_sections or {}

    for section, aliases in SECTION_ALIASES.items():

        section_found = any(
            detected_sections.get(alias)
            for alias in aliases
        )

        if section_found:
            present_sections.append(section)
        else:
            missing_sections.append(section)

    total_sections = len(REQUIRED_SECTIONS)

    percentage = round(
        (len(present_sections) / total_sections) * 100,
        2
    )

    return {
        "total_sections": total_sections,
        "present_sections": present_sections,
        "missing_sections": missing_sections,
        "completion_percentage": percentage,
    }


def calculate_section_score(detected_sections):
    """Calculate resume section completeness."""

    section_analysis = analyze_section_completeness(
        detected_sections
    )

    return section_analysis["completion_percentage"]


def calculate_formatting_score(formatting_analysis):
    """Calculate ATS formatting score."""

    if not formatting_analysis:
        return 0.0

    score = 100

    # Penalize unusual characters
    unusual_count = len(
        formatting_analysis.get("unusual_characters", [])
    )

    score -= min(unusual_count * 5, 20)

    # Penalize unusual resume length
    length_feedback = formatting_analysis.get(
        "length_feedback", ""
    )

    if length_feedback == "Resume appears unusually short.":
        score -= 15

    elif length_feedback == "Resume may be excessively long.":
        score -= 15

    elif length_feedback == "Resume text is empty.":
        return 0.0

    # Penalize poor heading structure
    heading_feedback = formatting_analysis.get(
        "heading_feedback", ""
    )

    if heading_feedback == "No recognizable standard section headings found.":
        score -= 15

    elif heading_feedback == "Some standard section headings may be missing.":
        score -= 8

    return max(0.0, round(score, 2))


def calculate_content_score(content_analysis):
    """Calculate resume content quality score."""

    if not content_analysis:
        return 0.0

    score = 100

    # Weak phrases
    weak_count = len(
        content_analysis.get("weak_phrases", [])
    )

    score -= min(weak_count * 5, 20)

    # Bullet points without measurable indicators
    missing_metrics_count = len(
        content_analysis.get("missing_metrics", [])
    )

    score -= min(missing_metrics_count * 3, 24)

    # Long bullet points
    long_bullet_count = len(
        content_analysis.get("long_bullets", [])
    )

    score -= min(long_bullet_count * 4, 20)

    # Repeated words
    repeated_words_count = len(
        content_analysis.get("repeated_words", {})
    )

    score -= min(repeated_words_count * 3, 15)

    # First-person pronouns
    pronoun_count = len(
        content_analysis.get("first_person_pronouns", [])
    )

    score -= min(pronoun_count * 3, 12)

    return max(0.0, round(score, 2))


def calculate_contact_score(resume_text, formatting_analysis):
    """Calculate contact information and professional links score."""

    if not resume_text:
        return 0.0

    score = 0

    # Email: 4 points
    email_pattern = (
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    )

    if re.search(email_pattern, resume_text):
        score += 4

    # Phone: 3 points
    if "phone" not in formatting_analysis.get(
        "missing_contact_information", []
    ):
        score += 3

    # Professional links: 3 points
    link_pattern = (
        r"(?:https?://)?(?:www\.)?"
        r"(?:linkedin\.com|github\.com|"
        r"gitlab\.com|portfolio\.)"
    )

    if re.search(link_pattern, resume_text, re.IGNORECASE):
        score += 3

    return float(score * 10)


def calculate_ats_score(
    job_keywords,
    matched_keywords,
    detected_sections,
    formatting_analysis,
    content_analysis,
    resume_text,
):
    """
    Calculate the overall ATS compatibility score.

    Returns individual category scores and weighted overall score.
    """

    category_scores = {
        "keyword_matching": calculate_keyword_score(
            job_keywords,
            matched_keywords
        ),

        "section_completeness": calculate_section_score(
            detected_sections
        ),

        "ats_formatting": calculate_formatting_score(
            formatting_analysis
        ),

        "content_quality": calculate_content_score(
            content_analysis
        ),

        "contact_information": calculate_contact_score(
            resume_text,
            formatting_analysis
        ),
    }

    overall_score = sum(
        category_scores[category] * weight
        for category, weight in SCORING_WEIGHTS.items()
    ) / 100

    return {
        "overall_score": round(overall_score, 2),
        "category_scores": category_scores,
        "scoring_weights": SCORING_WEIGHTS.copy(),
        "weighted_scores": {
            category: round(
                category_scores[category] * weight / 100,
                2
            )
            for category, weight in SCORING_WEIGHTS.items()
        },
    }