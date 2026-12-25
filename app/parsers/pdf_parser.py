import pdfplumber


def extract_text_from_pdf(pdf_file):
    """
    Extract text from an uploaded PDF file.

    Args:
        pdf_file: Uploaded PDF file object.

    Returns:
        str: Extracted text from the PDF.
    """

    extracted_text = []

    try:
        with pdfplumber.open(pdf_file) as pdf:

            for page in pdf.pages:

                page_text = page.extract_text()

                if page_text and page_text.strip():
                    extracted_text.append(page_text.strip())

        return "\n".join(extracted_text).strip()

    except Exception as error:
        raise ValueError(
            f"Unable to extract text from PDF: {error}"
        ) from error