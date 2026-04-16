from fastapi import APIRouter
from pydantic import BaseModel
from app.services.agent import study_agent

router = APIRouter(prefix="/assistant")


class UserQuery(BaseModel):
    message: str


class StudyRequest(BaseModel):
    topic: str
    notes: str | None = None


class QuizSubmission(BaseModel):
    answers: list[str]


@router.get("/welcome")
async def welcome_message():
    """Returns a welcome message for the study agent."""
    return {
        "message": (
            "Welcome to Personal Study Agent! 📚\n"
            "I'm your AI tutor. I can help you by:\n"
            "1. Explaining topics simply\n"
            "2. Creating flashcards for practice\n"
            "3. Generating quizzes to test your knowledge\n"
            "4. Tracking your learning progress\n\n"
            "Try saying: 'Explain neural networks and quiz me!'"
        )
    }


@router.post("/chat")
async def chat_with_tutor(query: UserQuery):
    """
    Main chat endpoint for interacting with the study agent.

    Args:
        query: User's message

    Returns:
        AssistantResponse with explanation, flashcards, or quiz
    """
    response = study_agent.chat(query.message)
    return response.model_dump(mode="json", exclude_none=True)


@router.post("/explain")
async def explain_topic(request: StudyRequest):
    """
    Endpoint to get an explanation of a topic.

    Args:
        request: StudyRequest with topic and optional notes

    Returns:
        Explanation of the topic
    """
    from app.services.agent import explain_topic

    explanation = explain_topic(request.topic, request.notes)
    return {"topic": request.topic, "explanation": explanation}


@router.post("/flashcards")
async def generate_flashcards(request: StudyRequest):
    """
    Endpoint to generate flashcards for a topic.

    Args:
        request: StudyRequest with topic

    Returns:
        List of generated flashcards
    """
    from app.services.agent import generate_flashcards
    from app.services.database import save_flashcards

    flashcards = generate_flashcards(request.topic, num_cards=5)
    if flashcards:
        card_ids = save_flashcards(flashcards)
        return {
            "topic": request.topic,
            "count": len(flashcards),
            "cards": [card.model_dump(mode="json") for card in flashcards],
            "card_ids": card_ids,
        }
    return {"topic": request.topic, "count": 0, "cards": []}


@router.post("/quiz")
async def generate_quiz(request: StudyRequest):
    """
    Endpoint to generate a quiz for a topic.

    Args:
        request: StudyRequest with topic

    Returns:
        List of quiz questions
    """
    from app.services.agent import generate_quiz

    questions = generate_quiz(request.topic, num_questions=5)
    if questions:
        study_agent.current_quiz_questions = questions
        return {
            "topic": request.topic,
            "count": len(questions),
            "questions": [q.model_dump(mode="json") for q in questions],
        }
    return {"topic": request.topic, "count": 0, "questions": []}


@router.post("/quiz/submit")
async def submit_quiz(submission: QuizSubmission):
    """
    Endpoint to submit quiz answers and get results.

    Args:
        submission: User's answers to quiz questions

    Returns:
        Quiz results with score and analysis
    """
    from app.services.agent import analyze_quiz_performance

    if not study_agent.current_quiz_questions:
        return {"error": "No active quiz"}

    # Build answer pairs
    answers = []
    for i, user_answer in enumerate(submission.answers):
        if i < len(study_agent.current_quiz_questions):
            correct = study_agent.current_quiz_questions[i].correct_answer
            answers.append((correct, user_answer))

    # Analyze performance
    attempt = analyze_quiz_performance(
        study_agent.current_quiz_questions[0].topic, answers
    )

    return attempt.model_dump(mode="json")


@router.get("/progress")
async def get_learning_progress():
    """
    Endpoint to get the user's learning progress.

    Returns:
        Learning progress statistics
    """
    from app.services.database import get_learning_progress
    from app.services.agent import get_study_recommendations

    progress = get_learning_progress()
    if progress:
        return {
            "progress": progress.model_dump(mode="json"),
            "recommendations": get_study_recommendations(progress),
        }
    return {"progress": None, "recommendations": "Start learning!"}
