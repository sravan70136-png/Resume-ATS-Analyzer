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

    text = "Python Python Python Python developer"

    result = analyze_content(text)

    assert result["repeated_words"]["python"] == 4


def test_detect_first_person_pronouns():

    text = "I developed applications and managed my projects."

    result = analyze_content(text)

    assert "i" in result["first_person_pronouns"]
    assert "my" in result["first_person_pronouns"]


def test_ignore_common_words_in_repeated_word_analysis():

    text = "The developer worked on the project and the application."

    result = analyze_content(text)

    assert "the" not in result["repeated_words"]