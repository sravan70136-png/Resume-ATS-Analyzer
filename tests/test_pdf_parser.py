
from unittest.mock import MagicMock, patch

from app.parsers.pdf_parser import extract_text_from_pdf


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

        try:
            extract_text_from_pdf(MagicMock())
            assert False, "Expected ValueError"
        except ValueError as error:
            assert "Unable to extract text from PDF" in str(error)