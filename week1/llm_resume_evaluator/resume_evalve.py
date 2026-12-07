import json
import os
import time
import csv

from pathlib import Path
from pydantic import BaseModel, Field
from groq import Groq
from dotenv import load_dotenv

from pypdf import PdfReader
from docx import Document
# 1. Load API Key

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError(
        "API key not found in environment variables."
    )

# 2. Initialize Groq Client

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"
role = "user"

job_description = """
Objectives of this role
Work across the full stack, building highly scalable distributed solutions that enable positive user experiences and measurable business growth
Develop new features and infrastructure in support of rapidly emerging business and project requirements
Assume leadership of new projects, from conceptualization to deployment
Ensure application performance, uptime, and scale, and maintain high standards for code quality and application design
Work with agile development methodologies, adhering to best practices and pursuing continued learning opportunities
Responsibilities
Participate in all aspects of agile software development, including design, implementation, and deployment
Architect and provide guidance on building end-to-end systems optimized for speed and scale
Work primarily in Ruby, Java/JRuby, React, and JavaScript
Engage with inspiring designers and front-end engineers, and collaborate with leading back-end engineers to create reliable APIs
Collaborate across time zones via Slack, GitHub comments, documents, and frequent videoconferences
Required skills and qualifications
At least one year of experience in building large-scale software applications
Experience in building web applications
Experience in designing and integrating RESTful APIs
Knowledge of Ruby, Java/JRuby, React, and JavaScript
Excellent debugging and optimization skills
Experience in unit/integration testing
Preferred skills and qualifications
Bachelor’s degree (or equivalent) in computer science, information technology, or engineering
Interest in learning new tools, languages, workflows, and philosophies
Professional certification"""


class JobD(BaseModel):
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None
    education_requirements: list[str] 
    responsibilities: list[str]
    
jobd_schema = JobD.model_json_schema()

system_prompt = f"""
You are an expert HR assistant.

Your job is to analyze job descriptions and extract
structured information from them.

Return ONLY valid JSON matching this schema:

{jobd_schema}
IMPORTANT:
Do NOT return the schema itself.
Do NOT return fields like "properties", "title" or "type".
Fill the schema with actual information extracted from the job description.

If minimum experience is not mentioned, return null.
If information for a list is missing, return an empty list.
Do not invent information.
"""

user_prompt = f"""
Analyze the following job description:

{job_description}"""

message_system = {"role": "system", "content": system_prompt}
message_user = {"role": "user", "content": user_prompt}
response_format = { "type": "json_object" }

messages = [message_system, message_user]
response = client.chat.completions.create(
    model=model,    
    messages=messages,
    response_format=response_format)

answer = response.choices[0].message.content
# print(answer)
raw_json = answer

import json
job_data = json.loads(raw_json)

job = JobD(**job_data)

print("Required Skills:", job.required_skills)
print("Education Requirements:", job.education_requirements)
print("Minimum Experience:", job.minimum_experience)


class MatchResult(BaseModel):
    score: float
    details: dict
    

class Experience(BaseModel):
    Company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = []
    
    
    
class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    education: list[str] = []
    experience: list[Experience] = []
    skills: list[str] = []
    total_exp_yrs: float | None = None
    projects: list[str] = []
    certifications: list[str] = []
    
resume_schema = Resume.model_json_schema()

def final_score(job, resume):
    match_schema = MatchResult.model_json_schema()
    prompt = f"""
    You are an expert HR recruiter.
    compare the candidate's resume: {resume.model_dump_json(indent=2)} with the job description
    JOB Description : {job.model_dump_json(indent=2)}and provide a score between 0 and 100.
    The score should be based on how well the candidate's skills, experience, and qualifications match the requirements of the job description.
    
    {match_schema}
    
    Give me:
    1. Candidate name
    2. Matching Skills
    3. Missing Skills
    4. Matching Experience
    5. Overall Score (0-100)
    6. a Short final verdict on the candidate's suitability for the role.
    7. Return ONLY valid JSON matching this schema.
    keep the response concise and easy to read.
    """
    
    message = {
        "role": "user",
        "content": prompt
    }
    messages = [message]
    response_format = {"type": "json_object"}
    response = client.chat.completions.create(model = model, messages = messages, response_format=response_format)
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)

from pypdf import PdfReader
from docx import Document

def read_pdf(file_path):
    """
    Reads a PDF file and returns its text content.
    """
    text = ""
    pdf_reader = PdfReader(file_path)
    for page in pdf_reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"    
    return text

def read_docx(file_path):
    """
    Reads a DOCX file and returns its text content.
    """
    doc = Document(file_path)
    text = ""
    for para in doc.paragraphs:
        if para.text.strip():
            text += para.text + "\n"
    
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text

def read_resume(file_path):
    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)
    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)
    else:
        return None

def parse_resume(resume_text):
    system_prompt = f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning,
    not only based on exact section headings.

    Different resumes may use different headings.

    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships

    These may all contain relevant experience.

    Skills may also appear in the skills section, work experience,
    internships or projects.

    Return ONLY valid JSON matching this schema:

    {resume_schema}
    """
    user_prompt = f""" 
    parse the following resume:
    
    {resume_text}
    """
    
    message_system = {"role": "system", "content": system_prompt}
    
    message_user = {
        "role": "user",
        "content": user_prompt
    }
    
    messages = [message_system, message_user]
    response_format = { "type": "json_object" }
    
    response = client.chat.completions.create(
        model=model,    
        messages=messages,
        response_format=response_format)
    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume

resume_folder = Path("resumes")
all_results = []
for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue
    print(f"Processing resume: {file_path.name}")
    resume_text = read_resume(file_path)
    parsed_resume = parse_resume(resume_text)
    time.sleep(5)
    result = final_score(job, parsed_resume)
    time.sleep(5)
    print(f"Score for {file_path.name}: {result.score}")
    
            
            
    all_results.append({
        "file_name": file_path.name,
        "score": result.score,
        "details": result.details
        })

all_results.sort(key=lambda candidate: candidate["score"], reverse=True)
            
top_2_candidates = all_results[:2]
worst_2_candidates = all_results[-2:]


# Print Top 2 Candidates

print("\n========== TOP 2 CANDIDATES ==========")

for candidate in top_2_candidates:

    print("\nResume:", candidate["file_name"])

    print("Score:", candidate["score"])

    print("Details:", candidate["details"])


# Print Worst 2 Candidates

print("\n========== WORST 2 CANDIDATES ==========")

for candidate in worst_2_candidates:

    print("\nResume:", candidate["file_name"])

    print("Score:", candidate["score"])

    print("Details:", candidate["details"])



# Export Results to CSV

csv_file = "resume_evaluation_results.csv"

with open(csv_file, "w", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    # Header
    writer.writerow([
        "Resume Name",
        "Matching Score",
        "Evaluation Details"
    ])

    # Candidate records
    for candidate in all_results:

        writer.writerow([
            candidate["file_name"],
            candidate["score"],
            json.dumps(candidate["details"])
        ])

print("\nCSV file generated successfully!")
print("File:", csv_file)
