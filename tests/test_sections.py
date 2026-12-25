from app.analyzers.sections import detect_sections


def test_standard_section_detection():

    resume_text = """
    PROFESSIONAL SUMMARY
    Python developer with Flask experience.

    WORK EXPERIENCE
    Software Developer at ABC Technologies.

    EDUCATION
    B.Tech in Computer Science.

    SKILLS
    Python, Flask, SQL.
    """

    result = detect_sections(resume_text)

    assert result["professional_summary"] == (
        "Python developer with Flask experience."
    )

    assert result["work_experience"] == (
        "Software Developer at ABC Technologies."
    )

    assert result["education"] == (
        "B.Tech in Computer Science."
    )

    assert result["skills"] == "Python, Flask, SQL."


def test_empty_resume():

    result = detect_sections("")

    assert result == {}


def test_whitespace_only_resume():

    result = detect_sections("   \n   \n   ")

    assert result == {}


def test_repeated_section_headings():

    resume_text = """
    SKILLS
    Python
    Flask

    PROJECTS
    Resume Analyzer

    SKILLS
    SQL
    JavaScript
    """

    result = detect_sections(resume_text)

    assert result["skills"] == (
        "Python\nFlask\nSQL\nJavaScript"
    )

    assert result["projects"] == "Resume Analyzer"


def test_additional_sections():

    resume_text = """
    ACHIEVEMENTS
    Employee of the Year.

    PUBLICATIONS
    Published a research paper.

    VOLUNTEER EXPERIENCE
    Community education volunteer.

    AWARDS
    Academic excellence award.
    """

    result = detect_sections(resume_text)

    assert "achievements" in result
    assert "publications" in result
    assert "volunteer_experience" in result
    assert "awards" in result

def test_alternative_summary_heading():
    result = detect_sections(
        "CAREER SUMMARY\nPython developer with Flask experience."
    )

    assert result["professional_summary"] == (
        "Python developer with Flask experience."
    )


def test_alternative_experience_heading():
    result = detect_sections(
        "EMPLOYMENT HISTORY\nSoftware Developer at ABC Technologies."
    )

    assert result["work_experience"] == (
        "Software Developer at ABC Technologies."
    )


def test_alternative_skills_heading():
    result = detect_sections(
        "AREAS OF EXPERTISE\nPython, Flask, SQL."
    )

    assert result["skills"] == "Python, Flask, SQL."


def test_alternative_projects_heading():
    result = detect_sections(
        "KEY PROJECTS\nResume ATS Analyzer."
    )

    assert result["projects"] == "Resume ATS Analyzer."


def test_alternative_certifications_heading():
    result = detect_sections(
        "PROFESSIONAL CERTIFICATIONS\nAWS Certified Developer."
    )

    assert result["certifications"] == "AWS Certified Developer."

def test_bullet_prefixed_section_heading():
    result = detect_sections(
        "• Skills\nPython, Flask, SQL."
    )

    assert result["skills"] == "Python, Flask, SQL."

def test_asterisk_and_hyphen_prefixed_headings():
    resume_text = """
    * EDUCATION
    B.Tech in Computer Science.

    - TECHNICAL SKILLS
    Python, Flask, SQL.
    """

    result = detect_sections(resume_text)

    assert result["education"] == "B.Tech in Computer Science."
    assert result["skills"] == "Python, Flask, SQL."