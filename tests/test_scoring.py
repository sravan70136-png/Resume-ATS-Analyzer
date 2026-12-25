from app.scoring import (
    calculate_keyword_score,
    calculate_section_score,
    calculate_formatting_score,
    calculate_content_score,
    calculate_contact_score,
    calculate_ats_score,
    analyze_section_completeness,
    REQUIRED_SECTIONS,
)


def test_keyword_score():

    job_keywords = {
        "python": 3,
        "flask": 2,
    }

    matched_keywords = {
        "python": 3,
        "flask": 1,
    }

    assert calculate_keyword_score(
        job_keywords,
        matched_keywords
    ) == 80.0


def test_empty_keyword_score():

    assert calculate_keyword_score({}, {}) == 0.0


def test_section_score():

    sections = {
        "summary": "Python Developer",
        "experience": "Worked as Python Developer",
        "education": "Bachelor's Degree",
        "skills": "Python, Flask",
        "projects": "",
        "certifications": "",
    }

    assert calculate_section_score(sections) == 66.67


def test_formatting_score():

    formatting = {
        "unusual_characters": ["★"],
        "length_feedback": "Resume length appears reasonable.",
        "heading_feedback": "Resume contains recognizable section headings.",
    }

    assert calculate_formatting_score(formatting) == 95.0


def test_content_score():

    content = {
        "weak_phrases": ["responsible for"],
        "missing_metrics": ["Developed applications"],
        "long_bullets": [],
        "repeated_words": {},
        "first_person_pronouns": ["i"],
    }

    assert calculate_content_score(content) == 89.0


def test_contact_score():

    resume_text = """
    Email: arjun@example.com
    Phone: +91 9876543210
    LinkedIn: https://linkedin.com/in/arjun
    """

    formatting = {
        "missing_contact_information": []
    }

    assert calculate_contact_score(
        resume_text,
        formatting
    ) == 100.0


def test_overall_ats_score():

    job_keywords = {
        "python": 3,
        "flask": 2,
    }

    matched_keywords = {
        "python": 3,
        "flask": 2,
    }

    sections = {
        "summary": "Python Developer",
        "experience": "Python Developer",
        "education": "B.Tech",
        "skills": "Python, Flask",
        "projects": "Resume Analyzer",
        "certifications": "Python Certification",
    }

    formatting = {
        "unusual_characters": [],
        "length_feedback": "Resume length appears reasonable.",
        "heading_feedback": "Resume contains recognizable section headings.",
        "missing_contact_information": [],
    }

    content = {
        "weak_phrases": [],
        "missing_metrics": [],
        "long_bullets": [],
        "repeated_words": {},
        "first_person_pronouns": [],
    }

    resume_text = """
    arjun@example.com
    +91 9876543210
    https://linkedin.com/in/arjun
    """

    result = calculate_ats_score(
        job_keywords,
        matched_keywords,
        sections,
        formatting,
        content,
        resume_text,
    )

    assert result["overall_score"] == 100.0

    assert result["category_scores"]["keyword_matching"] == 100.0
    assert result["category_scores"]["section_completeness"] == 100.0
    assert result["category_scores"]["ats_formatting"] == 100.0
    assert result["category_scores"]["content_quality"] == 100.0
    assert result["category_scores"]["contact_information"] == 100.0

    assert result["weighted_scores"]["keyword_matching"] == 40.0
    assert result["weighted_scores"]["section_completeness"] == 15.0
    assert result["weighted_scores"]["ats_formatting"] == 20.0
    assert result["weighted_scores"]["content_quality"] == 15.0
    assert result["weighted_scores"]["contact_information"] == 10.0

    assert sum(result["weighted_scores"].values()) == 100.0


def test_scoring_weights_total_100():

    from app.scoring import SCORING_WEIGHTS

    assert sum(SCORING_WEIGHTS.values()) == 100

def test_section_score_with_actual_section_names():

    sections = {
        "professional_summary": "Python Developer",
        "work_experience": "Software Developer",
        "education": "B.Tech",
        "skills": "Python, Flask",
        "projects": "Resume Analyzer",
        "certifications": "Python Certification",
    }

    assert calculate_section_score(sections) == 100.0

def test_section_completeness_analysis():

    sections = {
        "professional_summary": "Python Developer",
        "work_experience": "Software Developer",
        "education": "B.Tech",
        "skills": "Python, Flask",
    }

    result = analyze_section_completeness(sections)

    assert result["total_sections"] == 6

    assert result["present_sections"] == [
        "summary",
        "experience",
        "education",
        "skills",
    ]

    assert result["missing_sections"] == [
        "projects",
        "certifications",
    ]

    assert result["completion_percentage"] == 66.67

def test_empty_section_completeness():

    result = analyze_section_completeness({})

    assert result["present_sections"] == []

    assert result["missing_sections"] == REQUIRED_SECTIONS

    assert result["completion_percentage"] == 0.0