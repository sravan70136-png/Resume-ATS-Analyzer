def generate_feedback(
    content_analysis,
    formatting_analysis,
    missing_keywords
):
    """
    Generate actionable resume improvement recommendations.

    Returns a list of feedback dictionaries containing:
    category, priority, and recommendation.
    """

    feedback = []

    # 1. Missing job description keywords
    if missing_keywords:
        
        # Support both lists and dictionaries
        if isinstance(missing_keywords, dict):
            missing_keyword_list = list(missing_keywords.keys())
        else:
            missing_keyword_list = list(missing_keywords)

        feedback.append({
            "category": "Keyword Optimization",
            "priority": "High",
            "recommendation": (
                "Consider incorporating these relevant job description "
                "keywords into your resume where they accurately reflect "
                "your experience: "
                + ", ".join(missing_keyword_list[:10])
            )
        })

    # 2. Missing resume sections
    missing_sections = formatting_analysis.get(
        "missing_sections", []
    )

    if missing_sections:

        feedback.append({
            "category": "Resume Structure",
            "priority": "High",
            "recommendation": (
                "Consider adding these missing resume sections: "
                + ", ".join(missing_sections)
                + ". Include relevant information under each section."
            )
        })

    # 3. Missing contact information
    missing_contact = formatting_analysis.get(
        "missing_contact_information", []
    )

    if missing_contact:

        feedback.append({
            "category": "Contact Information",
            "priority": "High",
            "recommendation": (
                "Add your "
                + " and ".join(missing_contact)
                + " information so recruiters can contact you easily."
            )
        })

    # 4. Weak phrases
    weak_phrases = content_analysis.get(
        "weak_phrases", []
    )

    action_verb_suggestions = {
        "responsible for": "managed, led, or oversaw",
        "worked on": "developed, implemented, or executed",
        "helped with": "supported, contributed to, or facilitated",
        "involved in": "participated in or contributed to",
        "tasked with": "managed or executed",
        "duties included": "managed, coordinated, or performed",
        "assisted in": "supported, collaborated on, or contributed to",
    }

    if weak_phrases:

        suggestions = []

        for phrase in weak_phrases:
            alternatives = action_verb_suggestions.get(
                phrase,
                "a stronger action verb"
            )

            suggestions.append(
                f"'{phrase}' → {alternatives}"
            )

        feedback.append({
            "category": "Content Quality",
            "priority": "Medium",
            "recommendation": (
                "Replace weak phrases with stronger action verbs: "
                + "; ".join(suggestions)
                + "."
            )
        })

    # 5. Bullet points without measurable results
    missing_metrics = content_analysis.get(
        "missing_metrics", []
    )

    if missing_metrics:

        feedback.append({
            "category": "Achievement Optimization",
            "priority": "Medium",
            "recommendation": (
                f"{len(missing_metrics)} bullet point(s) lack measurable "
                "results. Where possible, include numbers, percentages, "
                "time savings, or other measurable achievements."
            )
        })

    # 6. Long bullet points
    long_bullets = content_analysis.get(
        "long_bullets", []
    )

    if long_bullets:

        feedback.append({
            "category": "Readability",
            "priority": "Medium",
            "recommendation": (
                f"{len(long_bullets)} bullet point(s) are too long. "
                "Rewrite them into shorter, focused statements that "
                "highlight individual achievements."
            )
        })

    # 7. Repeated words
    repeated_words = content_analysis.get(
        "repeated_words", {}
    )

    if repeated_words:

        feedback.append({
            "category": "Vocabulary Improvement",
            "priority": "Low",
            "recommendation": (
                "Avoid excessive repetition of these words: "
                + ", ".join(repeated_words.keys())
                + ". Use suitable alternatives where appropriate."
            )
        })

    # 8. First-person pronouns
    pronouns = content_analysis.get(
        "first_person_pronouns", []
    )

    if pronouns:

        feedback.append({
            "category": "Professional Writing",
            "priority": "Low",
            "recommendation": (
                "Remove first-person pronouns such as "
                + ", ".join(pronouns)
                + ". Use concise, professional statements instead."
            )
        })

    # 9. Unusual characters
    unusual_characters = formatting_analysis.get(
        "unusual_characters", []
    )

    if unusual_characters:

        feedback.append({
            "category": "ATS Formatting",
            "priority": "Medium",
            "recommendation": (
                "Review unusual characters in your resume: "
                + ", ".join(unusual_characters)
                + ". Replace decorative symbols with standard text "
                "or simple formatting."
            )
        })

    # 10. Resume length
    length_feedback = formatting_analysis.get(
        "length_feedback", ""
    )

    if length_feedback == "Resume appears unusually short.":

        feedback.append({
            "category": "Resume Length",
            "priority": "Medium",
            "recommendation": (
                "Your resume appears unusually short. Consider adding "
                "relevant skills, projects, experience, and achievements."
            )
        })

    elif length_feedback == "Resume may be excessively long.":

        feedback.append({
            "category": "Resume Length",
            "priority": "Medium",
            "recommendation": (
                "Your resume may be too long. Remove redundant information "
                "and prioritize relevant experience and achievements."
            )
        })

    # 11. Heading structure
    heading_feedback = formatting_analysis.get(
        "heading_feedback", ""
    )

    if heading_feedback in [
        "No recognizable standard section headings found.",
        "Some standard section headings may be missing.",
    ]:

        feedback.append({
            "category": "Resume Structure",
            "priority": "Medium",
            "recommendation": (
                "Use recognizable section headings such as "
                "Professional Summary, Experience, Education, Skills, "
                "Projects, and Certifications."
            )
        })

    return feedback

def generate_resume_summary(
    matched_keywords,
    missing_keywords,
    section_analysis,
    content_analysis,
    formatting_analysis
):
    """
    Generate a summary of resume strengths and areas for improvement.

    Returns:
        dict: Contains strengths and areas_for_improvement.
    """

    strengths = []
    areas_for_improvement = []

    # 1. Keyword analysis
    if matched_keywords:
        strengths.append(
            f"Your resume contains {len(matched_keywords)} "
            "relevant job description keyword(s)."
        )

    if missing_keywords:
        if isinstance(missing_keywords, dict):
            missing_keyword_list = list(missing_keywords.keys())
        else:
            missing_keyword_list = list(missing_keywords)

        areas_for_improvement.append(
            f"Your resume is missing {len(missing_keyword_list)} "
            "relevant job description keyword(s)."
        )

    # 2. Section completeness analysis
    if section_analysis:

        present_sections = section_analysis.get(
            "present_sections", []
        )

        missing_sections = section_analysis.get(
            "missing_sections", []
        )

        completion_percentage = section_analysis.get(
            "completion_percentage", 0
        )

        if present_sections:
            strengths.append(
                f"You have included {len(present_sections)} "
                "of the required resume sections."
            )

        if missing_sections:
            areas_for_improvement.append(
                "Consider adding these missing sections: "
                + ", ".join(missing_sections) + "."
            )

        if completion_percentage == 100:
            strengths.append(
                "All required resume sections are present."
            )

    # 3. Content quality analysis
    if "weak_phrases" in content_analysis:

        if content_analysis["weak_phrases"]:
            areas_for_improvement.append(
                "Replace weak phrases with stronger action verbs."
            )
        else:
            strengths.append(
                "No predefined weak phrases were detected."
            )

    if "missing_metrics" in content_analysis:

        if content_analysis["missing_metrics"]:
            areas_for_improvement.append(
                "Add measurable results and achievements "
                "to relevant experience bullet points."
            )
        else:
            strengths.append(
                "No bullet points lacking measurable indicators "
                "were detected."
            )

    if "long_bullets" in content_analysis:

        if content_analysis["long_bullets"]:
            areas_for_improvement.append(
                "Shorten lengthy bullet points to improve readability."
            )
        else:
            strengths.append(
                "No excessively long bullet points were detected."
            )

    # 4. Formatting analysis
    if "unusual_characters" in formatting_analysis:

        if formatting_analysis["unusual_characters"]:
            areas_for_improvement.append(
                "Review unusual characters that may affect "
                "ATS readability."
            )
        else:
            strengths.append(
                "No unusual characters were detected."
            )

    return {
        "strengths": strengths,
        "areas_for_improvement": areas_for_improvement
    }