from unittest.mock import MagicMock, patch

import pytest

from app.parsers.pdf_parser import (
    MAX_EXTRACTED_TEXT_LENGTH,
    MAX_PDF_PAGES,
    extract_text_from_pdf,
)


def test_successful_pdf_extraction():

    mock_page = MagicMock()
    mock_page.extract_text.return_value = (
        "Python developer with Flask experience."
    )

    mock_pdf = MagicMock()
    mock_pdf.pages = [mock_page]

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        result = extract_text_from_pdf(MagicMock())

    assert result == "Python developer with Flask experience."


def test_multiple_page_pdf_extraction():

    page_one = MagicMock()
    page_one.extract_text.return_value = "Professional Summary"

    page_two = MagicMock()
    page_two.extract_text.return_value = "Work Experience"

    mock_pdf = MagicMock()
    mock_pdf.pages = [page_one, page_two]

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        result = extract_text_from_pdf(MagicMock())

    assert result == (
        "Professional Summary\nWork Experience"
    )


def test_empty_pdf_extraction():

    mock_pdf = MagicMock()
    mock_pdf.pages = []

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        result = extract_text_from_pdf(MagicMock())

    assert result == ""


def test_pdf_without_extractable_text():

    mock_page = MagicMock()
    mock_page.extract_text.return_value = None

    mock_pdf = MagicMock()
    mock_pdf.pages = [mock_page]

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        result = extract_text_from_pdf(MagicMock())

    assert result == ""


def test_corrupted_pdf_raises_value_error():

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open",
        side_effect=Exception("Invalid PDF"),
    ):

        with pytest.raises(
            ValueError,
            match="Unable to extract text from PDF"
        ):
            extract_text_from_pdf(MagicMock())


def test_pdf_with_blank_page_between_content():

    page_one = MagicMock()
    page_one.extract_text.return_value = "Python Developer"

    blank_page = MagicMock()
    blank_page.extract_text.return_value = None

    page_three = MagicMock()
    page_three.extract_text.return_value = "Flask Developer"

    mock_pdf = MagicMock()
    mock_pdf.pages = [page_one, blank_page, page_three]

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        result = extract_text_from_pdf(MagicMock())

    assert result == "Python Developer\nFlask Developer"


def test_pdf_with_whitespace_only_page():

    page_one = MagicMock()
    page_one.extract_text.return_value = "Python Developer"

    whitespace_page = MagicMock()
    whitespace_page.extract_text.return_value = "   \n   "

    page_three = MagicMock()
    page_three.extract_text.return_value = "Flask Developer"

    mock_pdf = MagicMock()
    mock_pdf.pages = [page_one, whitespace_page, page_three]

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        result = extract_text_from_pdf(MagicMock())

    assert result == "Python Developer\nFlask Developer"


def test_pdf_exceeding_page_limit_raises_value_error():

    mock_pdf = MagicMock()
    mock_pdf.pages = [MagicMock() for _ in range(MAX_PDF_PAGES + 1)]

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        with pytest.raises(
            ValueError,
            match=f"more than {MAX_PDF_PAGES} pages"
        ):
            extract_text_from_pdf(MagicMock())


def test_pdf_at_page_limit_is_processed():

    mock_pages = []

    for _ in range(MAX_PDF_PAGES):
        page = MagicMock()
        page.extract_text.return_value = "Resume page"
        mock_pages.append(page)

    mock_pdf = MagicMock()
    mock_pdf.pages = mock_pages

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        result = extract_text_from_pdf(MagicMock())

    assert result.count("Resume page") == MAX_PDF_PAGES


def test_pdf_exceeding_extracted_text_limit_raises_value_error():

    page = MagicMock()
    page.extract_text.return_value = "A" * (MAX_EXTRACTED_TEXT_LENGTH + 1)

    mock_pdf = MagicMock()
    mock_pdf.pages = [page]

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        with pytest.raises(
            ValueError,
            match="maximum allowed limit"
        ):
            extract_text_from_pdf(MagicMock())


def test_pdf_at_extracted_text_limit_is_processed():

    page = MagicMock()
    page.extract_text.return_value = "A" * MAX_EXTRACTED_TEXT_LENGTH

    mock_pdf = MagicMock()
    mock_pdf.pages = [page]

    with patch(
        "app.parsers.pdf_parser.pdfplumber.open"
    ) as mock_open:

        mock_open.return_value.__enter__.return_value = mock_pdf

        result = extract_text_from_pdf(MagicMock())

    assert len(result) == MAX_EXTRACTED_TEXT_LENGTH
