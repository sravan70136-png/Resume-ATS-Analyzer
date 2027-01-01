from flask import Blueprint, render_template, request, redirect, url_for, current_app
from uuid import uuid4
import threading
import time
import zipfile

from app.parsers.pdf_parser import extract_text_from_pdf
from app.parsers.docx_parser import extract_text_from_docx

from app.analyzers.content import analyze_content
from app.analyzers.formatting import analyze_formatting
from app.analyzers.sections import detect_sections
from app.analyzers.keywords import (
    extract_job_keywords,
    match_keywords
)

from app.scoring import (
    calculate_ats_score,
    analyze_section_completeness
)

from app.feedback import (
    generate_feedback,
    generate_resume_summary
)


main = Blueprint("main", __name__)

# Temporary in-memory storage for analysis results.
results = {}
results_lock = threading.Lock()

# Results are retained for 15 minutes, with a maximum of 50 stored results.
RESULT_TTL_SECONDS = 15 * 60
MAX_STORED_RESULTS = 50
RESULT_CREATED_AT_KEY = "_created_at"

# Maximum allowed job description length
MAX_JOB_DESCRIPTION_LENGTH = 20000

# DOCX archives are ZIP files. These limits protect the application from
# archives containing an excessive number of entries or expanded content.
MAX_DOCX_ARCHIVE_ENTRIES = 1000
MAX_DOCX_ENTRY_SIZE = 10 * 1024 * 1024
MAX_DOCX_TOTAL_UNCOMPRESSED_SIZE = 25 * 1024 * 1024

REQUIRED_DOCX_ENTRIES = {
    "[Content_Types].xml",
    "word/document.xml",
}


def _cleanup_expired_results_locked(current_time):
    """
    Remove expired or malformed results while results_lock is already held.
    Returns the number of removed results.
    """

    expired_result_ids = []

    for result_id, result in list(results.items()):
        created_at = result.get(RESULT_CREATED_AT_KEY)

        if (
            not isinstance(created_at, (int, float))
            or isinstance(created_at, bool)
            or current_time - created_at >= RESULT_TTL_SECONDS
        ):
            expired_result_ids.append(result_id)

    for result_id in expired_result_ids:
        results.pop(result_id, None)

    return len(expired_result_ids)


def cleanup_expired_results(current_time=None):
    """
    Remove results that have exceeded the configured retention period.

    current_time is optional and exists to make expiration deterministic
    in tests. The function returns the number of removed results.
    """

    if current_time is None:
        current_time = time.time()

    with results_lock:
        return _cleanup_expired_results_locked(current_time)


def store_result(result_id, result_data, current_time=None):
    """
    Store a result while enforcing expiration and the maximum cache size.

    Expired or malformed entries are removed first. If the cache is still
    full, the oldest remaining result is evicted before the new result is
    inserted. All changes are performed under the storage lock.
    """

    if current_time is None:
        current_time = time.time()

    with results_lock:
        _cleanup_expired_results_locked(current_time)

        # Keep the cache within its configured limit, including if it was
        # already over capacity before this function was called.
        while len(results) >= MAX_STORED_RESULTS:
            oldest_result_id = min(
                results,
                key=lambda stored_id: (
                    results[stored_id].get(RESULT_CREATED_AT_KEY)
                    if isinstance(
                        results[stored_id].get(RESULT_CREATED_AT_KEY),
                        (int, float)
                    )
                    and not isinstance(
                        results[stored_id].get(RESULT_CREATED_AT_KEY),
                        bool
                    )
                    else float("-inf"),
                    str(stored_id)
                )
            )
            results.pop(oldest_result_id, None)

        result_data[RESULT_CREATED_AT_KEY] = current_time
        results[result_id] = result_data


def is_valid_docx_archive(file_stream):
    """
    Check that an uploaded DOCX is a structurally plausible ZIP archive.

    The function checks the ZIP directory without extracting archive contents.
    It also applies limits to the number and expanded sizes of archive entries.
    The stream is reset before returning so the DOCX parser can read it.
    """

    try:
        with zipfile.ZipFile(file_stream, "r") as archive:

            entries = archive.infolist()

            if not entries or len(entries) > MAX_DOCX_ARCHIVE_ENTRIES:
                return False

            entry_names = [entry.filename for entry in entries]

            # Duplicate archive paths can cause ambiguous file interpretation.
            if len(entry_names) != len(set(entry_names)):
                return False

            # A DOCX must contain its content types and main document XML.
            if not REQUIRED_DOCX_ENTRIES.issubset(set(entry_names)):
                return False

            total_uncompressed_size = 0

            for entry in entries:

                # Encrypted entries and unsupported compression methods are
                # not expected in standard DOCX files.
                if entry.flag_bits & 0x1:
                    return False

                if entry.compress_type not in (
                    zipfile.ZIP_STORED,
                    zipfile.ZIP_DEFLATED
                ):
                    return False

                if entry.file_size < 0:
                    return False

                if entry.file_size > MAX_DOCX_ENTRY_SIZE:
                    return False

                total_uncompressed_size += entry.file_size

                if total_uncompressed_size > MAX_DOCX_TOTAL_UNCOMPRESSED_SIZE:
                    return False

            return True

    except (
        zipfile.BadZipFile,
        OSError,
        RuntimeError,
        ValueError,
        EOFError
    ):
        return False

    finally:
        file_stream.seek(0)


@main.route("/", methods=["GET", "POST"])
def home():

    # Clean up expired results on every home-page request.
    cleanup_expired_results()

    if request.method == "POST":

        # Get the uploaded resume
        resume = request.files.get("resume")

        # Get the job description
        job_description = request.form.get(
            "job_description", ""
        ).strip()

        # Validate resume upload
        if resume is None or not resume.filename:
            return render_template(
                "upload.html",
                error="Please select a resume to upload."
            )

        # Validate file extension
        allowed_extensions = {"pdf", "docx"}

        file_extension = (
            resume.filename.rsplit(".", 1)[-1].lower()
            if "." in resume.filename
            else ""
        )

        if file_extension not in allowed_extensions:
            return render_template(
                "upload.html",
                error="Invalid file format. Please upload a PDF or DOCX file."
            )

        # Read the file signature and reset the stream.
        file_signature = resume.stream.read(8)
        resume.stream.seek(0)

        if not file_signature:
            return render_template(
                "upload.html",
                error="The uploaded file is empty. Please select a valid resume."
            )

        # Validate the actual file content.
        if file_extension == "pdf":

            if not file_signature.startswith(b"%PDF-"):
                return render_template(
                    "upload.html",
                    error="The uploaded file does not appear to be a valid PDF."
                )

        elif file_extension == "docx":

            if not file_signature.startswith(b"PK"):
                return render_template(
                    "upload.html",
                    error="The uploaded file does not appear to be a valid DOCX document."
                )

            # A ZIP signature alone is not sufficient to establish that a
            # file is a DOCX. Validate the archive structure and size limits.
            if not is_valid_docx_archive(resume.stream):
                return render_template(
                    "upload.html",
                    error="The uploaded file does not appear to be a valid DOCX document."
                )

        # Validate job description
        if not job_description:
            return render_template(
                "upload.html",
                error="Please enter the job description."
            )

        # Validate job description length
        if len(job_description) > MAX_JOB_DESCRIPTION_LENGTH:
            return render_template(
                "upload.html",
                error="Job description is too long. Please limit it to 20,000 characters."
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

        except Exception:
            current_app.logger.exception(
                "Unexpected error occurred while extracting resume text."
            )

            return render_template(
                "upload.html",
                error="An unexpected error occurred while processing your resume. Please try again."
            )

        # Check whether readable text was extracted
        if not extracted_text.strip():
            return render_template(
                "upload.html",
                error="No readable text was found in the resume. Scanned PDFs may require OCR."
            )

        # Detect resume sections
        detected_sections = detect_sections(extracted_text)

        # Analyze section completeness
        section_analysis = analyze_section_completeness(
            detected_sections
        )

        # Extract keywords from the job description
        job_keywords = extract_job_keywords(job_description)

        # Match job description keywords against resume text
        keyword_analysis = match_keywords(
            job_keywords,
            extracted_text
        )

        # Calculate keyword matching statistics
        total_keyword_frequency = sum(job_keywords.values())

        matched_keyword_frequency = sum(
            keyword_analysis["matched_keywords"].values()
        )

        missing_keyword_frequency = sum(
            keyword_analysis["missing_keywords"].values()
        )

        keyword_matching_percentage = (
            round(
                (matched_keyword_frequency / total_keyword_frequency) * 100,
                2
            )
            if total_keyword_frequency > 0
            else 0.0
        )

        # Analyze resume content quality
        content_analysis = analyze_content(extracted_text)

        # Analyze resume formatting and ATS readability
        formatting_analysis = analyze_formatting(extracted_text)

        # Calculate overall ATS compatibility score
        ats_score = calculate_ats_score(
            job_keywords=job_keywords,
            matched_keywords=keyword_analysis["matched_keywords"],
            detected_sections=detected_sections,
            formatting_analysis=formatting_analysis,
            content_analysis=content_analysis,
            resume_text=extracted_text,
        )

        # Generate actionable resume improvement recommendations
        feedback = generate_feedback(
            content_analysis=content_analysis,
            formatting_analysis=formatting_analysis,
            missing_keywords=keyword_analysis["missing_keywords"]
        )

        # Generate resume strengths and areas for improvement
        resume_summary = generate_resume_summary(
            matched_keywords=keyword_analysis["matched_keywords"],
            missing_keywords=keyword_analysis["missing_keywords"],
            section_analysis=section_analysis,
            content_analysis=content_analysis,
            formatting_analysis=formatting_analysis
        )

        # Generate a unique result ID
        result_id = str(uuid4())

        # Temporarily store the analysis results.
        result_data = {
            "extracted_text": extracted_text,
            "detected_sections": detected_sections,
            "section_analysis": section_analysis,
            "job_keywords": job_keywords,
            "matched_keywords": keyword_analysis["matched_keywords"],
            "missing_keywords": keyword_analysis["missing_keywords"],
            "content_analysis": content_analysis,
            "formatting_analysis": formatting_analysis,
            "ats_score": ats_score,
            "feedback": feedback,
            "resume_summary": resume_summary,
            "total_keyword_frequency": total_keyword_frequency,
            "matched_keyword_frequency": matched_keyword_frequency,
            "missing_keyword_frequency": missing_keyword_frequency,
            "keyword_matching_percentage": keyword_matching_percentage,
        }

        store_result(result_id, result_data)

        # Redirect to the results page
        return redirect(url_for("main.show_result", result_id=result_id))

    return render_template("upload.html")


@main.route("/results/<result_id>")
def show_result(result_id):

    # Remove expired entries before attempting retrieval.
    cleanup_expired_results()

    # Retrieve and remove the temporary result.
    with results_lock:
        result = results.pop(result_id, None)

    # If the result does not exist or has expired, show the clean upload page.
    if result is None:
        return render_template("upload.html")

    # Retrieve individual result values
    extracted_text = result["extracted_text"]
    detected_sections = result["detected_sections"]
    section_analysis = result["section_analysis"]
    job_keywords = result["job_keywords"]
    matched_keywords = result["matched_keywords"]
    missing_keywords = result["missing_keywords"]
    content_analysis = result["content_analysis"]
    formatting_analysis = result["formatting_analysis"]
    ats_score = result["ats_score"]
    feedback = result["feedback"]
    resume_summary = result["resume_summary"]

    total_keyword_frequency = result["total_keyword_frequency"]
    matched_keyword_frequency = result["matched_keyword_frequency"]
    missing_keyword_frequency = result["missing_keyword_frequency"]
    keyword_matching_percentage = result["keyword_matching_percentage"]

    return render_template(
        "upload.html",
        success="Resume analysis completed successfully!",
        extracted_text=extracted_text,
        detected_sections=detected_sections,
        section_analysis=section_analysis,
        job_keywords=job_keywords,
        matched_keywords=matched_keywords,
        missing_keywords=missing_keywords,
        content_analysis=content_analysis,
        formatting_analysis=formatting_analysis,
        ats_score=ats_score,
        feedback=feedback,
        resume_summary=resume_summary,
        total_keyword_frequency=total_keyword_frequency,
        matched_keyword_frequency=matched_keyword_frequency,
        missing_keyword_frequency=missing_keyword_frequency,
        keyword_matching_percentage=keyword_matching_percentage,
    )
