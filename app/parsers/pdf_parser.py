import pdfplumber


# Resource limits for uploaded PDF resumes.
MAX_PDF_PAGES = 100
MAX_EXTRACTED_TEXT_LENGTH = 1_000_000


class PDFValidationError(ValueError):
    """Raised when a PDF exceeds the parser's safety limits."""


def extract_text_from_pdf(pdf_file):
    """
    Extract text from an uploaded PDF file.

    Args:
        pdf_file: Uploaded PDF file object.

    Returns:
        str: Extracted text from the PDF.

    Raises:
        ValueError: If the PDF cannot be read or exceeds safety limits.
    """

    extracted_text = []
    extracted_text_length = 0

    try:
        with pdfplumber.open(pdf_file) as pdf:

            if len(pdf.pages) > MAX_PDF_PAGES:
                raise PDFValidationError(
                    f"PDF contains more than {MAX_PDF_PAGES} pages."
                )

            for page in pdf.pages:

                page_text = page.extract_text()

                if page_text and page_text.strip():
                    page_text = page_text.strip()

                    new_length = (
                        extracted_text_length
                        + len(page_text)
                        + (1 if extracted_text else 0)
                    )

                    if new_length > MAX_EXTRACTED_TEXT_LENGTH:
                        raise PDFValidationError(
                            "PDF contains more extracted text than the "
                            f"maximum allowed limit of "
                            f"{MAX_EXTRACTED_TEXT_LENGTH} characters."
                        )

                    extracted_text.append(page_text)
                    extracted_text_length = new_length

        return "\n".join(extracted_text).strip()

    except PDFValidationError:
        raise

    except Exception as error:
        raise ValueError(
            f"Unable to extract text from PDF: {error}"
        ) from error
