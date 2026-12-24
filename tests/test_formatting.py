from app.analyzers.formatting import analyze_formatting


def test_empty_resume():

    result = analyze_formatting("")

    assert result["word_count"] == 0
    assert len(result["missing_sections"]) == 6
    assert result["length_feedback"] == "Resume text is empty."


def test_detect_missing_sections():

    text = """
    Professional Summary

    Python Developer with experience in web development.
    """

    result = analyze_formatting(text)

    assert "summary" not in result["missing_sections"]
    assert "experience" in result["missing_sections"]


def test_recognize_alternative_section_headings():

    text = """
    Professional Profile
    Employment History
    Academic Background
    Technical Competencies
    """

    result = analyze_formatting(text)

    assert "summary" not in result["missing_sections"]
    assert "experience" not in result["missing_sections"]
    assert "education" not in result["missing_sections"]
    assert "skills" not in result["missing_sections"]


def test_detect_missing_contact_information():

    text = """
    Python Developer

    Skills
    Python, Flask, SQL
    """

    result = analyze_formatting(text)

    assert "email" in result["missing_contact_information"]
    assert "phone" in result["missing_contact_information"]


def test_recognize_contact_information():

    text = """
    Python Developer
    Email: arjun@example.com
    Phone: +91 9876543210
    """

    result = analyze_formatting(text)

    assert result["missing_contact_information"] == []


def test_detect_unusual_characters():

    text = "Python Developer ★"

    result = analyze_formatting(text)

    assert "★" in result["unusual_characters"]


def test_reasonable_resume_length():

    text = "Python developer with software experience. " * 60

    result = analyze_formatting(text)

    assert result["word_count"] > 200
    assert result["length_feedback"] == "Resume length appears reasonable."


def test_short_resume():

    text = "Python Developer with Flask experience."

    result = analyze_formatting(text)

    assert result["length_feedback"] == "Resume appears unusually short."