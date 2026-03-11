import csv
import io
import zipfile

from src.models.profile import LinkedInProfile


async def parse_linkedin_zip(zip_bytes: bytes) -> LinkedInProfile:
    zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    csv_files = {name: _read_csv(zf, name) for name in zf.namelist() if name.endswith(".csv")}

    full_name = ""
    headline = ""
    summary = ""
    location = ""
    experiences = []
    education = []
    skills = []
    certifications = []
    languages = []

    # Parse Profile.csv
    for row in csv_files.get("Profile.csv", []):
        full_name = f"{row.get('First Name', '')} {row.get('Last Name', '')}".strip()
        headline = row.get("Headline", "")
        summary = row.get("Summary", "")
        location = row.get("Geo Location", "") or row.get("Location", "")

    # Parse Positions.csv
    for row in csv_files.get("Positions.csv", []):
        experiences.append(
            {
                "title": row.get("Title", ""),
                "company": row.get("Company Name", ""),
                "description": row.get("Description", ""),
                "location": row.get("Location", ""),
                "started_on": row.get("Started On", ""),
                "finished_on": row.get("Finished On", ""),
            }
        )

    # Parse Education.csv
    for row in csv_files.get("Education.csv", []):
        education.append(
            {
                "school": row.get("School Name", ""),
                "degree": row.get("Degree Name", ""),
                "field": row.get("Notes", "") or row.get("Activities", ""),
                "start_date": row.get("Start Date", ""),
                "end_date": row.get("End Date", ""),
            }
        )

    # Parse Skills.csv
    for row in csv_files.get("Skills.csv", []):
        skill_name = row.get("Name", "")
        if skill_name:
            skills.append(skill_name)

    # Parse Certifications.csv
    for row in csv_files.get("Certifications.csv", []):
        certifications.append(
            {
                "name": row.get("Name", ""),
                "authority": row.get("Authority", ""),
                "url": row.get("Url", ""),
            }
        )

    # Parse Languages.csv
    for row in csv_files.get("Languages.csv", []):
        languages.append(
            {
                "name": row.get("Name", ""),
                "proficiency": row.get("Proficiency", ""),
            }
        )

    return LinkedInProfile(
        full_name=full_name,
        headline=headline,
        summary=summary,
        location=location,
        experiences=experiences,
        education=education,
        skills=skills,
        certifications=certifications,
        languages=languages,
        raw_import_data=csv_files,
    )


async def parse_linkedin_pdf(pdf_bytes: bytes) -> LinkedInProfile:
    import fitz  # pymupdf

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = "\n".join(page.get_text() for page in doc)
    doc.close()

    from src.services import ai_client

    try:
        result = await ai_client.generate_json("parse_linkedin_pdf.j2", {"text": text})
    except Exception:
        result = {}

    return LinkedInProfile(
        full_name=result.get("full_name", ""),
        headline=result.get("headline", ""),
        summary=result.get("summary", ""),
        location=result.get("location", ""),
        experiences=result.get("experiences", []),
        education=result.get("education", []),
        skills=result.get("skills", []),
        certifications=result.get("certifications", []),
        languages=result.get("languages", []),
        raw_import_data={"source": "pdf_upload"},
    )


async def parse_linkedin_html(html: str) -> LinkedInProfile:
    from src.services import ai_client

    try:
        result = await ai_client.generate_json("parse_linkedin_html.j2", {"html": html})
    except Exception:
        result = {}

    return LinkedInProfile(
        full_name=result.get("full_name", ""),
        headline=result.get("headline", ""),
        summary=result.get("summary", ""),
        location=result.get("location", ""),
        experiences=result.get("experiences", []),
        education=result.get("education", []),
        skills=result.get("skills", []),
        certifications=result.get("certifications", []),
        languages=result.get("languages", []),
        raw_import_data={"source": "html_paste"},
    )


def _read_csv(zf: zipfile.ZipFile, name: str) -> list[dict]:
    try:
        with zf.open(name) as f:
            text = f.read().decode("utf-8")
            reader = csv.DictReader(io.StringIO(text))
            return list(reader)
    except Exception:
        return []
