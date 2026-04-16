import os
import json
from dotenv import load_dotenv
from google.cloud import aiplatform
from google.cloud.aiplatform_v1.services.prediction_service import (
    PredictionServiceClient,
)
from google.cloud.aiplatform_v1.types import PredictRequest

from app.models.retail import (
    AssistantResponse,
    FlashCard,
    QuizQuestion,
    QuizAttempt,
    StudySession,
    LearningProgress,
)
from app.services.database import (
    save_study_session,
    save_flashcards,
)

# 1. LOAD THE ENV BEFORE ANYTHING ELSE HAPPENS!
load_dotenv()

PROJECT_ID = os.getenv("PROJECT_ID") or os.getenv("VERTEX_PROJECT_ID")
VERTEX_LOCATION = os.getenv("VERTEX_LOCATION", "europe-west1")
VERTEX_MODEL_ID = os.getenv("VERTEX_MODEL_ID", "text-bison@001")

if not PROJECT_ID:
    raise EnvironmentError(
        "PROJECT_ID or VERTEX_PROJECT_ID is required to use Vertex AI. "
        "Set it in .env or your environment."
    )

aiplatform.init(project=PROJECT_ID, location=VERTEX_LOCATION)
client = PredictionServiceClient()


def _generate_text(prompt: str, max_output_tokens: int = 1024) -> str:
    """Generate text using Vertex AI."""
    endpoint = f"projects/{PROJECT_ID}/locations/{VERTEX_LOCATION}/publishers/google/models/{VERTEX_MODEL_ID}"
    request = PredictRequest(
        endpoint=endpoint,
        instances=[{"prompt": prompt}],
        parameters={"temperature": 0.2, "maxOutputTokens": max_output_tokens},
    )
    response = client.predict(request)
    return response.predictions[0]["content"]


# ---------------------------------------------------------
# AGENT CAPABILITIES
# ---------------------------------------------------------


def explain_topic(topic: str, notes: str | None = None) -> str:
    """
    Explains a topic simply using Vertex AI.

    Args:
        topic: The topic to explain
        notes: Optional user notes to guide the explanation

    Returns:
        Simple explanation of the topic
    """
    prompt = (
        f"Explain the topic '{topic}' in simple, easy-to-understand terms. "
        "Use beginner-friendly examples and avoid jargon. "
    )
    if notes:
        prompt += f"Consider these additional notes: {notes}. "

    return _generate_text(prompt, max_output_tokens=512)


def generate_flashcards(topic: str, num_cards: int = 5) -> list[FlashCard]:
    """
    Generates flashcards for a topic using Vertex AI.

    Args:
        topic: The topic to create flashcards for
        num_cards: Number of flashcards to generate

    Returns:
        List of FlashCard objects
    """
    prompt = (
        f"Create {num_cards} flashcards for the topic '{topic}'. "
        "Format the output as a JSON array with objects containing: "
        '{"question": "...", "answer": "...", '
        '"difficulty": "easy|medium|hard"}. '
        "Make the cards educational and progressively harder."
    )

    try:
        response_text = _generate_text(prompt, max_output_tokens=1024)
        start = response_text.find("[")
        end = response_text.rfind("]") + 1
        json_str = response_text[start:end]
        cards_data = json.loads(json_str)

        flashcards = []
        for card_data in cards_data:
            flashcard = FlashCard(
                id=None,
                topic=topic,
                question=card_data["question"],
                answer=card_data["answer"],
                difficulty=card_data.get("difficulty", "medium"),
                last_reviewed=None,
            )
            flashcards.append(flashcard)

        return flashcards
    except (json.JSONDecodeError, ValueError, KeyError) as e:
        print(f"Error parsing flashcards: {e}")
        return []


def generate_quiz(topic: str, num_questions: int = 5) -> list[QuizQuestion]:
    """
    Generates quiz questions for a topic using Vertex AI.

    Args:
        topic: The topic to create quiz for
        num_questions: Number of questions to generate

    Returns:
        List of QuizQuestion objects
    """
    prompt = (
        f"Create {num_questions} multiple choice quiz questions "
        f"about '{topic}'. Format the output as a JSON array "
        "with objects containing: "
        '{"question": "...", "correct_answer": "...", '
        '"options": ["...", "...", "...", "..."], '
        '"explanation": "..."}. '
        "Provide 4 options total (1 correct, 3 incorrect). "
        "Include a short explanation for why the correct answer is right."
    )

    try:
        response_text = _generate_text(prompt, max_output_tokens=1024)
        start = response_text.find("[")
        end = response_text.rfind("]") + 1
        json_str = response_text[start:end]
        questions_data = json.loads(json_str)

        quiz_questions = []
        for q_data in questions_data:
            quiz_q = QuizQuestion(
                id=None,
                topic=topic,
                question=q_data["question"],
                correct_answer=q_data["correct_answer"],
                options=q_data["options"],
                explanation=q_data["explanation"],
            )
            quiz_questions.append(quiz_q)

        return quiz_questions
    except (json.JSONDecodeError, ValueError, KeyError) as e:
        print(f"Error parsing quiz: {e}")
        return []


def analyze_quiz_performance(
    topic: str, answers: list[tuple[str, str]]
) -> QuizAttempt:
    """
    Analyzes quiz performance and identifies weak areas.

    Args:
        topic: The topic that was quizzed
        answers: List of (correct_answer, user_answer) tuples

    Returns:
        QuizAttempt with score and analysis
    """
    correct_count = sum(
        1 for correct, user in answers if correct.lower() == user.lower()
    )
    total = len(answers)
    score_percentage = (correct_count / total * 100) if total > 0 else 0

    # Identify weak areas
    weak_areas = []
    if score_percentage < 50:
        weak_areas.append(topic)
    elif score_percentage < 75:
        weak_areas.append(f"{topic} (needs review)")

    attempt = QuizAttempt(
        id=None,
        topic=topic,
        questions_asked=total,
        correct_answers=correct_count,
        score_percentage=round(score_percentage, 2),
        weak_areas=weak_areas,
    )

    return attempt


def update_learning_progress(
    new_attempt: QuizAttempt, current_progress: LearningProgress | None = None
) -> LearningProgress:
    """
    Updates learning progress based on quiz attempt.

    Args:
        new_attempt: The new quiz attempt
        current_progress: Current learning progress (optional)

    Returns:
        Updated LearningProgress object
    """
    if current_progress is None:
        current_progress = LearningProgress(id=None)

    # Update stats
    current_progress.total_sessions += 1
    if new_attempt.topic not in current_progress.topics_studied:
        current_progress.topics_studied.append(new_attempt.topic)

    # Update weak areas
    for weak_area in new_attempt.weak_areas:
        clean_topic = weak_area.replace(" (needs review)", "")
        current_progress.weak_areas[clean_topic] = (
            current_progress.weak_areas.get(clean_topic, 0) + 1
        )

    # Update average score
    if current_progress.total_sessions > 0:
        current_progress.average_quiz_score = round(
            (
                current_progress.average_quiz_score
                * (current_progress.total_sessions - 1)
                + new_attempt.score_percentage
            )
            / current_progress.total_sessions,
            2,
        )
    else:
        current_progress.average_quiz_score = new_attempt.score_percentage

    # Update strongest topics
    strong_topics = [
        topic
        for topic in current_progress.topics_studied
        if topic not in current_progress.weak_areas
    ]
    current_progress.strongest_topics = strong_topics

    return current_progress


def get_study_recommendations(
    progress: LearningProgress | None = None,
) -> str:
    """
    Generates study recommendations based on learning progress.

    Args:
        progress: Current learning progress

    Returns:
        Study recommendations as a string
    """
    if progress is None:
        return "Start by choosing a topic and I'll help you learn!"

    recommendations = "📚 **Your Study Recommendations:**\n\n"

    if progress.weak_areas:
        recommendations += "**Topics to Review:**\n"
        for topic, count in sorted(
            progress.weak_areas.items(), key=lambda x: x[1], reverse=True
        ):
            recommendations += f"- {topic} (struggled {count} time(s))\n"

    if progress.strongest_topics:
        recommendations += "\n**Topics You've Mastered:**\n"
        for topic in progress.strongest_topics:
            recommendations += f"- {topic} ✓\n"

    if progress.average_quiz_score > 0:
        score = progress.average_quiz_score
        recommendations += f"\n**Average Quiz Score:** {score}%\n"

    return recommendations


# ---------------------------------------------------------
# STUDY AGENT CONVERSATION
# ---------------------------------------------------------


class StudyAgent:
    """Main study agent that handles user interactions."""

    def __init__(self):
        self.conversation_history = []
        self.current_session: StudySession | None = None
        self.current_quiz_questions: list[QuizQuestion] = []
        self.quiz_answers: list[tuple[str, str]] = []

    def chat(self, user_message: str) -> AssistantResponse:
        """
        Main chat function that processes user messages and returns responses.

        Args:
            user_message: User's message

        Returns:
            AssistantResponse with appropriate content
        """
        # Add user message to history
        self.conversation_history.append(
            {"role": "user", "content": user_message}
        )

        # Create system prompt for the study agent
        system_prompt = (
            "You are a helpful personal study tutor AI. "
            "You help students learn by explaining topics simply, "
            "creating flashcards, and generating quizzes. "
            "When users ask you to explain something or quiz them, "
            "acknowledge the request and provide clear guidance. "
            "Be encouraging and supportive."
        )

        conversation_text = "\n".join(
            f"{message['role'].capitalize()}: {message['content']}"
            for message in self.conversation_history
        )

        assistant_message = _generate_text(
            f"{system_prompt}\n\n{conversation_text}\nAssistant:",
            max_output_tokens=512,
        )

        # Add assistant response to history
        self.conversation_history.append(
            {"role": "assistant", "content": assistant_message}
        )

        # Parse user intent and perform actions
        return self._process_intent(user_message, assistant_message)

    def _process_intent(
        self, user_message: str, assistant_message: str
    ) -> AssistantResponse:
        """
        Processes user intent and performs appropriate actions.

        Args:
            user_message: Original user message
            assistant_message: Vertex AI response

        Returns:
            AssistantResponse with any generated content
        """
        user_lower = user_message.lower()

        response = AssistantResponse(
            message=assistant_message,
            study_session_id=None,
            explanation=None,
            flashcards=None,
            quiz_questions=None,
            quiz_result=None,
            progress_update=None,
        )

        # Check for "explain" intent
        if any(
            word in user_lower
            for word in ["explain", "teach", "learn", "what is"]
        ):
            # Find potential topic
            topic = self._extract_topic(user_message)
            if topic:
                explanation = explain_topic(topic)
                self.current_session = StudySession(
                    id=None,
                    topic=topic,
                    notes=user_message,
                    explanation=explanation,
                )
                session_id = save_study_session(self.current_session)
                response.study_session_id = session_id
                response.explanation = explanation

        # Check for "flashcard" or "card" intent
        if any(
            word in user_lower
            for word in ["flashcard", "cards", "generate cards"]
        ):
            topic = self._extract_topic(user_message)
            if topic:
                flashcards = generate_flashcards(topic)
                if flashcards:
                    save_flashcards(flashcards)
                    response.flashcards = flashcards
                    if self.current_session:
                        self.current_session.flashcards_generated = len(
                            flashcards
                        )

        # Check for "quiz" intent
        if any(word in user_lower for word in ["quiz", "test", "question"]):
            topic = self._extract_topic(user_message)
            if topic:
                self.current_quiz_questions = generate_quiz(topic)
                if self.current_quiz_questions:
                    response.quiz_questions = self.current_quiz_questions
                    self.quiz_answers = []

        # Check for "progress" intent
        if any(
            word in user_lower
            for word in [
                "progress",
                "performance",
                "how am i",
                "statistics",
            ]
        ):
            from app.services.database import get_learning_progress

            progress = get_learning_progress()
            if progress:
                response.progress_update = progress
                response.message += "\n\n" + get_study_recommendations(
                    progress
                )

        return response

    def _extract_topic(self, message: str) -> str | None:
        """
        Extracts the topic from user message (simple heuristic).

        Args:
            message: User message

        Returns:
            Extracted topic or None
        """
        # Simple extraction: look for topic after "about", "on", etc.
        lower_msg = message.lower()
        keywords = ["about ", "on ", "in ", "learn ", "explain "]

        for keyword in keywords:
            if keyword in lower_msg:
                idx = lower_msg.find(keyword)
                potential_topic = message[idx + len(keyword) :].split(" and ")[
                    0
                ]
                # Clean up
                potential_topic = (
                    potential_topic.strip(".,?!\"'").split(" to ")[0].strip()
                )
                if len(potential_topic) > 3:
                    return potential_topic

        # If no keyword found, take last 3-5 words
        words = message.strip(".,?!\"'").split()
        if len(words) >= 2:
            return " ".join(words[-3:])

        return None


# Initialize the study agent
study_agent = StudyAgent()
