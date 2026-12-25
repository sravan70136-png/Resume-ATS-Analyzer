from app.feedback import generate_feedback

from app.feedback import (
    generate_feedback,
    generate_resume_summary
)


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

def test_resume_summary_with_all_strengths():

    summary = generate_resume_summary(
        matched_keywords={"python": 2, "flask": 1},
        missing_keywords=[],
        section_analysis={
            "present_sections": [
                "summary",
                "experience",
                "education",
                "skills",
                "projects",
                "certifications"
            ],
            "missing_sections": [],
            "completion_percentage": 100.0
        },
        content_analysis={
            "weak_phrases": [],
            "missing_metrics": [],
            "long_bullets": []
        },
        formatting_analysis={
            "unusual_characters": []
        }
    )

    assert len(summary["strengths"]) > 0
    assert summary["areas_for_improvement"] == []


def test_resume_summary_with_missing_keywords():

    summary = generate_resume_summary(
        matched_keywords={"python": 2},
        missing_keywords={"flask": 1, "sql": 2},
        section_analysis={},
        content_analysis={},
        formatting_analysis={}
    )

    assert len(summary["strengths"]) > 0
    assert any(
        "missing 2" in item
        for item in summary["areas_for_improvement"]
    )


def test_resume_summary_with_missing_sections():

    summary = generate_resume_summary(
        matched_keywords={},
        missing_keywords=[],
        section_analysis={
            "present_sections": [
                "summary",
                "experience"
            ],
            "missing_sections": [
                "education",
                "skills",
                "projects",
                "certifications"
            ],
            "completion_percentage": 33.33
        },
        content_analysis={},
        formatting_analysis={}
    )

    assert any(
        "education" in item
        for item in summary["areas_for_improvement"]
    )


def test_resume_summary_with_content_issues():

    summary = generate_resume_summary(
        matched_keywords={},
        missing_keywords=[],
        section_analysis={},
        content_analysis={
            "weak_phrases": ["responsible for"],
            "missing_metrics": ["Developed applications"],
            "long_bullets": ["Long bullet point"]
        },
        formatting_analysis={}
    )

    assert len(summary["areas_for_improvement"]) == 3


def test_resume_summary_with_formatting_issues():

    summary = generate_resume_summary(
        matched_keywords={},
        missing_keywords=[],
        section_analysis={},
        content_analysis={},
        formatting_analysis={
            "unusual_characters": ["★", "✓"]
        }
    )

    assert any(
        "unusual characters" in item
        for item in summary["areas_for_improvement"]
    )