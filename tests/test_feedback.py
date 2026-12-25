from app.feedback import generate_feedback


def test_empty_analysis_returns_empty_feedback():

    feedback = generate_feedback(
        content_analysis={},
        formatting_analysis={},
        missing_keywords=[]
    )

    assert feedback == []


def test_missing_keywords_generate_feedback():

    feedback = generate_feedback(
        content_analysis={},
        formatting_analysis={},
        missing_keywords=["python", "flask"]
    )

    assert len(feedback) == 1
    assert feedback[0]["category"] == "Keyword Optimization"
    assert feedback[0]["priority"] == "High"
    assert "python" in feedback[0]["recommendation"]


def test_missing_sections_generate_feedback():

    feedback = generate_feedback(
        content_analysis={},
        formatting_analysis={
            "missing_sections": ["education", "certifications"]
        },
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Resume Structure"
        for item in feedback
    )

    assert any(
        "education" in item["recommendation"]
        for item in feedback
    )


def test_missing_contact_information_generates_feedback():

    feedback = generate_feedback(
        content_analysis={},
        formatting_analysis={
            "missing_contact_information": ["email", "phone"]
        },
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Contact Information"
        for item in feedback
    )


def test_weak_phrases_generate_feedback():

    feedback = generate_feedback(
        content_analysis={
            "weak_phrases": ["responsible for", "worked on"]
        },
        formatting_analysis={},
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Content Quality"
        for item in feedback
    )

    assert any(
        "managed" in item["recommendation"]
        for item in feedback
    )


def test_missing_metrics_generate_feedback():

    feedback = generate_feedback(
        content_analysis={
            "missing_metrics": [
                "- Developed applications using Python."
            ]
        },
        formatting_analysis={},
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Achievement Optimization"
        for item in feedback
    )


def test_long_bullets_generate_feedback():

    feedback = generate_feedback(
        content_analysis={
            "long_bullets": [
                "- Developed and maintained multiple applications."
            ]
        },
        formatting_analysis={},
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Readability"
        for item in feedback
    )


def test_repeated_words_generate_feedback():

    feedback = generate_feedback(
        content_analysis={
            "repeated_words": {
                "python": 5,
                "developed": 4
            }
        },
        formatting_analysis={},
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Vocabulary Improvement"
        for item in feedback
    )


def test_first_person_pronouns_generate_feedback():

    feedback = generate_feedback(
        content_analysis={
            "first_person_pronouns": ["i", "my"]
        },
        formatting_analysis={},
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Professional Writing"
        for item in feedback
    )


def test_unusual_characters_generate_feedback():

    feedback = generate_feedback(
        content_analysis={},
        formatting_analysis={
            "unusual_characters": ["★", "✓"]
        },
        missing_keywords=[]
    )

    assert any(
        item["category"] == "ATS Formatting"
        for item in feedback
    )


def test_short_resume_generates_feedback():

    feedback = generate_feedback(
        content_analysis={},
        formatting_analysis={
            "length_feedback": "Resume appears unusually short."
        },
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Resume Length"
        for item in feedback
    )


def test_long_resume_generates_feedback():

    feedback = generate_feedback(
        content_analysis={},
        formatting_analysis={
            "length_feedback": "Resume may be excessively long."
        },
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Resume Length"
        for item in feedback
    )


def test_missing_headings_generate_feedback():

    feedback = generate_feedback(
        content_analysis={},
        formatting_analysis={
            "heading_feedback": (
                "No recognizable standard section headings found."
            )
        },
        missing_keywords=[]
    )

    assert any(
        item["category"] == "Resume Structure"
        for item in feedback
    )