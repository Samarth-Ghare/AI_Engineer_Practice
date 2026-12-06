
import json
import os

from pathlib import Path
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
import fitz


# ----------------------------------
# 1. Load API Key
# ----------------------------------

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError(
        "API key not found in environment variables."
    )


# ----------------------------------
# 2. Initialize Groq Client
# ----------------------------------

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"
role = "user"


# ----------------------------------
# 3. Create Pydantic Models
# ----------------------------------

class HRRequirements(BaseModel):
    required_skills: list[str]
    min_experience_years: float
    required_education: str
    required_projects: list[str]


class Resume(BaseModel):
    candidate_name: str
    email: str
    phone_number: str
    education: str
    experience_years: float
    skills: list[str]
    projects: list[str]


class MatchResult(BaseModel):
    matched_skills: list[str]
    missing_skills: list[str]
    experience_match: bool
    education_match: bool
    project_match: bool


# ----------------------------------
# 4. Create HR Requirements
# ----------------------------------

hr_data = {
    "required_skills": [
        "Python",
        "Machine Learning",
        "NLP",
        "FastAPI",
        "SQL"
    ],
    "min_experience_years": 1,
    "required_education": "B.Tech Computer Science",
    "required_projects": [
        "AI or Machine Learning projects"
    ]
}

hr = HRRequirements(**hr_data)


# ----------------------------------
# 5. Generate JSON Schemas
# ----------------------------------

schema = Resume.model_json_schema()

match_schema = MatchResult.model_json_schema()

response_format = {
    "type": "json_object"
}


# ----------------------------------
# 6. Read Resume PDF
# ----------------------------------

resume_path = Path(
    r"C:\Users\Samarth\AI_Engineer\week1\mini_project\Samarth_Ghare_AI_Engineer_Resume.pdf"
)

if not resume_path.exists():
    raise FileNotFoundError(
        f"Resume file not found at {resume_path}"
    )

document = fitz.open(resume_path)

resume_text = ""

for page in document:
    resume_text += page.get_text() + "\n"

document.close()


# ==================================
# 7. FIRST GROQ API CALL
#    Extract Resume Information
# ==================================

system_prompt = f"""
You are an expert resume information extraction system.

Extract candidate information from the given resume.

Instructions:

1. Extract candidate name.
2. Extract email and phone number.
3. Extract education.
4. Extract total professional experience in years.
5. Extract all relevant skills.
6. Extract projects.
7. Do not invent missing information.
8. If information is unavailable, use:
   - Empty string for text.
   - 0 for experience.
   - Empty list for skills and projects.

Return strictly structured JSON following
this schema:

{schema}
"""

message_system = {
    "role": "system",
    "content": system_prompt
}


prompt = f"""
Extract candidate information from this resume.

Resume Content:

{resume_text}
"""

message = {
    "role": role,
    "content": prompt
}

messages = [message_system, message]


response = client.chat.completions.create(
    model=model,
    messages=messages,
    response_format=response_format,
    temperature=0
)

print("\n========== RESUME EXTRACTION ==========")

answer = response.choices[0].message.content

print(answer)


# ----------------------------------
# 8. Convert JSON into Resume Object
# ----------------------------------

raw_json = answer

data_file = json.loads(raw_json)

resume = Resume(**data_file)


print("\n========== EXTRACTED RESUME DETAILS ==========")

print("Name:", resume.candidate_name)
print("Email:", resume.email)
print("Phone:", resume.phone_number)
print("Education:", resume.education)
print("Experience:", resume.experience_years)

print("Skills:", resume.skills)
print("Projects:", resume.projects)


# ==================================
# 9. SECOND GROQ API CALL
#    Match Resume Against HR
# ==================================

system_prompt = f"""
You are an expert HR resume matching assistant.

Compare the candidate resume against HR requirements.

Instructions:

1. Identify matched skills.
2. Identify missing skills.
3. Match skills based on their actual meaning.
4. Check whether candidate experience meets
   minimum experience requirements.
5. Check whether candidate education matches
   the required education.
6. Check whether candidate projects are relevant
   to the required projects.
7. Do not invent information.
8. Do not mark missing skills as matched.

Return strictly structured JSON following
this schema:

{match_schema}
"""

message_system = {
    "role": "system",
    "content": system_prompt
}


prompt = f"""
Compare the following candidate resume
with the HR requirements.

Candidate Resume:

{resume.model_dump_json()}

HR Requirements:

{hr.model_dump_json()}

Find matched and missing information.
"""

message = {
    "role": role,
    "content": prompt
}

messages = [message_system, message]


response = client.chat.completions.create(
    model=model,
    messages=messages,
    response_format=response_format,
    temperature=0
)


print("\n========== RESUME MATCHING ==========")

answer = response.choices[0].message.content

#print(answer)


# ----------------------------------
# 10. Convert JSON into MatchResult
# ----------------------------------

raw_json = answer

data_file = json.loads(raw_json)

result = MatchResult(**data_file)


# ==================================
# 11. Calculate Matching Percentage
# ==================================

total_skills = len(hr.required_skills)

if total_skills > 0:

    skill_score = (
        len(result.matched_skills) / total_skills
    ) * 60

else:
    skill_score = 0


experience_score = (
    20 if result.experience_match else 0
)

education_score = (
    10 if result.education_match else 0
)

project_score = (
    10 if result.project_match else 0
)


matching_percentage = (
    skill_score
    + experience_score
    + education_score
    + project_score
)


# ----------------------------------
# 12. Determine Matching Status
# ----------------------------------

if matching_percentage >= 70:
    status = "Matching"

else:
    status = "Not Matching"


# ----------------------------------
# 13. Final Output
# ----------------------------------

print("\n========== FINAL MATCHING RESULT ==========")

print("Candidate:", resume.candidate_name)

print("Matched Skills:", result.matched_skills)

print("Missing Skills:", result.missing_skills)

print("Experience Match:", result.experience_match)

print("Education Match:", result.education_match)

print("Project Match:", result.project_match)

print(
    "Matching Percentage:",
    round(matching_percentage, 2),
    "%"
)

print("Final Status:", status)

print("**************************************")
