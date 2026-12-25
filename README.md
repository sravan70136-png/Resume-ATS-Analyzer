# Resume ATS Analyzer

A Python-based web application that analyzes resumes against job descriptions and provides ATS-oriented scoring, keyword matching, resume content evaluation, formatting analysis, and actionable improvement recommendations.

## Overview

Many job applicants struggle to understand whether their resumes effectively communicate their skills and experience in relation to a particular job description.

Resume ATS Analyzer aims to address this problem by allowing users to upload their resumes and compare their content against a target job description.

The application extracts resume text, identifies important sections, evaluates relevant keywords, analyzes resume content and formatting, and generates an overall ATS-oriented score with improvement recommendations.

## Key Features

### 1. Resume Upload and Text Extraction
- Supports PDF and DOCX resume formats.
- Extracts readable text from uploaded documents.
- Validates file formats and uploaded content.
- Handles empty, corrupted, and unsupported files.

### 2. Job Description Analysis
- Extracts relevant keywords from job descriptions.
- Identifies important skills and terminology.
- Compares job description keywords against resume content.

### 3. Keyword Matching
- Identifies matched and missing keywords.
- Calculates keyword matching statistics.
- Helps users identify relevant skills that may be missing from their resumes.

### 4. Resume Section Analysis
- Detects important resume sections.
- Evaluates section completeness.
- Identifies missing or insufficiently represented sections.

### 5. Resume Content Quality Analysis
- Evaluates resume content quality.
- Identifies weak phrases and potentially ineffective wording.
- Provides suggestions for improving resume content.

### 6. ATS Formatting Analysis
- Evaluates extracted resume text for formatting-related concerns.
- Identifies potential structural and readability issues.
- Provides formatting improvement suggestions.

### 7. ATS Scoring
- Generates an overall ATS-oriented score.
- Provides a detailed scoring breakdown.
- Helps users understand different aspects of their resume performance.

### 8. Personalized Feedback
- Generates actionable improvement recommendations.
- Highlights resume strengths and areas requiring improvement.
- Provides a resume analysis summary.

### 9. Application Reliability
- Validates uploaded files and job descriptions.
- Handles unexpected application errors.
- Implements application-level error logging.
- Provides friendly error messages.
- Supports recovery after unsuccessful requests.
## Application Screenshots

The following screenshots demonstrate the key features and user interface of the Resume ATS Analyzer application.

### 1. Resume Upload Page

Users can upload their resumes in PDF or DOCX format and provide a job description for analysis.

![Resume Upload Page](screenshots/Upload_page.png)

### 2. ATS Score Analysis

Displays the overall resume analysis score based on keyword matching, content quality, and formatting analysis.

![ATS Score Analysis](screenshots/ats_score.png)

### 3. Keyword Analysis — Job Description and Matched Keywords

Identifies important keywords from the job description and highlights the keywords found in the uploaded resume.

![Keyword Analysis](screenshots/keyword_analysis1.png)

### 4. Keyword Analysis — Missing Keywords

Highlights important keywords missing from the resume to help users identify areas for improvement.

![Missing Keyword Analysis](screenshots/keyword_analysis2.png)

### 5. Resume Improvement Recommendations

Provides actionable recommendations to improve resume content quality and ATS compatibility.

![Resume Feedback](screenshots/resume_feedback.png)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Flask | Web application framework |
| pdfplumber | PDF text extraction |
| python-docx | DOCX text extraction |
| RapidFuzz | Fuzzy keyword matching |
| HTML | Web page structure |
| CSS | User interface styling |
| JavaScript | Client-side interactions |
| pytest | Automated testing |

## Project Structure

```text
Resume ATS Analyzer/
│
├── app/
│   ├── analyzers/
│   │   ├── sections.py
│   │   ├── keywords.py
│   │   ├── content.py
│   │   └── formatting.py
│   │
│   ├── parsers/
│   │   ├── pdf_parser.py
│   │   └── docx_parser.py
│   │
│   ├── templates/
│   │   └── upload.html
│   │
│   ├── static/
│   │   └── css/
│   │       └── style.css
│   │
│   ├── __init__.py
│   ├── routes.py
│   ├── scoring.py
│   └── feedback.py
│
├── tests/
│   ├── test_routes.py
│   ├── test_scoring.py
│   ├── test_feedback.py
│   ├── test_keywords.py
│   ├── test_sections.py
│   ├── test_content.py
│   ├── test_pdf_parser.py
│   └── test_docx_parser.py
│
├── run.py
└── README.md
```
## Application Architecture

The Resume ATS Analyzer follows a modular Flask application architecture. Different components handle resume parsing, content analysis, keyword matching, ATS scoring, and feedback generation.

### 1. Architecture Overview

The application is organized into the following logical components:

| Component | Responsibility |
|---|---|
| Presentation Layer | Provides the web interface using HTML, CSS, and JavaScript. |
| Application Layer | Handles HTTP requests, file uploads, validation, and application routing through Flask. |
| Parsing Layer | Extracts readable text from PDF and DOCX resumes. |
| Analysis Layer | Performs section detection, keyword analysis, content analysis, and formatting analysis. |
| Scoring Layer | Calculates the overall ATS-oriented score and section completeness. |
| Feedback Layer | Generates resume summaries, strengths, and improvement recommendations. |
| Testing Layer | Validates application functionality using pytest. |

### 2. Resume Analysis Workflow

The application processes a resume through the following stages:

1. **Resume Upload:** The user uploads a PDF or DOCX resume and enters a target job description.

2. **Input Validation:** The application validates the file extension, file signature, file size, and job description.

3. **Text Extraction:** The appropriate parser extracts readable text from the uploaded resume.

4. **Section Detection:** The application identifies important resume sections, including experience, education, skills, projects, certifications, and summary.

5. **Keyword Analysis:** Relevant keywords are extracted from the job description and compared against the resume content.

6. **Content Analysis:** The application evaluates resume wording and identifies potentially weak phrases and content improvement opportunities.

7. **Formatting Analysis:** The extracted resume text is evaluated for potential structural and readability concerns.

8. **ATS Scoring:** The scoring module calculates an overall ATS-oriented score using the implemented evaluation criteria.

9. **Feedback Generation:** The feedback module generates a resume summary, highlights strengths, and provides actionable recommendations.

10. **Results Presentation:** The application displays the analysis results through the Flask-powered web interface.

### 3. Error Handling and Reliability

The application incorporates validation and error-handling mechanisms to improve reliability.

These include:

- File type and file signature validation.
- Empty and corrupted file handling.
- Job description length validation.
- Maximum request size enforcement.
- PDF and DOCX extraction error handling.
- Application-level HTTP error handlers.
- Unexpected exception logging.
- Recovery after unsuccessful analysis requests.

### 4. Testing Approach

The project uses pytest for automated testing.

Tests cover:

- PDF and DOCX text extraction.
- Resume section detection.
- Keyword extraction and matching.
- Resume content analysis.
- ATS formatting analysis.
- ATS scoring.
- Feedback generation.
- File upload validation.
- Application routes and HTTP error handling.
- Application recovery after unexpected failures.

The current development version has **140 passing automated tests**.

## Installation and Setup

### Prerequisites

- Python 3.14 or a compatible Python version.
- pip package manager.
- Git.
- Visual Studio Code or another Python-compatible editor.

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
```

### 2. Navigate to the project directory

```bash
cd "Resume ATS Analyzer"
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

Start the Flask application using:

```bash
python run.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000/
```

Upload a PDF or DOCX resume, enter a job description, and submit it to view the analysis results.

## Running Automated Tests

The project includes automated tests covering application functionality, text extraction, keyword analysis, scoring, feedback generation, validation, and error handling.

Run the complete test suite using:

```bash
pytest -v
```

The current development version has **140 passing automated tests**.

## Future Enhancements

The following enhancements are planned for future versions:

- Natural Language Processing (NLP) for deeper resume understanding.
- Semantic similarity using text embeddings.
- More advanced job-resume relevance analysis.
- Improved contextual keyword extraction.
- Machine Learning-based resume evaluation.
- Additional resume improvement recommendations.

## Important Note

The ATS-oriented score generated by this application is an analytical indicator based on its implemented evaluation criteria. It is not an official score from any applicant tracking system and does not guarantee selection or shortlisting.

## Project Status

**Current Status:** Core application implemented and tested.

**Automated Tests:** 140 passing.

**Future Development:** NLP and Machine Learning enhancements.

---

Developed as a Python-based resume analysis project.