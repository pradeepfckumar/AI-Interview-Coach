import json
from groq import Groq
from backend.config import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)

MODEL = "openai/gpt-oss-20b"

def generate_interview_question(
    role: str,
    difficulty: str = "Intermediate"
) -> str:

    prompt = f"""
You are an expert technical interviewer.

Conduct a professional interview for the following role:

Role: {role}
Difficulty: {difficulty}

Generate ONE interview question.

Rules:
- Ask only one question.
- Do not provide the answer.
- Make the question relevant to the role.
- Prefer practical and real-world questions.
- Keep the question concise.
- Return only the question.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an experienced professional "
                    "technical interviewer."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        max_tokens=300
    )

    return response.choices[0].message.content.strip()


def evaluate_answer(
    role: str,
    question: str,
    answer: str
) -> dict:

    prompt = f"""
You are an expert technical interviewer.

Evaluate the candidate's answer.

Candidate Role:
{role}

Interview Question:
{question}

Candidate Answer:
{answer}

Score each category from 0 to 10:

technical_accuracy
relevance
communication
completeness

Calculate overall_score as the average of these four scores.

Also provide:
- 2 to 3 strengths
- 2 to 3 weaknesses
- concise actionable feedback

Return ONLY valid JSON.

Use exactly this structure:

{{
    "technical_accuracy": 0,
    "relevance": 0,
    "communication": 0,
    "completeness": 0,
    "overall_score": 0.0,
    "strengths": [],
    "weaknesses": [],
    "feedback": ""
}}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict but constructive "
                    "professional interviewer. "
                    "Return only valid JSON."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_tokens=800
    )

    result = response.choices[0].message.content.strip()

    # Handle accidental markdown JSON fences
    if result.startswith("```"):
        result = result.replace("```json", "")
        result = result.replace("```", "")
        result = result.strip()

    evaluation = json.loads(result)

    return evaluation


def generate_followup_question(
    role: str,
    previous_question: str,
    previous_answer: str,
    difficulty: str
):

    prompt = f"""
You are conducting a professional technical interview.

Candidate Role:
{role}

Difficulty:
{difficulty}

Previous Interview Question:
{previous_question}

Candidate's Answer:
{previous_answer}

Generate ONE follow-up interview question.

Requirements:

- The question must be relevant to the candidate's previous answer.
- Test deeper understanding.
- Do not repeat the previous question.
- Prefer practical or scenario-based questions.
- Keep the question concise.
- Do not provide an answer.
- Return ONLY the question text.
- NEVER return an empty response.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert technical interviewer. "
                    "Generate exactly one interview question."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        max_tokens=300
    )

    question = response.choices[0].message.content

    if not question:
        raise ValueError(
            "OpenAI returned an empty follow-up question."
        )

    question = question.strip()

    if not question:
        raise ValueError(
            "OpenAI returned an empty follow-up question."
        )

    return question