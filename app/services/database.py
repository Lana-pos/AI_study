import json
import shutil
from pathlib import Path
from uuid import uuid4
from app.models.retail import (
    StudySession,
    FlashCard,
    QuizAttempt,
    LearningProgress,
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
SEED_FILE = DATA_DIR / "initial_study_data.json"
DB_FILE = DATA_DIR / "study_data.json"


def reset_database():
    """Copies the pristine seed file over the working database file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if SEED_FILE.exists():
        shutil.copy(SEED_FILE, DB_FILE)
        print("🧹 Database reset from initial_study_data.json!")
    else:
        print("⚠️ Warning: initial_study_data.json not found!")
        # Create default structure if seed doesn't exist
        init_db = {
            "study_sessions": {},
            "flashcards": {},
            "quiz_attempts": {},
            "learning_progress": {},
        }
        with open(DB_FILE, "w") as f:
            json.dump(init_db, f, indent=4)


def get_study_sessions() -> dict:
    """Get all study sessions."""
    if not DB_FILE.exists():
        reset_database()

    with open(DB_FILE, "r") as file:
        data = json.load(file)
    return data.get("study_sessions", {})


def get_flashcards_by_topic(topic: str) -> list[dict]:
    """Get all flashcards for a specific topic."""
    if not DB_FILE.exists():
        return []

    with open(DB_FILE, "r") as file:
        data = json.load(file)

    flashcards = data.get("flashcards", {})
    return [
        card for card in flashcards.values() if card.get("topic") == topic
    ]


def save_study_session(session: StudySession) -> str:
    """Save a study session to database."""
    if not DB_FILE.exists():
        reset_database()

    session_id = session.id or str(uuid4())
    session.id = session_id

    with open(DB_FILE, "r") as file:
        data = json.load(file)

    data["study_sessions"][session_id] = session.model_dump(
        mode="json", by_alias=False
    )

    with open(DB_FILE, "w") as file:
        json.dump(data, file, indent=4)

    return session_id


def save_flashcards(flashcards: list[FlashCard]) -> list[str]:
    """Save multiple flashcards to database."""
    if not DB_FILE.exists():
        reset_database()

    card_ids = []
    with open(DB_FILE, "r") as file:
        data = json.load(file)

    for card in flashcards:
        card_id = card.id or str(uuid4())
        card.id = card_id
        data["flashcards"][card_id] = card.model_dump(
            mode="json", by_alias=False
        )
        card_ids.append(card_id)

    with open(DB_FILE, "w") as file:
        json.dump(data, file, indent=4)

    return card_ids


def save_quiz_attempt(attempt: QuizAttempt) -> str:
    """Save a quiz attempt to database."""
    if not DB_FILE.exists():
        reset_database()

    attempt_id = attempt.id or str(uuid4())
    attempt.id = attempt_id

    with open(DB_FILE, "r") as file:
        data = json.load(file)

    data["quiz_attempts"][attempt_id] = attempt.model_dump(
        mode="json", by_alias=False
    )

    with open(DB_FILE, "w") as file:
        json.dump(data, file, indent=4)

    return attempt_id


def save_learning_progress(progress: LearningProgress) -> str:
    """Save learning progress to database."""
    if not DB_FILE.exists():
        reset_database()

    progress_id = progress.id or str(uuid4())
    progress.id = progress_id

    with open(DB_FILE, "r") as file:
        data = json.load(file)

    data["learning_progress"][progress_id] = progress.model_dump(
        mode="json", by_alias=False
    )

    with open(DB_FILE, "w") as file:
        json.dump(data, file, indent=4)

    return progress_id


def get_learning_progress() -> LearningProgress | None:
    """Get the user's overall learning progress."""
    if not DB_FILE.exists():
        return None

    with open(DB_FILE, "r") as file:
        data = json.load(file)

    progress_data = data.get("learning_progress", {})
    if progress_data:
        # Return the most recent progress record
        latest = list(progress_data.values())[-1]
        return LearningProgress(**latest)

    return None
