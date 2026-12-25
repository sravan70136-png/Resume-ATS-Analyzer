from io import BytesIO

import pytest
from docx import Document

from app.parsers.docx_parser import extract_text_from_docx
from docx.enum.section import WD_SECTION


def create_docx_file():
    """Create a sample DOCX file in memory."""

    document = Document()
    document.add_paragraph("Python Developer")
    document.add_paragraph("Flask experience")

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    return file_stream


def test_successful_docx_extraction():

    docx_file = create_docx_file()

    result = extract_text_from_docx(docx_file)

    assert "Python Developer" in result
    assert "Flask experience" in result


def test_docx_table_extraction():

    document = Document()

    table = document.add_table(rows=2, cols=2)

    table.cell(0, 0).text = "Skill"
    table.cell(0, 1).text = "Experience"
    table.cell(1, 0).text = "Python"
    table.cell(1, 1).text = "3 years"

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    result = extract_text_from_docx(file_stream)

    assert "Skill | Experience" in result
    assert "Python | 3 years" in result


def test_empty_docx_extraction():

    document = Document()

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    result = extract_text_from_docx(file_stream)

    assert result == ""


def test_docx_with_empty_paragraphs():

    document = Document()

    document.add_paragraph("")
    document.add_paragraph("Python Developer")
    document.add_paragraph("   ")

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    result = extract_text_from_docx(file_stream)

    assert result == "Python Developer"


def test_corrupted_docx_raises_value_error():

    corrupted_file = BytesIO(b"This is not a valid DOCX file")

    with pytest.raises(
        ValueError,
        match="Unable to extract text from DOCX"
    ):
        extract_text_from_docx(corrupted_file)

def test_docx_header_extraction():

    document = Document()

    section = document.sections[0]
    section.header.paragraphs[0].text = "John Doe - Python Developer"

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    result = extract_text_from_docx(file_stream)

    assert "John Doe - Python Developer" in result


def test_docx_footer_extraction():

    document = Document()

    section = document.sections[0]
    section.footer.paragraphs[0].text = "john@example.com"

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    result = extract_text_from_docx(file_stream)

    assert "john@example.com" in result

def test_docx_with_unusual_whitespace():

    document = Document()

    document.add_paragraph("   Python Developer   ")
    document.add_paragraph("       ")
    document.add_paragraph("   Flask Developer   ")

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    result = extract_text_from_docx(file_stream)

    assert result == "Python Developer\nFlask Developer"

def test_docx_with_empty_table():

    document = Document()

    document.add_paragraph("Python Developer")

    # Create an empty table
    document.add_table(rows=2, cols=2)

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    result = extract_text_from_docx(file_stream)

    assert result == "Python Developer"

def test_docx_with_multiple_sections():

    document = Document()

    document.add_paragraph("First Section Content")

    # Create a second document section
    second_section = document.add_section(WD_SECTION.NEW_PAGE)

    # Give the second section independent headers and footers
    second_section.header.is_linked_to_previous = False
    second_section.footer.is_linked_to_previous = False

    second_section.header.paragraphs[0].text = "Second Section Header"
    second_section.footer.paragraphs[0].text = "Second Section Footer"

    document.add_paragraph("Second Section Content")

    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    result = extract_text_from_docx(file_stream)

    assert "First Section Content" in result
    assert "Second Section Content" in result
    assert "Second Section Header" in result
    assert "Second Section Footer" in result