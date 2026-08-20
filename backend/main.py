import os
import shutil
from fastapi import FastAPI, HTTPException, UploadFile, File
from dotenv import load_dotenv

load_dotenv()

from backend.services.resume_services import(
    extract_resume_text 
)

from backend.services.Jobdescription_services import(
    extract_job_from_description
)

from backend.services.analysis_services import (
    analyze_cv_job_description
)
      
from backend.schemas.interview import (
    InterviewRequest,
    InterviewQuestionResponse,
    AnswerRequest,
    EvaluationResponse,
    CreateSessionRequest,
    SessionResponse,
    SubmitAnswerRequest,
    CVJDAnalysisRequest,
)

from backend.services.groq_services import (
    generate_interview_question,
    evaluate_answer,
    generate_followup_question,
)

from backend.services.session_services import (
    create_session,
    get_session,
    add_question,
    add_answer,
    generate_final_report,
)


app = FastAPI(
    title="AI Interview Coach",
    description="AI-powered interview preparation platform",
    version="1.0.0",
)

@app.get("/")
def home():

    return {
        "message": "AI Interview Coach API is running",
        "version": "1.0.0"
    }

@app.post(
    "/generate-question",
    response_model=InterviewQuestionResponse
)
def generate_question(
    request: InterviewRequest
):

    question = generate_interview_question(
        role=request.role,
        difficulty=request.difficulty
    )

    if not question:

        raise HTTPException(
            status_code=500,
            detail="AI failed to generate a question."
        )

    return {
        "role": request.role,
        "difficulty": request.difficulty,
        "question": question
    }

@app.post(
    "/evaluate-answer",
    response_model=EvaluationResponse
)
def evaluate_candidate_answer(
    request: AnswerRequest
):

    evaluation = evaluate_answer(
        role=request.role,
        question=request.question,
        answer=request.answer
    )

    return evaluation

@app.post(
    "/session/create",
    response_model=SessionResponse
)
def start_interview_session(
    request: CreateSessionRequest
):

    session = create_session(
        role=request.role,
        difficulty=request.difficulty,
        total_questions=request.total_questions
    )

    question = generate_interview_question(
        role=request.role,
        difficulty=request.difficulty
    )

    if not question:

        raise HTTPException(
            status_code=500,
            detail="AI failed to generate the first question."
        )

    add_question(
        session["session_id"],
        question
    )

    return {
        "session_id": session["session_id"],
        "role": session["role"],
        "difficulty": session["difficulty"],
        "current_question": session["current_question"],
        "total_questions": session["total_questions"],
        "status": session["status"],
        "question": question
    }


@app.post(
    "/session/answer"
)
def submit_interview_answer(
    request: SubmitAnswerRequest
):

    session = get_session(
        request.session_id
    )

    if not session:

        raise HTTPException(
            status_code=404,
            detail="Interview session not found."
        )

    if not request.answer.strip():

        raise HTTPException(
            status_code=400,
            detail="Answer cannot be empty."
        )

    evaluation = evaluate_answer(
        role=session["role"],
        question=request.question,
        answer=request.answer
    )

    add_answer(
        session_id=request.session_id,
        answer=request.answer,
        evaluation=evaluation
    )
   
    questions_answered = len(
        session["answers"]
    )

    if questions_answered >= session["total_questions"]:

        session["status"] = "completed"

        final_report = generate_final_report(
            request.session_id
        )

        return {
            "status": "completed",
            "evaluation": evaluation,
            "final_report": final_report,
            "message": "Interview completed."
        }

    
    next_question = generate_followup_question(
        role=session["role"],
        previous_question=request.question,
        previous_answer=request.answer,
        difficulty=session["difficulty"]
    )

    if not next_question or not next_question.strip():

        next_question = generate_interview_question(
            role=session["role"],
            difficulty=session["difficulty"]
        )

    if not next_question or not next_question.strip():

        raise HTTPException(
            status_code=500,
            detail="AI failed to generate the next question."
        )
    
    add_question(
        request.session_id,
        next_question
    )

    return {
        "status": "active",
        "evaluation": evaluation,
        "next_question": next_question,
        "question_number": session["current_question"],
        "total_questions": session["total_questions"]
    }


# Getting Final Report

@app.get(
    "/session/{session_id}/report"
)
def get_interview_report(
    session_id: str
):

    session = get_session(
        session_id
    )

    if not session:

        raise HTTPException(
            status_code=404,
            detail="Interview session not found."
        )

    report = generate_final_report(
        session_id
    )

    if not report:

        raise HTTPException(
            status_code=400,
            detail="No evaluation data available."
        )

    return report


# =Uploading Resume

@app.post("/resume/upload")
def upload_resume(file: UploadFile = File(...)
):

    allowed_extensions = {
        ".pdf",
        ".docx"
    }

    extension = os.path.splitext(
        file.filename
    )[1].lower()

    if extension not in allowed_extensions:

        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    upload_directory = "uploads"

    os.makedirs(
        upload_directory,
        exist_ok=True
    )



    file_path = os.path.join(
        upload_directory,
        file.filename
    )

    try:

        with open(
            file_path,
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        resume_text = extract_resume_text(
            file_path
        )

        if not resume_text:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Could not extract text from "
                    "the uploaded CV."
                )
            )
    
        return {
            "filename": file.filename,
            "message": "CV uploaded successfully.",
            "text": resume_text
        }

    except HTTPException:

        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"CV processing failed: {str(e)}"
        )

    finally:

        file.file.close()

#  Uploading Job Description

@app.post("/job-description/upload")
def upload_job_description(
    file: UploadFile = File(...)
):

    allowed_extensions = {
        ".pdf",
        ".docx",
        ".txt"
    }

    extension = os.path.splitext(
        file.filename
    )[1].lower()

    if extension not in allowed_extensions:

        raise HTTPException(
            status_code=400,
            detail=(
                "Only PDF, DOCX, and TXT "
                "files are supported."
            )
        )

    upload_directory = "uploads"

    os.makedirs(
        upload_directory,
        exist_ok=True
    )

    file_path = os.path.join(
        upload_directory,
        file.filename
    )

    try:

        with open(
            file_path,
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        job_description = extract_job_from_description(
            file_path
        )

        if not job_description:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Could not extract text from "
                    "the job description."
                )
            )

        return {
            "filename": file.filename,
            "message": (
                "Job description uploaded successfully."
            ),
            "text": job_description
        }

    except HTTPException:

        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Job description processing "
                f"failed: {str(e)}"
            )
        )

    finally:

        file.file.close()

# CV + JD Analysis

@app.post("/analyze-cv-jd")
def analyze_cv_jd(
    request: CVJDAnalysisRequest
):

    try:
    
        if not request.resume_text.strip():

            raise HTTPException(
                status_code=400,
                detail="CV text is required."
            )


        if not request.job_description.strip():

            raise HTTPException(
                status_code=400,
                detail="Job description is required."
            )
    
        analysis = analyze_cv_job_description(

            resume_text=request.resume_text,

            job_description=request.job_description

        )

        return analysis


    except HTTPException:

        raise


    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"CV-JD analysis failed: {str(e)}"
        )