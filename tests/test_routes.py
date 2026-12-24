from io import BytesIO

import pytest

from app import create_app
from app.routes import results


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    results.clear()

    with app.test_client() as client:
        yield client

    results.clear()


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
            "resume": (BytesIO(b"fake pdf content"), "resume.pdf"),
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
            "resume": (BytesIO(b"invalid content"), "resume.txt"),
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
            "resume": (BytesIO(b"fake pdf content"), "resume.pdf"),
            "job_description": ""
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Please enter the job description." in response.data


def test_result_can_only_be_viewed_once(client, monkeypatch):

    resume_text = "Python Developer with Flask experience."

    monkeypatch.setattr(
        "app.routes.extract_text_from_pdf",
        lambda file: resume_text
    )

    response = client.post(
        "/",
        data={
            "resume": (BytesIO(b"fake pdf content"), "resume.pdf"),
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
