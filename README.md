# Resume ATS Analyzer

A Python Flask-based web application that analyzes resumes against job descriptions to help users improve their resumes for Applicant Tracking Systems (ATS).

The application evaluates keyword relevance, resume content quality, formatting, and provides actionable recommendations for improvement.

---

## Overview

Applicant Tracking Systems (ATS) are commonly used by organizations to screen and filter resumes during recruitment.

Resume ATS Analyzer helps users identify potential gaps between their resumes and job descriptions by providing keyword analysis, content evaluation, formatting analysis, and personalized improvement recommendations.

---

## Key Features

- **Resume Upload:** Upload resumes in PDF and DOCX formats.
- **Text Extraction:** Extract resume content using PDF and DOCX parsing libraries.
- **Section Detection:** Identify standard resume sections such as Summary, Experience, Education, Skills, Projects, and Certifications.
- **Keyword Analysis:** Identify important keywords from job descriptions and compare them with resume content.
- **Content Quality Analysis:** Evaluate resume content and identify weak phrases and areas for improvement.
- **ATS Formatting Analysis:** Examine resume formatting and identify potential compatibility issues.
- **Resume Scoring:** Generate an overall analytical score based on multiple evaluation components.
- **Personalized Feedback:** Provide actionable recommendations to improve resume quality.
- **Error Handling:** Validate uploaded files and handle unexpected application errors.
- **Automated Testing:** Maintain application reliability through automated tests using pytest.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Web application framework |
| pdfplumber | PDF text extraction |
| python-docx | DOCX text extraction |
| RapidFuzz | Fuzzy keyword matching |
| HTML | Application structure |
| CSS | Application styling |
| JavaScript | Frontend interactions |
| pytest | Automated testing |

---

## Application Screenshots

The following screenshots demonstrate the major features and user interface of Resume ATS Analyzer.

### 1. Resume Upload Page

Users can upload their resumes in PDF or DOCX format and provide a job description for analysis.

![Resume Upload Page](screenshots/Upload_page.png)

### 2. ATS Score Analysis

Displays the overall resume analysis score based on the application's evaluation components.

![ATS Score Analysis](screenshots/ats_score.png)

### 3. Keyword Analysis — Keyword Matching Statistics

Identifies important keywords , matches with the job description keywords and generates a detailed Keyword Matching Statistics

![Matched Keyword Analysis](screenshots/keyword_analysis1.png)

### 4. Keyword Analysis — Missing Keywords

Identifies important keywords from the job description and highlights the keywords found in the uploaded resume.

Highlights important keywords missing from the resume to help users identify areas for improvement.

![Missing Keyword Analysis](screenshots/keyword_analysis2.png)

### 5. Resume Improvement Recommendations

Provides actionable recommendations to improve resume content quality and ATS compatibility.

![Resume Feedback](screenshots/resume_feedback.png)

---

## Application Architecture

The application follows a modular structure that separates file parsing, analysis, scoring, feedback generation, and web application functionality.

### Architecture Components

1. **Presentation Layer:** Provides the web interface using HTML, CSS, and JavaScript.
2. **Application Layer:** Handles user requests, resume uploads, input validation, and application workflows using Flask.
3. **Parsing Layer:** Extracts text from PDF and DOCX resume files.
4. **Analysis Layer:** Performs section detection, keyword analysis, content quality analysis, and formatting analysis.
5. **Scoring Layer:** Combines analysis results to calculate the overall resume score.
6. **Feedback Layer:** Generates actionable recommendations based on analysis results.
7. **Testing Layer:** Uses pytest to verify individual components and application functionality.

### Resume Analysis Workflow

1. The user uploads a resume in PDF or DOCX format.
2. The user provides a job description.
3. The application validates the uploaded file and input data.
4. Resume text is extracted using the appropriate parser.
5. Standard resume sections are identified.
6. Keywords are extracted from the job description and compared with the resume.
7. Content quality and formatting are analyzed.
8. The application calculates the overall analysis score.
9. Personalized improvement recommendations are generated.
10. Results are displayed through the web interface.

### Reliability and Error Handling

The application includes:

- File extension and file signature validation.
- Empty file and missing input validation.
- File size restrictions.
- Handling of invalid and corrupted documents.
- Application-wide HTTP error handlers.
- Logging for unexpected application errors.
- Recovery checks to prevent stale analysis results.

---

## Project Structure

```text
Resume-ATS-Analyzer/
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
├── screenshots/
│   ├── Upload_page.png
│   ├── ats_score.png
│   ├── keyword_analysis1.png
│   ├── keyword_analysis2.png
│   └── resume_feedback.png
│
├── .gitignore
├── requirements.txt
├── README.md
└── run.py
```

*Note: The virtual environment (`venv/`) is excluded from the GitHub repository.*

---

## Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- A code editor such as Visual Studio Code.

### 1. Clone the Repository

```bash
git clone https://github.com/sravan70136-png/Resume-ATS-Analyzer.git
```

### 2. Navigate to the Project Directory

```bash
cd Resume-ATS-Analyzer
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Application

Start the Flask development server:

```bash
python run.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000/
```

The application will be available locally while the Flask development server is running.

---

## Running Tests

The project includes an automated test suite using pytest.

To execute all tests:

```bash
pytest -v
```

### Current Test Status

**140 tests passing.**

The automated tests cover:

- PDF and DOCX text extraction.
- Resume section detection.
- Keyword extraction and matching.
- Content quality analysis.
- ATS formatting analysis.
- Resume scoring.
- Feedback generation.
- Flask routes and application integration.
- Input validation and error handling.
- Application stability and recovery scenarios.

---

## Future Enhancements

Potential future improvements include:

- Natural Language Processing (NLP) for more advanced resume understanding.
- Word and phrase embeddings for contextual keyword matching.
- Improved semantic similarity between resumes and job descriptions.
- Machine Learning-based resume evaluation.
- Additional resume analysis capabilities.

These enhancements are planned for future development.

---

## Important Note

The score generated by Resume ATS Analyzer is an application-specific analytical indicator based on its implemented evaluation methods.

It is not an official ATS score and does not guarantee that a resume will pass any particular company's Applicant Tracking System.

The application is intended to help users identify potential improvements in their resumes.

---

## Project Status

The base version of Resume ATS Analyzer has been implemented, tested, and published on GitHub.

The current version includes resume parsing, keyword analysis, content quality analysis, formatting analysis, scoring, personalized feedback, application-level error handling, and automated testing.

**Repository:** https://github.com/sravan70136-png/Resume-ATS-Analyzer