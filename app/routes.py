from flask import Blueprint, render_template, request

main = Blueprint("main", __name__)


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

        file_extension = resume.filename.rsplit(".", 1)[-1].lower()

        if "." not in resume.filename or file_extension not in allowed_extensions:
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

        return render_template(
            "upload.html",
            success="Resume received successfully! File parsing will be implemented next."
        )

    return render_template("upload.html")