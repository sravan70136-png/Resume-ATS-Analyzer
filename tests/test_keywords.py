from app.analyzers.keywords import extract_job_keywords
from app.analyzers.keywords import match_keywords


def test_basic_keyword_extraction():

    job_description = """
    We are looking for a Python developer with experience in Flask,
    SQL, machine learning and web development.
    """

    result = extract_job_keywords(job_description)

    assert result == {
        "python": 1,
        "flask": 1,
        "sql": 1,
        "machine learning": 1
    }


def test_case_insensitive_matching():

    job_description = """
    PYTHON developer with FLASK and SQL experience.
    """

    result = extract_job_keywords(job_description)

    assert result == {
        "python": 1,
        "flask": 1,
        "sql": 1
    }


def test_keyword_frequency():

    job_description = """
    Python developer.
    Python programming.
    Flask developer.
    Flask application development.
    """

    result = extract_job_keywords(job_description)

    assert result == {
        "python": 2,
        "flask": 2
    }


def test_empty_job_description():

    result = extract_job_keywords("")

    assert result == {}


def test_whitespace_only_job_description():

    result = extract_job_keywords("   \n   ")

    assert result == {}


def test_unknown_keywords():

    job_description = """
    We need someone experienced in quantum computing
    and blockchain development.
    """

    result = extract_job_keywords(job_description)

    assert result == {}
def test_exact_keyword_matching():

    job_keywords = {
        "python": 2,
        "flask": 1,
        "sql": 1
    }

    resume_text = """
    Python developer with experience in Flask and SQL.
    """

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {
        "python": 2,
        "flask": 1,
        "sql": 1
    }

    assert result["missing_keywords"] == {}


def test_fuzzy_keyword_matching():

    job_keywords = {
        "python": 1
    }

    resume_text = "Experience with pythonn programming."

    result = match_keywords(job_keywords, resume_text)

    assert "python" in result["matched_keywords"]


def test_missing_keywords():

    job_keywords = {
        "python": 1,
        "flask": 1,
        "django": 1
    }

    resume_text = "Experienced Python developer."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {
        "python": 1
    }

    assert result["missing_keywords"] == {
        "flask": 1,
        "django": 1
    }


def test_empty_job_keywords():

    result = match_keywords({}, "Python developer.")

    assert result == {
        "matched_keywords": {},
        "missing_keywords": {}
    }
def test_skill_synonyms():

    job_keywords = {
        "postgresql": 1,
        "javascript": 1
    }

    resume_text = "Experience with Postgres and JS."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {
        "postgresql": 1,
        "javascript": 1
    }

    assert result["missing_keywords"] == {}



def test_multiword_phrase_with_hyphen():
    job_keywords = {"machine learning": 1}

    resume_text = "Experience with machine-learning."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {
        "machine learning": 1
    }


def test_abbreviation_matching():
    job_keywords = {
        "natural language processing": 1,
        "aws": 1
    }

    resume_text = "Experience with NLP and Amazon Web Services."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {
        "natural language processing": 1,
        "aws": 1
    }


def test_synonym_frequency_in_job_description():
    job_description = """
    PostgreSQL and Postgres experience required.
    """

    result = extract_job_keywords(job_description)

    assert result["postgresql"] == 2


def test_short_keywords_do_not_use_fuzzy_matching():
    job_keywords = {"sql": 1}

    resume_text = "Experienced in sequel databases."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {}
    assert result["missing_keywords"] == {"sql": 1}

def test_java_does_not_match_javascript():

    job_keywords = {"java": 1}

    resume_text = "Experienced in JavaScript development."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {}
    assert result["missing_keywords"] == {"java": 1}


def test_sql_does_not_match_sequel():

    job_keywords = {"sql": 1}

    resume_text = "Experienced in sequel databases."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {}
    assert result["missing_keywords"] == {"sql": 1}


def test_plural_skill_variation():

    job_keywords = {"pandas": 1}

    resume_text = "Experienced in panda data analysis."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {
        "pandas": 1
    }


def test_keyword_does_not_match_unrelated_word():

    job_keywords = {"python": 1}

    resume_text = "Experienced in typhon programming."

    result = match_keywords(job_keywords, resume_text)

    assert result["matched_keywords"] == {}
    assert result["missing_keywords"] == {"python": 1}

def test_plural_keyword_matching():

    test_cases = [
        ("pandas", "panda"),
        ("developer", "developers"),
        ("database", "databases"),
        ("skill", "skills"),
    ]

    for keyword, resume_word in test_cases:

        result = match_keywords(
            {keyword: 1},
            f"Experienced in {resume_word}."
        )

        assert keyword in result["matched_keywords"]


def test_unrelated_word_is_not_matched_by_plural_normalization():

    result = match_keywords(
        {"manage": 1},
        "Experience in management."
    )

    assert result["matched_keywords"] == {}
    assert result["missing_keywords"] == {"manage": 1}