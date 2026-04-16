from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class FlashCard(BaseModel):
    id: str | None = Field(None, description="Unique identifier")
    topic: str = Field(description="Topic the flashcard covers")
    question: str = Field(description="Question on the flashcard")
    answer: str = Field(description="Answer to the question")
    difficulty: DifficultyLevel = Field(default=DifficultyLevel.MEDIUM)
    correct_count: int = Field(
        default=0, description="Number of times answered correctly"
    )
    incorrect_count: int = Field(
        default=0, description="Number of times answered incorrectly"
    )
    created_at: datetime = Field(default_factory=datetime.now)
    last_reviewed: datetime | None = Field(
        None, description="Last time this card was reviewed"
    )


class QuizQuestion(BaseModel):
    id: str | None = Field(None, description="Unique identifier")
    topic: str = Field(description="Topic the question covers")
    question: str = Field(description="The quiz question")
    correct_answer: str = Field(description="The correct answer")
    options: list[str] = Field(description="Multiple choice options")
    explanation: str = Field(description="Explanation of the correct answer")


class QuizAttempt(BaseModel):
    id: str | None = Field(None, description="Unique identifier")
    topic: str = Field(description="Topic being quizzed on")
    questions_asked: int = Field(description="Number of questions asked")
    correct_answers: int = Field(description="Number of correct answers")
    score_percentage: float = Field(description="Percentage score (0-100)")
    weak_areas: list[str] = Field(
        default=[], description="Topics the user struggled with"
    )
    created_at: datetime = Field(default_factory=datetime.now)


class StudySession(BaseModel):
    id: str | None = Field(None, description="Unique identifier")
    topic: str = Field(description="Topic being studied")
    notes: str | None = Field(None, description="User's notes or input")
    explanation: str | None = Field(
        None, description="AI-generated explanation"
    )
    flashcards_generated: int = Field(default=0)
    quiz_attempts: list[QuizAttempt] = Field(default=[])
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class LearningProgress(BaseModel):
    id: str | None = Field(None, description="Unique identifier")
    total_sessions: int = Field(default=0)
    topics_studied: list[str] = Field(default=[])
    average_quiz_score: float = Field(default=0.0)
    weak_areas: dict[str, int] = Field(
        default={}, description="Topic to struggle count mapping"
    )
    strongest_topics: list[str] = Field(default=[])
    last_updated: datetime = Field(default_factory=datetime.now)


class AssistantResponse(BaseModel):
    message: str = Field(
        description="Your conversational response to the user."
    )
    study_session_id: str | None = Field(
        None, description="ID of the study session if created"
    )
    explanation: str | None = Field(
        None, description="Simple explanation of the topic"
    )
    flashcards: list[FlashCard] | None = Field(
        None, description="Generated flashcards"
    )
    quiz_questions: list[QuizQuestion] | None = Field(
        None, description="Generated quiz questions"
    )
    quiz_result: QuizAttempt | None = Field(
        None, description="Result of quiz attempt"
    )
    progress_update: LearningProgress | None = Field(
        None, description="User's learning progress"
    )
