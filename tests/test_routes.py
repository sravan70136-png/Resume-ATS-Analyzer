from io import BytesIO
import zipfile

import pytest

from app import create_app
from app.routes import results


def make_docx_file(extra_entry=None, include_document=True):
    """Create a small DOCX-like ZIP archive for upload validation tests."""

    buffer = BytesIO()

    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "[Content_Types].xml",
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            b'<Default Extension="xml" ContentType="application/xml"/>'
            b'</Types>'
        )
        archive.writestr(
            "_rels/.rels",
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>'
        )

        if include_document:
            archive.writestr(
                "word/document.xml",
                b'<?xml version="1.0" encoding="UTF-8"?>'
                b'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                b'<w:body><w:p><w:r><w:t>Test</w:t></w:r></w:p></w:body>'
                b'</w:document>'
            )

        if extra_entry is not None:
            archive.writestr("word/large-entry.xml", extra_entry)

    buffer.seek(0)
    return buffer




@pytest.fixture
def client():

    app = create_app()
    app.config["TESTING"] = True

    results.clear()

    with app.test_client() as client:
        yield client

    results.clear()


# ==========================================
# Successful Upload Tests
# ==========================================

def test_successful_resume_upload(client, monkeypatch):

    resume_text = """
    Python Developer

    Skills
    Python
    Flask
    Django

    Experience
    Developed web applications using Python and Flask.
    """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python Flask SQL AWS"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Resume analysis completed successfully!" in response.data
    assert b"Matched Keywords" in response.data
    assert b"Missing Keywords" in response.data
    assert b"python" in response.data
    assert b"sql" in response.data

    # Verify keyword matching statistics
    assert b"Keyword Matching Percentage" in response.data
    assert b"Total Keywords" in response.data
    assert b"Matched Keywords Count" in response.data
    assert b"Missing Keywords Count" in response.data

    # JD contains four recognized keywords:
    # Python, Flask, SQL, AWS
    # Resume matches Python and Flask.
    assert b"50.0%" in response.data


def test_successful_docx_upload(client, monkeypatch):

    resume_text = """
    Python Developer

    Professional Summary
    Experienced Python developer.

    Skills
    Python
    Flask
    Django

    Experience
    Developed web applications using Python and Flask.

    Education
    Bachelor's degree in Computer Science.
    """

    monkeypatch.setattr(
        "app.routes.extract_text_from_docx",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (
                make_docx_file(),
                "resume.docx"
            ),
            "job_description": "Python Flask SQL AWS"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Resume analysis completed successfully!" in response.data
    assert b"Matched Keywords" in response.data
    assert b"python" in response.data
    assert b"Missing Keywords" in response.data


# ==========================================
# Input Validation Tests
# ==========================================

def test_missing_resume(client):

    response = client.post(
        "/",
        data={
            "job_description": "Python Developer"
        }
    )

    assert response.status_code == 200
    assert b"Please select a resume to upload." in response.data


def test_invalid_file_extension(client):

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"invalid content"),
                "resume.txt"
            ),
            "job_description": "Python Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Invalid file format" in response.data


def test_missing_job_description(client):

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": ""
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Please enter the job description." in response.data


def test_whitespace_only_job_description(client):

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "     \n   "
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Please enter the job description." in response.data


def test_job_description_exceeds_maximum_length(client):

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "A" * 20001
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Job description is too long." in response.data


def test_job_description_at_maximum_length(client, monkeypatch):

    resume_text = """
    Python Developer

    Skills
    Python
    Flask

    Experience
    Developed applications using Python and Flask.
    """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    job_description = "A" * 20000

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": job_description
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 302
    assert response.headers["Location"].startswith("/results/")


# ==========================================
# File Signature Validation Tests
# ==========================================

def test_invalid_pdf_signature(client):

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"This is not a PDF"),
                "resume.pdf"
            ),
            "job_description": "Python Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"does not appear to be a valid PDF" in response.data


def test_invalid_docx_signature(client):

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"This is not a DOCX"),
                "resume.docx"
            ),
            "job_description": "Python Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"does not appear to be a valid DOCX" in response.data


def test_empty_uploaded_file(client):

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b""),
                "resume.pdf"
            ),
            "job_description": "Python Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"The uploaded file is empty" in response.data




def test_docx_with_zip_signature_but_invalid_archive(client):

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"PK\\x03\\x04not-a-valid-zip"),
                "invalid.docx"
            ),
            "job_description": "Python Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"does not appear to be a valid DOCX" in response.data


def test_docx_missing_required_document_entry(client):

    response = client.post(
        "/",
        data={
            "resume": (
                make_docx_file(include_document=False),
                "missing-document.docx"
            ),
            "job_description": "Python Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"does not appear to be a valid DOCX" in response.data


def test_docx_archive_with_oversized_expanded_entry_is_rejected(client):

    # Highly compressible data keeps the uploaded ZIP below the 5 MB
    # request limit while its expanded entry exceeds the DOCX safety limit.
    oversized_entry = b"A" * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/",
        data={
            "resume": (
                make_docx_file(extra_entry=oversized_entry),
                "oversized-expanded.docx"
            ),
            "job_description": "Python Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"does not appear to be a valid DOCX" in response.data


# ==========================================
# Results Handling Tests
# ==========================================

def test_result_can_only_be_viewed_once(client, monkeypatch):

    resume_text = "Python Developer with Flask experience."

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python Flask SQL"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 302

    result_url = response.headers["Location"]

    first_response = client.get(result_url)

    assert b"Resume analysis completed successfully!" in first_response.data

    second_response = client.get(result_url)

    assert b"Resume analysis completed successfully!" not in second_response.data


# ==========================================
# Content Analysis Tests
# ==========================================

def test_content_analysis_displayed_in_results(client, monkeypatch):

    resume_text = """
    Python Developer

    I am responsible for developing Python applications.

    - Worked on Python development projects.
    - Developed Python applications using Flask.
    - Improved application performance by 25%.
    - Python Python Python Python developer.
    - Developed applications using Python, Flask, Django,
      SQL, AWS, Git, and other technologies while working
      with multiple teams to maintain and improve software
      applications across different business requirements.
    """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python Flask SQL AWS"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200

    assert b"Resume Content Quality Analysis" in response.data
    assert b"Weak Phrases" in response.data
    assert b"Bullet Points Without Measurable Results" in response.data
    assert b"Long Bullet Points" in response.data
    assert b"Repeated Words" in response.data
    assert b"First-Person Pronouns" in response.data

    assert b"responsible for" in response.data
    assert b"python" in response.data


# ==========================================
# Formatting Analysis Tests
# ==========================================

def test_formatting_analysis_displayed_in_results(client, monkeypatch):

    resume_text = """
    Python Developer ★

    Professional Summary

    Experienced Python developer with Flask knowledge.

    Skills
    Python, Flask, SQL

    Projects
    Developed web applications.
    """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python Flask SQL AWS"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200

    assert b"ATS Formatting Analysis" in response.data
    assert b"Missing Resume Sections" in response.data
    assert b"Contact Information" in response.data
    assert b"Unusual Characters" in response.data
    assert b"Resume Length" in response.data
    assert b"Heading Structure" in response.data

    assert "★".encode("utf-8") in response.data
    assert b"email" in response.data
    assert b"phone" in response.data


# ==========================================
# ATS Scoring Tests
# ==========================================

def test_ats_score_displayed_in_results(client, monkeypatch):

    resume_text = """
    Python Developer

    Email: arjun@example.com
    Phone: 9876543210
    LinkedIn: https://linkedin.com/in/arjun

    Professional Summary
    Experienced Python developer.

    Skills
    Python, Flask, SQL, AWS

    Experience
    Developed web applications using Python and Flask.

    Education
    Bachelor's degree in Computer Science.

    Projects
    Built a web application using Flask.

    Certifications
    Python Developer Certification.
    """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python Flask SQL AWS"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200

    assert b"Overall ATS Compatibility Score" in response.data
    assert b"Score Breakdown" in response.data

    assert b"Keyword Matching" in response.data
    assert b"Section Completeness" in response.data
    assert b"Ats Formatting" in response.data
    assert b"Content Quality" in response.data
    assert b"Contact Information" in response.data

    assert b"%" in response.data


# ==========================================
# Feedback Tests
# ==========================================

def test_feedback_displayed_in_results(client, monkeypatch):

    resume_text = """
    Python Developer

    Professional Summary
    I am responsible for developing applications.

    Skills
    Python
    Flask

    Experience
    - Worked on Python applications.
    - Helped with software development.

    Education
    Bachelor's degree in Computer Science.
    """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python Flask SQL AWS Django"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200

    assert b"Resume Improvement Recommendations" in response.data
    assert b"Keyword Optimization" in response.data
    assert b"Content Quality" in response.data
    assert b"Achievement Optimization" in response.data
    assert b"Priority:" in response.data


# ==========================================
# Keyword Statistics Tests
# ==========================================

def test_empty_keyword_statistics(client, monkeypatch):

    resume_text = "A professional with general work experience."

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Looking for a motivated professional."
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Keyword Matching Percentage" in response.data
    assert b"0.0%" in response.data


# ==========================================
# Corrupted File Tests
# ==========================================

def test_corrupted_pdf_upload(client, monkeypatch):

    def raise_extraction_error(file):
        raise ValueError("Invalid PDF file")

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        raise_extraction_error
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "corrupted.pdf"
            ),
            "job_description": "Python Flask Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200

    assert (
        b"Unable to read the uploaded resume."
        in response.data
    )


def test_corrupted_docx_upload(client, monkeypatch):

    def raise_extraction_error(file):
        raise ValueError("Invalid DOCX file")

    monkeypatch.setattr(
        "app.routes.extract_text_from_docx",
        raise_extraction_error
    )

    response = client.post(
        "/",
        data={
            "resume": (
                make_docx_file(),
                "corrupted.docx"
            ),
            "job_description": "Python Flask Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200

    assert (
        b"Unable to read the uploaded resume."
        in response.data
    )


# ==========================================
# Empty Extracted Text Tests
# ==========================================

def test_pdf_with_no_readable_text(client, monkeypatch):

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: ""
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "empty.pdf"
            ),
            "job_description": "Python Flask Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200

    assert (
        b"No readable text was found in the resume."
        in response.data
    )


def test_docx_with_no_readable_text(client, monkeypatch):

    monkeypatch.setattr(
        "app.routes.extract_text_from_docx",
        lambda file: ""
    )

    response = client.post(
        "/",
        data={
            "resume": (
                make_docx_file(),
                "empty.docx"
            ),
            "job_description": "Python Flask Developer"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200

    assert (
        b"No readable text was found in the resume."
        in response.data
    )

def test_unexpected_pdf_extraction_error(client, monkeypatch):

    def mock_extract_text_from_pdf(resume):
        raise RuntimeError("Unexpected PDF extraction failure")

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        mock_extract_text_from_pdf
    )

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200

    
    assert (
        b"An unexpected error occurred while processing your resume."
        in response.data
    )

def test_unexpected_docx_extraction_error(client, monkeypatch):

    def mock_extract_text_from_docx(resume):
        raise RuntimeError("Unexpected DOCX extraction failure")

    monkeypatch.setattr(
        "app.routes.extract_text_from_docx",
        mock_extract_text_from_docx
    )

    response = client.post(
        "/",
        data={
            "resume": (
                make_docx_file(),
                "resume.docx"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 200

    print("Response status:", response.status_code)
    print("Response content:", response.data.decode("utf-8"))

    assert (
        b"An unexpected error occurred while processing your resume."
        in response.data
    )

def test_404_error_handler(client):

    response = client.get("/unknown-page")

    assert response.status_code == 404

    assert (
        b"The requested page could not be found."
        in response.data
    )

def test_413_error_handler(client):

    oversized_data = "x" * (5 * 1024 * 1024)

    response = client.post(
        "/",
        data={
            "job_description": oversized_data
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 413

    assert (
        b"The request is too large."
        in response.data
    )

def test_500_error_handler(client):

    def trigger_error():
        raise RuntimeError("Simulated internal server error")

    app = client.application

    app.config["PROPAGATE_EXCEPTIONS"] = False

    app.add_url_rule(
        "/test-server-error",
        view_func=trigger_error
    )

    response = client.get("/test-server-error")

    assert response.status_code == 500

    assert (
        b"An unexpected error occurred. Please try again."
        in response.data
    )

def test_413_error_is_logged(client, caplog):

    oversized_data = "x" * (5 * 1024 * 1024)

    response = client.post(
        "/",
        data={
            "job_description": oversized_data
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 413

    assert any(
        "exceeded the 5 MB size limit" in record.message
        for record in caplog.records
    )

def test_500_error_is_logged(client, caplog):

    def trigger_error():
        raise RuntimeError("Simulated internal server error")

    app = client.application

    app.config["PROPAGATE_EXCEPTIONS"] = False

    app.add_url_rule(
        "/test-logging-error",
        view_func=trigger_error
    )

    response = client.get("/test-logging-error")

    assert response.status_code == 500

    assert any(
        "Unexpected internal server error" in record.message
        for record in caplog.records
    )

    assert any(
        record.exc_info is not None
        for record in caplog.records
    )

def test_unexpected_content_analysis_error(client, monkeypatch):

    # Mock successful PDF text extraction
    def mock_extract_text_from_pdf(resume):
        return """
        John Doe
        Python Developer

        EXPERIENCE
        Developed Python applications using Flask.

        EDUCATION
        Bachelor of Computer Science

        SKILLS
        Python, Flask, SQL
        """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        mock_extract_text_from_pdf
    )

    # Simulate an unexpected content analysis failure
    def mock_analyze_content(extracted_text):
        raise RuntimeError("Unexpected content analysis failure")

    monkeypatch.setattr(
        "app.routes.analyze_content",
        mock_analyze_content
    )

    # Allow Flask to process the exception through its HTTP 500 handler
    client.application.config["PROPAGATE_EXCEPTIONS"] = False

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 500

    assert (
        b"An unexpected error occurred. Please try again."
        in response.data
    )

@pytest.mark.parametrize(
    "failing_function",
    [
        "analyze_section_completeness",
        "extract_job_keywords",
        "match_keywords",
        "analyze_formatting",
        "calculate_ats_score",
        "generate_feedback",
        "generate_resume_summary",
    ]
)
def test_unexpected_analysis_stage_error(
    client,
    monkeypatch,
    failing_function
):

    # Mock successful PDF text extraction
    def mock_extract_text_from_pdf(resume):
        return """
        John Doe
        Python Developer

        EXPERIENCE
        Developed Python applications using Flask.

        EDUCATION
        Bachelor of Computer Science

        SKILLS
        Python, Flask, SQL
        """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        mock_extract_text_from_pdf
    )

    # Simulate an unexpected failure at the selected analysis stage
    def mock_analysis_failure(*args, **kwargs):
        raise RuntimeError(
            f"Simulated failure in {failing_function}"
        )

    monkeypatch.setattr(
        f"app.routes.{failing_function}",
        mock_analysis_failure
    )

    # Allow Flask to handle the exception through its HTTP 500 handler
    client.application.config["PROPAGATE_EXCEPTIONS"] = False

    response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": (
                "Python developer with Flask experience"
            )
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert response.status_code == 500

    assert (
        b"An unexpected error occurred. Please try again."
        in response.data
    )

def test_application_recovers_after_analysis_failure(
    client,
    monkeypatch
):

    import app.routes as routes

    # Preserve the original content analysis function
    original_analyze_content = routes.analyze_content

    # Mock successful PDF extraction
    def mock_extract_text_from_pdf(resume):
        return """
        John Doe
        Python Developer

        EXPERIENCE
        Developed Python applications using Flask.

        EDUCATION
        Bachelor of Computer Science

        SKILLS
        Python, Flask, SQL
        """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        mock_extract_text_from_pdf
    )

    # Simulate an unexpected failure
    def mock_analyze_content_failure(extracted_text):
        raise RuntimeError("Simulated analysis failure")

    monkeypatch.setattr(
        "app.routes.analyze_content",
        mock_analyze_content_failure
    )

    client.application.config["PROPAGATE_EXCEPTIONS"] = False

    # First request: analysis should fail
    failed_response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data"
    )

    assert failed_response.status_code == 500

    assert (
        b"An unexpected error occurred. Please try again."
        in failed_response.data
    )

    # Restore the original analysis function
    monkeypatch.setattr(
        "app.routes.analyze_content",
        original_analyze_content
    )

    # Second request: analysis should succeed
    successful_response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert successful_response.status_code == 200

    assert (
        b"Resume analysis completed successfully!"
        in successful_response.data
    )

def test_application_recovers_after_invalid_upload(client, monkeypatch):

    import app.routes as routes

    def mock_extract_text_from_pdf(resume):
        return """
        John Doe
        Python Developer

        EXPERIENCE
        Developed Python applications using Flask.

        EDUCATION
        Bachelor of Computer Science

        SKILLS
        Python, Flask, SQL
        """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        mock_extract_text_from_pdf
    )

    # First request: invalid file extension
    invalid_response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"invalid content"),
                "resume.txt"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data"
    )

    assert invalid_response.status_code == 200

    assert b"Invalid file format" in invalid_response.data

    # Second request: valid PDF upload
    valid_response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data",
        follow_redirects=True
    )

    assert valid_response.status_code == 200

    assert (
        b"Resume analysis completed successfully!"
        in valid_response.data
    )

def test_failed_analysis_does_not_create_stale_results(
    client,
    monkeypatch
):

    import app.routes as routes

    def mock_extract_text_from_pdf(resume):
        return """
        John Doe
        Python Developer

        EXPERIENCE
        Developed Python applications using Flask.

        EDUCATION
        Bachelor of Computer Science

        SKILLS
        Python, Flask, SQL
        """

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        mock_extract_text_from_pdf
    )

    client.application.config["PROPAGATE_EXCEPTIONS"] = False

    # First request: successful analysis
    successful_response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "resume.pdf"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data"
    )

    # Verify that the successful request redirects to its results page
    assert successful_response.status_code == 302

    assert successful_response.headers["Location"].startswith("/results/")

    # Confirm that the result is stored
    assert len(routes.results) == 1

    # Save the existing result ID
    existing_result_id = next(iter(routes.results))

    # Simulate an unexpected analysis failure
    def mock_analyze_content_failure(extracted_text):
        raise RuntimeError("Simulated analysis failure")

    monkeypatch.setattr(
        "app.routes.analyze_content",
        mock_analyze_content_failure
    )

    # Second request: analysis fails
    failed_response = client.post(
        "/",
        data={
            "resume": (
                BytesIO(b"%PDF-1.7\n"),
                "failed_resume.pdf"
            ),
            "job_description": "Python developer with Flask experience"
        },
        content_type="multipart/form-data"
    )

    assert failed_response.status_code == 500

    assert (
        b"An unexpected error occurred. Please try again."
        in failed_response.data
    )

    # Verify that the original result still exists
    assert len(routes.results) == 1

    assert existing_result_id in routes.results