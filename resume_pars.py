import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field
from pypdf import PdfReader
from docx import Document


load_dotenv()
MODEL = "openai/gpt-oss-120b"


def get_groq_client() -> Groq:
    api_key = os.getenv("GROQ_API")
    if not api_key:
        raise ValueError("GROQ_API is not set")
    return Groq(api_key=api_key)


class JobD(BaseModel):
    role: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None
    education_requirements: list[str]
    responsibilities: list[str]


class MatchResult(BaseModel):
    score: float = Field(ge=0, le=100)
    details: dict


class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)


class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


def extract_job(job_description: str) -> JobD:
    schema = JobD.model_json_schema()
    system_prompt = f"""
You are an expert HR assistant.
Extract structured information from the job description.
Return ONLY valid JSON matching this schema:
{schema}
Do not return the schema itself.
If minimum experience is not mentioned, return null.
If a list has no information, return an empty list.
Do not invent information.
"""
    response = get_groq_client().chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Analyze:\n{job_description}"},
        ],
        response_format={"type": "json_object"},
    )
    return JobD(**json.loads(response.choices[0].message.content))


def parse_resume(resume_text: str) -> Resume:
    schema = Resume.model_json_schema()
    system_prompt = f"""
You are an expert resume parser.
Extract information by meaning, not only by exact section headings.
Return ONLY valid JSON matching this schema:
{schema}
Do not invent information.
If a value is unavailable, use null.
If a list has no information, use an empty list.
Include internships inside experiences.
Extract skills mentioned across the whole resume.
"""
    response = get_groq_client().chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Parse this resume:\n{resume_text}"},
        ],
        response_format={"type": "json_object"},
    )
    return Resume(**json.loads(response.choices[0].message.content))


def final_score(job: JobD, resume: Resume) -> MatchResult:
    schema = MatchResult.model_json_schema()
    prompt = f"""
You are an HR recruiter.
Compare the candidate resume with the job description.

JOB DESCRIPTION:
{job.model_dump_json(indent=2)}

CANDIDATE RESUME:
{resume.model_dump_json(indent=2)}

Return JSON matching this schema:
{schema}

Include in details:
- candidate_name
- matching_skills
- missing_important_skills
- experience_requirement_met
- strengths
- weaknesses
- improvement_suggestions
- interview_questions
- final_verdict

Keep the response concise and easy to read.
"""
    response = get_groq_client().chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return MatchResult(**json.loads(response.choices[0].message.content))


def read_pdf(file_path: str | Path) -> str:
    reader = PdfReader(str(file_path))
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def read_docx(file_path: str | Path) -> str:
    document = Document(str(file_path))
    text = ""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text


def read_resume(file_path: str | Path) -> str:
    path = Path(file_path)
    if path.suffix.lower() == ".pdf":
        return read_pdf(path)
    if path.suffix.lower() == ".docx":
        return read_docx(path)
    raise ValueError("Only PDF and DOCX files are supported")


def evaluate_resume(resume_text: str, job_description: str) -> MatchResult:
    job = extract_job(job_description)
    resume = parse_resume(resume_text)
    return final_score(job, resume)


def run_terminal_demo() -> None:
    job_description = """
We are hiring a Python software engineer to build reliable backend systems.
Required skills include Python, FastAPI, SQL, Docker, and Git.
Preferred skills include PostgreSQL and cloud experience.
"""
    job = extract_job(job_description)
    resume_folder = Path("resumes")
    all_results = []

    for file_path in resume_folder.iterdir():
        if file_path.suffix.lower() not in [".pdf", ".docx"]:
            continue
        print("\nProcessing:", file_path.name)
        resume_text = read_resume(file_path)
        parsed_resume = parse_resume(resume_text)
        time.sleep(1)
        result = final_score(job, parsed_resume)
        all_results.append({
            "name": parsed_resume.name,
            "score": result.score,
            "details": result.details,
        })

    all_results.sort(key=lambda item: item["score"], reverse=True)
    for label, candidates in [
        ("TOP CANDIDATES", all_results[:2]),
        ("LOWEST CANDIDATES", all_results[-2:]),
    ]:
        print(label)
        for candidate in candidates:
            print(candidate["name"], "-", candidate["score"], "%")
            print(candidate["details"])


if __name__ == "__main__":
    run_terminal_demo()
