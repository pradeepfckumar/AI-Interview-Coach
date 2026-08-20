import streamlit as st
import requests


# Configuration 

API_URL = "http://127.0.0.1:8000"

ANALYSIS_API_URL = f"{API_URL}/analyze-cv-jd"

st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="🎯",
    layout="wide"
)

# Uploading Resume

st.header("📄 Upload Your CV")

uploaded_cv = st.file_uploader(
    "Upload your CV",
    type=["pdf", "docx"],
    help="Upload your CV in PDF or DOCX format."
)

if uploaded_cv:

    if st.button(
        "📤 Upload & Analyze CV",
        use_container_width=True,
        type="primary"
    ):

        try:

            # ------------------------------------------------
            # Prepare file
            # ------------------------------------------------

            files = {
                "file": (
                    uploaded_cv.name,
                    uploaded_cv.getvalue(),
                    uploaded_cv.type or "application/octet-stream"
                )
            }


            # ------------------------------------------------
            # Send CV to FastAPI
            # ------------------------------------------------

            response = requests.post(
                f"{API_URL}/resume/upload",
                files=files,
                timeout=120
            )


            # ------------------------------------------------
            # Successful response
            # ------------------------------------------------

            if response.status_code == 200:

                data = response.json()


                # Save extracted CV information

                st.session_state.resume_text = (
                    data.get("text", "")
                )

                st.session_state.resume_filename = (
                    data.get(
                        "filename",
                        uploaded_cv.name
                    )
                )


                st.success(
                    "✅ CV uploaded and processed successfully!"
                )


                # ------------------------------------------------
                # Extracted CV text
                # ------------------------------------------------

                st.subheader(
                    "📋 Extracted CV Text"
                )

                st.text_area(
                    "Resume Content",
                    value=st.session_state.resume_text,
                    height=400,
                    disabled=True
                )


            # ------------------------------------------------
            # Validation error
            # ------------------------------------------------

            elif response.status_code == 422:

                st.error(
                    "❌ FastAPI rejected the uploaded CV."
                )

                st.code(
                    response.text
                )


            # ------------------------------------------------
            # Server error
            # ------------------------------------------------

            elif response.status_code >= 500:

                st.error(
                    "❌ FastAPI encountered a server error."
                )

                st.code(
                    response.text
                )


            # ------------------------------------------------
            # Other errors
            # ------------------------------------------------

            else:

                st.error(
                    f"❌ CV upload failed. "
                    f"Status code: {response.status_code}"
                )

                st.code(
                    response.text
                )


        # ====================================================
        # CONNECTION ERROR
        # ====================================================

        except requests.exceptions.ConnectionError as e:

            st.error(
                "❌ Could not connect to FastAPI."
            )

            st.code(
                f"Trying to connect to:\n"
                f"{API_URL}/resume/upload\n\n"
                f"Error:\n{str(e)}"
            )


        # ====================================================
        # TIMEOUT
        # ====================================================

        except requests.exceptions.Timeout:

            st.error(
                "⏳ FastAPI took too long to process the CV."
            )


        # ====================================================
        # OTHER ERROR
        # ====================================================

        except Exception as e:

            st.error(
                f"❌ Unexpected error: {str(e)}"
            )


# ============================================================
# SESSION STATE
# ============================================================

DEFAULTS = {
    "session_id": None,
    "question": None,
    "question_number": 0,
    "total_questions": 5,
    "evaluation": None,
    "final_report": None,
    "interview_completed": False,
    "role": None,
    "difficulty": None,
    "resume_text": "",
    "job_description_filename": "",
    "cv_analysis": None,
}


for key, value in DEFAULTS.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def reset_interview():

    for key, value in DEFAULTS.items():
        st.session_state[key] = value


def get_question_number(data):

    """
    Supports both possible backend field names:
    current_question
    question_number
    """

    if data.get("current_question") is not None:
        return data["current_question"]

    if data.get("question_number") is not None:
        return data["question_number"]

    return None


# ============================================================
# HEADER
# ============================================================

st.title("🎯 AI Interview Coach")

st.caption(
    "Practice technical interviews with an AI-powered interviewer."
)

st.divider()


# ============================================================
# START INTERVIEW
# ============================================================

if st.session_state.session_id is None:

    st.header("🚀 Start Your Interview")

    col1, col2 = st.columns(2)

    with col1:

        role = st.text_input(
            "Interview Role",
            placeholder="e.g. AI/ML Engineer"
        )

    with col2:

        difficulty = st.selectbox(
            "Difficulty Level",
            [
                "Beginner",
                "Intermediate",
                "Advanced"
            ]
        )

    total_questions = st.slider(
        "Number of Questions",
        min_value=1,
        max_value=20,
        value=5
    )

    st.info(
        "💡 The AI will generate questions based on your role "
        "and difficulty level."
    )

    if st.button(
        "🚀 Start Interview",
        use_container_width=True,
        type="primary"
    ):

        if not role.strip():

            st.warning(
                "Please enter an interview role."
            )

        else:

            payload = {
                "role": role.strip(),
                "difficulty": difficulty,
                "total_questions": int(total_questions)
            }

            try:

                response = requests.post(
                    f"{API_URL}/session/create",
                    json=payload,
                    timeout=120
                )

                # ------------------------------------------------
                # SUCCESS
                # ------------------------------------------------

                if response.status_code == 200:

                    data = response.json()

                    # Debug information
                    # Remove later if everything works.
                    # st.json(data)

                    session_id = data.get("session_id")

                    question = data.get("question")

                    question_number = get_question_number(data)

                    total = data.get(
                        "total_questions",
                        total_questions
                    )

                    if not session_id:

                        st.error(
                            "FastAPI did not return session_id."
                        )

                        st.json(data)

                    elif not question:

                        st.error(
                            "FastAPI did not return question."
                        )

                        st.json(data)

                    elif question_number is None:

                        st.error(
                            "FastAPI did not return "
                            "current_question or question_number."
                        )

                        st.json(data)

                    else:

                        st.session_state.session_id = session_id

                        st.session_state.question = question

                        st.session_state.question_number = int(
                            question_number
                        )

                        st.session_state.total_questions = int(
                            total
                        )

                        st.session_state.role = role.strip()

                        st.session_state.difficulty = difficulty

                        st.session_state.evaluation = None

                        st.session_state.final_report = None

                        st.session_state.interview_completed = False

                        st.rerun()

                # ------------------------------------------------
                # VALIDATION ERROR
                # ------------------------------------------------

                elif response.status_code == 422:

                    st.error(
                        "❌ FastAPI rejected the request."
                    )

                    st.code(
                        response.text
                    )

                # ------------------------------------------------
                # SERVER ERROR
                # ------------------------------------------------

                elif response.status_code >= 500:

                    st.error(
                        "❌ FastAPI returned a server error."
                    )

                    st.code(
                        response.text
                    )

                # ------------------------------------------------
                # OTHER ERROR
                # ------------------------------------------------

                else:

                    st.error(
                        f"Request failed with status code "
                        f"{response.status_code}"
                    )

                    st.code(
                        response.text
                    )

            except requests.exceptions.ConnectionError:

                st.error(
                    "❌ Could not connect to FastAPI.\n\n"
                    "Make sure your FastAPI server is running."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "⏳ FastAPI request timed out."
                )

            except Exception as e:

                st.error(
                    f"❌ Unexpected error: {str(e)}"
                )


# ============================================================
# INTERVIEW IN PROGRESS
# ============================================================

elif not st.session_state.interview_completed:

    # --------------------------------------------------------
    # Interview Information
    # --------------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Role",
            st.session_state.role
        )

    with col2:

        st.metric(
            "Difficulty",
            st.session_state.difficulty
        )

    with col3:

        st.metric(
            "Question",
            f"{st.session_state.question_number}/"
            f"{st.session_state.total_questions}"
        )

    # --------------------------------------------------------
    # Progress
    # --------------------------------------------------------

    progress = (
        st.session_state.question_number /
        st.session_state.total_questions
    )

    progress = min(
        max(progress, 0.0),
        1.0
    )

    st.progress(progress)

    st.divider()

    # --------------------------------------------------------
    # Question
    # --------------------------------------------------------

    st.subheader(
        f"💬 Question {st.session_state.question_number}"
    )

    st.info(
        st.session_state.question
    )

    # --------------------------------------------------------
    # Answer
    # --------------------------------------------------------

    st.subheader("✍️ Your Answer")

    answer = st.text_area(
        "Write your answer below:",
        height=250,
        placeholder=(
            "Explain your approach clearly. "
            "Use examples where possible..."
        ),
        label_visibility="collapsed"
    )

    # --------------------------------------------------------
    # Submit Answer
    # --------------------------------------------------------

    if st.button(
        "📤 Submit Answer",
        use_container_width=True,
        type="primary"
    ):

        if not answer.strip():

            st.warning(
                "Please enter your answer before submitting."
            )

        else:

            payload = {
                "session_id": st.session_state.session_id,
                "question": st.session_state.question,
                "answer": answer.strip()
            }

            try:

                response = requests.post(
                    f"{API_URL}/session/answer",
                    json=payload,
                    timeout=120
                )

                # ------------------------------------------------
                # SUCCESS
                # ------------------------------------------------

                if response.status_code == 200:

                    data = response.json()

                    st.write("DEBUG - FastAPI Response:")
                    st.json(data)

                    # Save evaluation
                    st.session_state.evaluation = data.get(
                        "evaluation"
                    )

                    # ------------------------------------------------
                    # INTERVIEW COMPLETED
                    # ------------------------------------------------

                    if data.get("status") == "completed":

                        st.session_state.interview_completed = True

                        # --------------------------------------------
                        # Get final report
                        # --------------------------------------------

                        report_response = requests.get(
                            f"{API_URL}/session/"
                            f"{st.session_state.session_id}/report",
                            timeout=60
                        )

                        if report_response.status_code == 200:

                            report_data = report_response.json()

                            if "error" in report_data:

                                st.error(
                                    report_data["error"]
                                )

                            else:

                                st.session_state.final_report = (
                                    report_data
                                )

                        else:

                            st.error(
                                "Interview completed, but "
                                "the final report could not "
                                "be loaded."
                            )

                            st.code(
                                report_response.text
                            )

                        st.rerun()

                    # ------------------------------------------------
                    # NEXT QUESTION
                    # ------------------------------------------------

                    else:

                        next_question = data.get(
                            "next_question"
                        )

                        next_question_number = (
                            get_question_number(data)
                        )

                        if not next_question:

                            st.error(
                                "FastAPI did not return "
                                "the next question."
                            )

                            st.json(data)

                        elif next_question_number is None:

                            st.error(
                                "FastAPI did not return "
                                "the next question number."
                            )

                            st.json(data)

                        else:

                            st.session_state.question = (
                                next_question
                            )

                            st.session_state.question_number = int(
                                next_question_number
                            )

                            # Clear previous evaluation
                            st.session_state.evaluation = None

                            st.rerun()

                # ------------------------------------------------
                # VALIDATION ERROR
                # ------------------------------------------------

                elif response.status_code == 422:

                    st.error(
                        "❌ Invalid answer request."
                    )

                    st.code(
                        response.text
                    )

                # ------------------------------------------------
                # SERVER ERROR
                # ------------------------------------------------

                elif response.status_code >= 500:

                    st.error(
                        "❌ FastAPI server error."
                    )

                    st.code(
                        response.text
                    )

                # ------------------------------------------------
                # OTHER ERROR
                # ------------------------------------------------

                else:

                    st.error(
                        f"Request failed with status code "
                        f"{response.status_code}"
                    )

                    st.code(
                        response.text
                    )

            except requests.exceptions.ConnectionError:

                st.error(
                    "❌ Could not connect to FastAPI."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "⏳ Request timed out."
                )

            except Exception as e:

                st.error(
                    f"❌ Unexpected error: {str(e)}"
                )


# ============================================================
# FINAL REPORT
# ============================================================

else:

    st.header("🏆 Interview Completed!")

    st.success(
        "Great job! Your AI interview has been completed."
    )

    report = st.session_state.final_report

    # --------------------------------------------------------
    # Report
    # --------------------------------------------------------

    if report:

        st.subheader("📊 Performance Summary")

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:

            st.metric(
                "Overall",
                f"{report.get('overall_score', 0)}/10"
            )

        with col2:

            st.metric(
                "Technical",
                f"{report.get('technical_accuracy', 0)}/10"
            )

        with col3:

            st.metric(
                "Relevance",
                f"{report.get('relevance', 0)}/10"
            )

        with col4:

            st.metric(
                "Communication",
                f"{report.get('communication', 0)}/10"
            )

        with col5:

            st.metric(
                "Completeness",
                f"{report.get('completeness', 0)}/10"
            )

        st.divider()

        # ----------------------------------------------------
        # Interview Information
        # ----------------------------------------------------

        col1, col2, col3 = st.columns(3)

        with col1:

            st.write("**Role**")

            st.write(
                report.get(
                    "role",
                    st.session_state.role
                )
            )

        with col2:

            st.write("**Difficulty**")

            st.write(
                report.get(
                    "difficulty",
                    st.session_state.difficulty
                )
            )

        with col3:

            st.write("**Questions**")

            st.write(
                report.get(
                    "total_questions",
                    st.session_state.total_questions
                )
            )

        st.divider()

        # ----------------------------------------------------
        # Strengths
        # ----------------------------------------------------

        st.subheader("💪 Your Strengths")

        strengths = list(
            dict.fromkeys(
                report.get("strengths", [])
            )
        )

        if strengths:

            for strength in strengths:

                st.success(
                    f"✅ {strength}"
                )

        else:

            st.write(
                "No strengths recorded."
            )

        # ----------------------------------------------------
        # Weaknesses
        # ----------------------------------------------------

        st.subheader(
            "⚠️ Areas for Improvement"
        )

        weaknesses = list(
            dict.fromkeys(
                report.get("weaknesses", [])
            )
        )

        if weaknesses:

            for weakness in weaknesses:

                st.warning(
                    f"• {weakness}"
                )

        else:

            st.write(
                "No major weaknesses recorded."
            )

        # ----------------------------------------------------
        # Feedback
        # ----------------------------------------------------

        if report.get("feedback"):

            st.subheader("💡 Overall Feedback")

            st.write(
                report["feedback"]
            )

    else:

        st.warning(
            "Interview completed, but the final report "
            "was not returned by the backend."
        )

    # --------------------------------------------------------
    # New Interview
    # --------------------------------------------------------

    st.divider()

    if st.button(
        "🔄 Start New Interview",
        use_container_width=True,
        type="primary"
    ):

        reset_interview()

        st.rerun()


# ============================================================
# JOB DESCRIPTION
# ============================================================

st.divider()

st.header("💼 Job Description")

job_description_file = st.file_uploader(
    "Upload Job Description",
    type=["pdf", "docx", "txt"],
    help="Upload the job description in PDF, DOCX, or TXT format.",
    key="job_description_uploader"
)


if job_description_file:

    if st.button(
        "📤 Upload Job Description",
        use_container_width=True
    ):

        try:

            files = {
                "file": (
                    job_description_file.name,
                    job_description_file.getvalue(),
                    job_description_file.type
                )
            }

            response = requests.post(
                f"{API_URL}/job-description/upload",
                files=files,
                timeout=120
            )

            if response.status_code == 200:

                data = response.json()

                st.session_state.job_description = data[
                    "text"
                ]

                st.session_state.job_description_filename = data[
                    "filename"
                ]

                st.success(
                    "✅ Job Description uploaded successfully!"
                )

                st.text_area(
                    "Extracted Job Description",
                    data["text"],
                    height=300
                )

            else:

                st.error(
                    "Job Description upload failed."
                )

                st.code(
                    response.text
                )

        except requests.exceptions.ConnectionError:

            st.error(
                "❌ Could not connect to FastAPI."
            )

        except requests.exceptions.Timeout:

            st.error(
                "⏳ Request timed out."
            )

        except Exception as e:

            st.error(
                f"❌ Unexpected error: {str(e)}"
            )


st.subheader("📝 Or Paste Job Description")

manual_jd = st.text_area(
    "Paste the Job Description",
    height=250,
    placeholder=(
        "Paste the complete job description here..."
    ),
    key="manual_job_description"
)


if st.button(
    "💾 Use Pasted Job Description",
    use_container_width=True
):

    if not manual_jd.strip():

        st.warning(
            "Please paste a job description first."
        )

    else:

        st.session_state.job_description = (
            manual_jd.strip()
        )

        st.session_state.job_description_filename = (
            "Pasted Job Description"
        )

        st.success(
            "✅ Job Description saved!"
        )

# ============================================================
# CV + JOB DESCRIPTION ANALYSIS
# ============================================================

st.divider()

st.header("📄 CV vs Job Description Analysis")

st.write(
    "Analyze how well your CV matches a specific job description."
)


# ------------------------------------------------------------
# CV TEXT
# ------------------------------------------------------------

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""


if "job_description_text" not in st.session_state:
    st.session_state.job_description_text = ""


resume_text = st.session_state.get(
    "resume_text"
) or ""

# ------------------------------------------------------------
# JOB DESCRIPTION
# ------------------------------------------------------------

job_description = st.text_area(
    "📋 Job Description",
    value=st.session_state.job_description_text,
    height=300,
    placeholder=(
        "Paste the complete job description here..."
    )
)


st.session_state.job_description_text = job_description


# ------------------------------------------------------------
# CV PREVIEW
# ------------------------------------------------------------

if resume_text:

    with st.expander(
        "📄 View Extracted CV Text"
    ):

        st.text(
            resume_text
        )

else:

    st.info(
        "Please upload your CV first."
    )


# ------------------------------------------------------------
# ANALYZE BUTTON
# ------------------------------------------------------------

if st.button(
    "🎯 Analyze CV vs Job Description",
    use_container_width=True,
    type="primary"
):

    if not resume_text.strip():

        st.warning(
            "Please upload your CV first."
        )

    elif not job_description.strip():

        st.warning(
            "Please enter the Job Description."
        )

    else:

        with st.spinner(
            "🤖 AI is analyzing your CV against the Job Description..."
        ):

            try:

                payload = {
                    "resume_text": resume_text,
                    "job_description": job_description
                }


                response = requests.post(
                    ANALYSIS_API_URL,
                    json=payload,
                    timeout=120
                )


                if response.status_code == 200:

                    analysis = response.json()

                    st.session_state.cv_analysis = analysis


                else:

                    st.error(
                        "❌ CV-JD analysis failed."
                    )

                    st.code(
                        response.text
                    )


            except requests.exceptions.ConnectionError:

                st.error(
                    "❌ Could not connect to FastAPI."
                )


            except requests.exceptions.Timeout:

                st.error(
                    "⏳ Analysis request timed out."
                )


            except Exception as e:

                st.error(
                    f"❌ Unexpected error: {str(e)}"
                )


# ============================================================
# DISPLAY ANALYSIS
# ============================================================

if st.session_state.get("cv_analysis"):

    analysis = st.session_state.cv_analysis


    st.divider()

    st.header("📊 CV Analysis Results")


    # --------------------------------------------------------
    # SCORE
    # --------------------------------------------------------

    st.subheader("🎯 Match Scores")


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "Overall Match",
            f"{analysis.get('match_score', 0)}%"
        )


    with col2:

        st.metric(
            "Experience Match",
            f"{analysis.get('experience_match', 0)}%"
        )


    with col3:

        st.metric(
            "Skills Match",
            f"{analysis.get('skills_match', 0)}%"
        )


    # --------------------------------------------------------
    # PROGRESS
    # --------------------------------------------------------

    st.progress(
        min(
            max(
                analysis.get(
                    "match_score",
                    0
                ) / 100,
                0
            ),
            1
        )
    )


    st.divider()


    # --------------------------------------------------------
    # MATCHING SKILLS
    # --------------------------------------------------------

    st.subheader(
        "✅ Matching Skills"
    )

    matching_skills = analysis.get(
        "matching_skills",
        []
    )


    if matching_skills:

        for skill in matching_skills:

            st.success(
                f"✓ {skill}"
            )

    else:

        st.write(
            "No matching skills identified."
        )


    # --------------------------------------------------------
    # MISSING SKILLS
    # --------------------------------------------------------

    st.subheader(
        "⚠️ Missing Skills"
    )

    missing_skills = analysis.get(
        "missing_skills",
        []
    )


    if missing_skills:

        for skill in missing_skills:

            st.warning(
                f"• {skill}"
            )

    else:

        st.success(
            "No major missing skills identified."
        )


    # --------------------------------------------------------
    # STRENGTHS
    # --------------------------------------------------------

    st.subheader(
        "💪 Candidate Strengths"
    )

    strengths = analysis.get(
        "candidate_strengths",
        []
    )


    for strength in strengths:

        st.write(
            f"✅ {strength}"
        )


    # --------------------------------------------------------
    # SKILL GAPS
    # --------------------------------------------------------

    st.subheader(
        "📚 Skill Gaps"
    )

    skill_gaps = analysis.get(
        "skill_gaps",
        []
    )


    for gap in skill_gaps:

        st.write(
            f"• {gap}"
        )


    # --------------------------------------------------------
    # RECOMMENDATIONS
    # --------------------------------------------------------

    st.subheader(
        "💡 Recommendations"
    )

    recommendations = analysis.get(
        "recommendations",
        []
    )


    for recommendation in recommendations:

        st.info(
            recommendation
        )


    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    st.subheader(
        "📝 AI Summary"
    )

    st.write(
        analysis.get(
            "summary",
            "No summary available."
        )
    )