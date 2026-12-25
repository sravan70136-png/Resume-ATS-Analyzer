from app.analyzers.content import analyze_content


def test_empty_resume():

    result = analyze_content("")

    assert result["weak_phrases"] == []
    assert result["missing_metrics"] == []
    assert result["long_bullets"] == []
    assert result["repeated_words"] == {}
    assert result["first_person_pronouns"] == []


def test_detect_weak_phrases():

    text = "Responsible for developing applications."

    result = analyze_content(text)

    assert "responsible for" in result["weak_phrases"]


def test_detect_missing_metrics():

    text = "- Developed Python applications"

    result = analyze_content(text)

    assert len(result["missing_metrics"]) == 1


def test_ignore_bullets_with_metrics():

    text = "- Improved application performance by 25%"

    result = analyze_content(text)

    assert result["missing_metrics"] == []


def test_detect_long_bullets():

    text = "- " + "developed applications " * 16

    result = analyze_content(text)

    assert len(result["long_bullets"]) == 1


def test_detect_repeated_words():

    text = "managed managed managed managed developer"

    result = analyze_content(text)

    assert result["repeated_words"]["managed"] == 4


def test_detect_first_person_pronouns():

    text = "I developed applications and managed my projects."

    result = analyze_content(text)

    assert "i" in result["first_person_pronouns"]
    assert "my" in result["first_person_pronouns"]


def test_ignore_common_words_in_repeated_word_analysis():

    text = "The developer worked on the project and the application."

    result = analyze_content(text)

    assert "the" not in result["repeated_words"]

def test_additional_weak_phrases():
    test_cases = [
        "Participated in software development.",
        "In charge of database management.",
        "Worked with Python and Flask.",
        "Dealt with customer issues.",
        "Handled tasks related to testing.",
        "Made improvements to application performance.",
    ]

    for resume_text in test_cases:
        result = analyze_content(resume_text)
        assert result["weak_phrases"]


def test_weak_phrase_detection_is_case_insensitive():
    result = analyze_content(
        "RESPONSIBLE FOR developing applications."
    )

    assert "responsible for" in result["weak_phrases"]

def test_missing_metrics_recognizes_measurement_formats():
    resume_text = """
    - Increased performance by 25%.
    - Managed a team of 12 developers.
    - Reduced processing time by 3 hours.
    - Saved ₹50,000 annually.
    """

    result = analyze_content(resume_text)

    assert result["missing_metrics"] == []


def test_missing_metrics_detects_bullets_without_numbers():
    resume_text = """
    - Developed web applications using Flask.
    - Improved database performance.
    """

    result = analyze_content(resume_text)

    assert len(result["missing_metrics"]) == 2

def test_repeated_technical_skills_are_not_flagged():
    resume_text = """
    Python developer with Python experience.
    Built Python applications using Python and Flask.
    """

    result = analyze_content(resume_text)

    assert "python" not in result["repeated_words"]

def test_detect_additional_first_person_pronouns():
    result = analyze_content(
        "I completed the project myself and we improved our processes ourselves."
    )

    assert "myself" in result["first_person_pronouns"]
    assert "ourselves" in result["first_person_pronouns"]