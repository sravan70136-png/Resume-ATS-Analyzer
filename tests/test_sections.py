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