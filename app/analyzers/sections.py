import re
def detect_sections(resume_text):
    """
    Detect different sections in an extracted resume.

    Args:
        resume_text (str): Extracted resume text.

    Returns:
        dict: Dictionary containing detected resume sections.
    """

    section_headings = {
        "professional_summary": [
            "professional summary",
            "summary",
            "profile",
            "career objective"
        ],
        "work_experience": [
            "work experience",
            "professional experience",
            "experience",
            "employment history"
        ],
        "education": [
            "education",
            "academic background",
            "qualifications"
        ],
        "skills": [
            "skills",
            "technical skills",
            "core competencies"
        ],
        "projects": [
            "projects",
            "personal projects",
            "academic projects"
        ],
        "certifications": [
            "certifications",
            "licenses",
            "courses"
        ], 
        "achievements": [
            "achievements",
            "key achievements",
            "accomplishments"
        ],

        "publications": [
            "publications",
            "research publications",
            "published works"
        ],

        "volunteer_experience": [
            "volunteer experience",
            "volunteer work",
            "community involvement"
        ],

        "awards": [
            "awards",
            "honors",
            "honours"
        ]
    }

        # Create a mapping between heading variations and section names
    heading_lookup = {}

    for section_name, headings in section_headings.items():
        for heading in headings:
            heading_lookup[heading] = section_name

    # Initialize section tracking
    sections = {}
    current_section = None

    # Process the resume line by line
    for line in resume_text.splitlines():

        # Normalize the current line
        normalized_line = " ".join(line.split()).casefold()

        # Remove numbering such as "1. " or "2) "
        normalized_line = re.sub(
            r"^\d+[\.)]\s*",
            "",
            normalized_line
        )

        # Remove trailing punctuation from headings
        normalized_line = normalized_line.rstrip(":.-–—").strip()

        # Check whether the line matches a known heading
        if normalized_line in heading_lookup:

            current_section = heading_lookup[normalized_line]

            # Initialize the section if it hasn't been found before
            if current_section not in sections:
                sections[current_section] = []

        elif current_section is not None and line.strip():

            # Add content to the currently active section
            sections[current_section].append(line.strip())

    # Convert collected lines into strings
    for section_name in sections:
        sections[section_name] = "\n".join(sections[section_name]).strip()

    return sections