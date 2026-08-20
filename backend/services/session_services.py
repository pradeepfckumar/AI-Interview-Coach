from typing import Any, Dict
from uuid import uuid4

sessions: Dict[str, Dict[str, Any]] = {}

# Creating Function to Create Session

def create_session(
    role: str,
    difficulty: str,
    total_questions: int = 5
):

    session_id = str(uuid4())

    sessions[session_id] = {
        "session_id": session_id,
        "role": role,
        "difficulty": difficulty,
        "total_questions": total_questions,
        "current_question": 0,
        "questions": [],
        "answers": [],
        "evaluations": [],
        "status": "active"
    }

    return sessions[session_id]

# Creating Function to Get Session

def get_session(session_id: str):

    return sessions.get(session_id)


# Creating Function to Create Add Question 

def add_question(
    session_id: str,
    question: str
):

    session = sessions.get(session_id)

    if not session:
        return None

    if not question or not question.strip():
        return session

    session["questions"].append(
        question.strip()
    )

    session["current_question"] = len(
        session["questions"]
    )

    return session


#Creating function to add answer and Evaluating them 

def add_answer(
    session_id: str,
    answer: str,
    evaluation: dict
):

    session = sessions.get(session_id)

    if not session:
        return None

    session["answers"].append(
        answer.strip()
    )

    session["evaluations"].append(
        evaluation
    )

    return session


# Creating function for generating final report

def generate_final_report(
    session_id: str
):

    session = get_session(session_id)

    if not session:
        return None

    evaluations = session.get(
        "evaluations",
        []
    )

    if not evaluations:
        return None

    categories = [
        "technical_accuracy",
        "relevance",
        "communication",
        "completeness"
    ]

    report = {
        "session_id": session["session_id"],
        "role": session["role"],
        "difficulty": session["difficulty"],
        "total_questions": session["total_questions"],
        "technical_accuracy": 0,
        "relevance": 0,
        "communication": 0,
        "completeness": 0,
        "overall_score": 0,
        "strengths": [],
        "weaknesses": []
    }

    # Calculating average of the categories 

    for category in categories:

        values = [
            float(
                evaluation.get(
                    category,
                    0
                )
            )
            for evaluation in evaluations
        ]

        if values:

            report[category] = round(
                sum(values) / len(values),
                2
            )

    #  Calculate overall score 

    report["overall_score"] = round(
        (
            report["technical_accuracy"]
            + report["relevance"]
            + report["communication"]
            + report["completeness"]
        ) / 4,
        2
    )

    # Collecting strengths from the resume

    for evaluation in evaluations:

        strengths = evaluation.get(
            "strengths",
            []
        )

        if isinstance(strengths, list):

            report["strengths"].extend(
                strengths
            )

    # Collect weaknesses from the resume
    
    for evaluation in evaluations:

        weaknesses = evaluation.get(
            "weaknesses",
            evaluation.get(
                "weakness",
                []
            )
        )

        if isinstance(weaknesses, list):

            report["weaknesses"].extend(
                weaknesses
            )

    # Remove duplicates

    report["strengths"] = list(
        dict.fromkeys(
            report["strengths"]
        )
    )

    report["weaknesses"] = list(
        dict.fromkeys(
            report["weaknesses"]
        )
    )

    return report