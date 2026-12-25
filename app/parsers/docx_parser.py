from docx import Document


def extract_text_from_docx(docx_file):
    """
    Extract text from an uploaded DOCX file.

    Extracts content from:
    - Document paragraphs
    - Document tables
    - Section headers
    - Section footers

    Args:
        docx_file: Uploaded DOCX file object.

    Returns:
        str: Extracted text from the DOCX file.
    """

    extracted_text = []

    try:
        document = Document(docx_file)

        # Extract text from document paragraphs
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                extracted_text.append(paragraph.text.strip())

        # Extract text from document tables
        for table in document.tables:
            for row in table.rows:

                row_text = []

                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())

                if row_text:
                    extracted_text.append(" | ".join(row_text))

        # Extract text from section headers and footers
        for section in document.sections:

            # Extract header paragraphs
            for paragraph in section.header.paragraphs:
                if paragraph.text.strip():
                    extracted_text.append(paragraph.text.strip())

            # Extract footer paragraphs
            for paragraph in section.footer.paragraphs:
                if paragraph.text.strip():
                    extracted_text.append(paragraph.text.strip())

            # Extract header tables
            for table in section.header.tables:
                for row in table.rows:
                    row_text = [
                        cell.text.strip()
                        for cell in row.cells
                        if cell.text.strip()
                    ]

                    if row_text:
                        extracted_text.append(" | ".join(row_text))

            # Extract footer tables
            for table in section.footer.tables:
                for row in table.rows:
                    row_text = [
                        cell.text.strip()
                        for cell in row.cells
                        if cell.text.strip()
                    ]

                    if row_text:
                        extracted_text.append(" | ".join(row_text))

        return "\n".join(extracted_text).strip()

    except Exception as error:
        raise ValueError(
            f"Unable to extract text from DOCX: {error}"
        ) from error