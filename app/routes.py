from flask import Blueprint, render_template, request, redirect, url_for
from uuid import uuid4

from app.parsers.pdf_parser import extract_text_from_pdf
from app.parsers.docx_parser import extract_text_from_docx
from app.analyzers.sections import detect_sections


main = Blueprint("main", __name__)

# Temporary in-memory storage for extracted resume text
results = {}


@main.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        # Get the uploaded resume
        resume = request.files.get("resume")

        # Get the job description
        job_description = request.form.get("job_description", "").strip()

        # Validate resume upload
        if resume is None or resume.filename == "":
            return render_template(
                "upload.html",
                error="Please select a resume to upload."
            )

        # Validate file extension
        allowed_extensions = {"pdf", "docx"}

        if "." not in resume.filename:
            return render_template(
                "upload.html",
                error="Invalid file format. Please upload a PDF or DOCX file."
            )

        file_extension = resume.filename.rsplit(".", 1)[-1].lower()

        if file_extension not in allowed_extensions:
            return render_template(
                "upload.html",
                error="Invalid file format. Please upload a PDF or DOCX file."
            )

        # Validate job description
        if not job_description:
            return render_template(
                "upload.html",
                error="Please enter the job description."
            )

        # Extract resume text
        try:

            if file_extension == "pdf":
                extracted_text = extract_text_from_pdf(resume)

            else:
                extracted_text = extract_text_from_docx(resume)

        except ValueError:
            return render_template(
                "upload.html",
                error="Unable to read the uploaded resume. Please check the file and try again."
            )

        # Check whether readable text was extracted
        if not extracted_text.strip():
            return render_template(
                "upload.html",
                error="No readable text was found in the resume. Scanned PDFs may require OCR."
            )
        # Detect resume sections
        detected_sections = detect_sections(extracted_text)

        # Generate a unique result ID
        result_id = str(uuid4())

        # Temporarily store the extracted text
        results[result_id] = {
            "extracted_text": extracted_text,
            "detected_sections": detected_sections,
        }

        # Redirect to the results page
        return redirect(url_for("main.show_result", result_id=result_id))

    return render_template("upload.html")


@main.route("/results/<result_id>")
def show_result(result_id):

    # Retrieve and remove the temporary result
    result = results.pop(result_id, None)

    # If the result does not exist, show the clean upload page
    if result is None:
        return render_template("upload.html")

    # Retrieve individual result values
    extracted_text = result["extracted_text"]
    detected_sections = result["detected_sections"]

    return render_template(
    "upload.html",
    success="Resume text extracted successfully!",
    extracted_text=extracted_text,
    detected_sections=detected_sections
)