import json
from groq import Groq
from backend.config import GROQ_API_KEY


client = Groq(api_key=GROQ_API_KEY)
MODEL = "openai/gpt-oss-20b"

# Creating function for Analysing job description

def analyze_cv_job_description(
    resume_text: str,
    job_description: str
):

    if not resume_text.strip():
        raise ValueError(
            "CV text cannot be empty."
        )

    if not job_description.strip():
        raise ValueError(
            "Job description cannot be empty."
        )


    prompt = f"""
Analyze the candidate CV against the Job Description.

CV:
{resume_text}

JOB DESCRIPTION:
{job_description}

Return ONLY JSON using exactly this structure:

{{
  "match_score": 0,
  "experience_match": 0,
  "skills_match": 0,
  "matching_skills": [],
  "missing_skills": [],
  "candidate_strengths": [],
  "skill_gaps": [],
  "recommendations": [],
  "summary": ""
}}

Rules:

- Scores must be 0-100.
- Use only information present in the CV.
- Do not invent experience.
- matching_skills: important skills present in both.
- missing_skills: important JD skills absent from CV.
- candidate_strengths: strongest relevant qualifications.
- skill_gaps: important areas to improve.
- recommendations: practical recommendations.
- summary: maximum 2 sentences.
- Keep every list concise.
- Return valid JSON only.
"""
    response = client.chat.completions.create(

        model=MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are a technical recruiter. "
                    "Return concise valid JSON only."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.1,

        max_tokens=1500,

        response_format={
            "type": "json_object"
        }
    )

    content = response.choices[0].message.content


    if not content:

        raise ValueError(
            "Groq returned an empty response."
        )

    try:

        analysis = json.loads(content)

    except json.JSONDecodeError as e:

        raise ValueError(
            f"Groq returned invalid JSON: {e}"
        )

    required_fields = [
        "match_score",
        "experience_match",
        "skills_match",
        "matching_skills",
        "missing_skills",
        "candidate_strengths",
        "skill_gaps",
        "recommendations",
        "summary"
    ]


    for field in required_fields:

        if field not in analysis:

            raise ValueError(
                f"Analysis response missing field: {field}"
            )

    return analysis