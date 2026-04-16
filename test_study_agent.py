"""
Test script for Personal Study Agent
Demonstrates all capabilities of the study agent
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

load_dotenv()

# Verify Vertex AI configuration is set
if not os.getenv("PROJECT_ID") or not os.getenv(
    "GOOGLE_APPLICATION_CREDENTIALS"
):
    print(
        "❌ ERROR: PROJECT_ID or GOOGLE_APPLICATION_CREDENTIALS not set in .env file"
    )
    print(
        "Please set up your .env file with your Google Cloud project and gcloud.json path"
    )
    sys.exit(1)

from app.services.agent import (
    study_agent,
    explain_topic,
    generate_flashcards,
    generate_quiz,
)
from app.services.database import reset_database, get_learning_progress


def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_database_reset():
    """Test database initialization."""
    print_section("Testing Database Reset")
    try:
        reset_database()
        print("✅ Database reset successful!")
        return True
    except Exception as e:
        print(f"❌ Database reset failed: {e}")
        return False


def test_topic_explanation():
    """Test topic explanation capability."""
    print_section("Testing Topic Explanation")
    try:
        topic = "photosynthesis"
        print(f"📖 Explaining: {topic}\n")
        explanation = explain_topic(topic)
        print(f"Explanation:\n{explanation}\n")
        print("✅ Topic explanation successful!")
        return True
    except Exception as e:
        print(f"❌ Topic explanation failed: {e}")
        return False


def test_flashcard_generation():
    """Test flashcard generation."""
    print_section("Testing Flashcard Generation")
    try:
        topic = "mitochondria"
        print(f"🎴 Generating flashcards for: {topic}\n")
        flashcards = generate_flashcards(topic, num_cards=3)

        if flashcards:
            print(f"Generated {len(flashcards)} flashcards:\n")
            for i, card in enumerate(flashcards, 1):
                print(f"Card {i}:")
                print(f"  Q: {card.question}")
                print(f"  A: {card.answer}")
                print(f"  Difficulty: {card.difficulty}\n")
            print("✅ Flashcard generation successful!")
            return True
        else:
            print("❌ No flashcards generated")
            return False
    except Exception as e:
        print(f"❌ Flashcard generation failed: {e}")
        return False


def test_quiz_generation():
    """Test quiz generation."""
    print_section("Testing Quiz Generation")
    try:
        topic = "DNA structure"
        print(f"📝 Generating quiz for: {topic}\n")
        questions = generate_quiz(topic, num_questions=2)

        if questions:
            print(f"Generated {len(questions)} quiz questions:\n")
            for i, q in enumerate(questions, 1):
                print(f"Question {i}: {q.question}")
                print("Options:")
                for j, opt in enumerate(q.options, 1):
                    print(f"  {j}. {opt}")
                print(f"Correct Answer: {q.correct_answer}")
                print(f"Explanation: {q.explanation}\n")
            print("✅ Quiz generation successful!")
            return True
        else:
            print("❌ No questions generated")
            return False
    except Exception as e:
        print(f"❌ Quiz generation failed: {e}")
        return False


def test_chat_interaction():
    """Test main chat functionality."""
    print_section("Testing Chat Interaction")
    try:
        test_messages = [
            "Explain gravity",
            "Create flashcards for gravity",
            "Quiz me on gravity",
        ]

        for msg in test_messages:
            print(f"User: {msg}")
            response = study_agent.chat(msg)
            print(f"Agent: {response.message}\n")

        print("✅ Chat interaction successful!")
        return True
    except Exception as e:
        print(f"❌ Chat interaction failed: {e}")
        return False


def test_learning_progress():
    """Test learning progress tracking."""
    print_section("Testing Learning Progress")
    try:
        progress = get_learning_progress()
        if progress:
            print("📊 Current Learning Progress:")
            print(f"  Total Sessions: {progress.total_sessions}")
            print(f"  Topics Studied: {progress.topics_studied}")
            print(f"  Average Quiz Score: {progress.average_quiz_score}%")
            print(f"  Weak Areas: {progress.weak_areas}")
            print(f"  Strongest Topics: {progress.strongest_topics}\n")
            print("✅ Learning progress retrieval successful!")
        else:
            print("ℹ️  No learning progress data yet (first time user)")
        return True
    except Exception as e:
        print(f"❌ Learning progress failed: {e}")
        return False


def run_all_tests():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  🎓 PERSONAL STUDY AGENT - TEST SUITE  ".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")

    results = {
        "Database Reset": test_database_reset(),
        "Topic Explanation": test_topic_explanation(),
        "Flashcard Generation": test_flashcard_generation(),
        "Quiz Generation": test_quiz_generation(),
        "Chat Interaction": test_chat_interaction(),
        "Learning Progress": test_learning_progress(),
    }

    # Print summary
    print_section("Test Summary")
    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:.<40} {status}")

    print(f"\n{'='*60}")
    print(f"Overall: {passed}/{total} tests passed")
    print(f"{'='*60}\n")

    if passed == total:
        print("🎉 All tests passed! The study agent is ready to use.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
