from docx import Document


def extract_text_from_docx(docx_file):
    """
    Extract text from an uploaded DOCX file.

    Args:
        docx_file: Uploaded DOCX file object.

    Returns:
        str: Extracted text from the DOCX file.
    """

    extracted_text = []

    try:
        document = Document(docx_file)

        # Extract text from paragraphs
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                extracted_text.append(paragraph.text)

        # Extract text from tables
        for table in document.tables:
            for row in table.rows:
                row_text = []

                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())

                if row_text:
                    extracted_text.append(" | ".join(row_text))

        return "\n".join(extracted_text).strip()

    except Exception as error:
        raise ValueError(
            f"Unable to extract text from DOCX: {error}"
        ) from error