"""
Examples of using the Personal Study Agent in different ways.
Run this script to see various examples of agent capabilities.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from app.services.agent import (
    study_agent,
    explain_topic,
    generate_flashcards,
    generate_quiz,
)

sys.path.insert(0, str(Path(__file__).parent))

load_dotenv()

if not os.getenv("PROJECT_ID") or not os.getenv(
    "GOOGLE_APPLICATION_CREDENTIALS"
):
    print(
        "❌ Please set PROJECT_ID and GOOGLE_APPLICATION_CREDENTIALS in .env file"
    )
    sys.exit(1)


def example_1_simple_explanation():
    """Example 1: Get a simple explanation of a topic."""
    print("\n" + "=" * 60)
    print("Example 1: Simple Explanation")
    print("=" * 60)

    topic = "photosynthesis"
    print(f"\n📖 Explaining: {topic}\n")

    explanation = explain_topic(topic)
    print(explanation)


def example_2_flashcards_for_learning():
    """Example 2: Generate flashcards for a topic."""
    print("\n" + "=" * 60)
    print("Example 2: Generate Flashcards")
    print("=" * 60)

    topic = "quantum mechanics"
    print(f"\n🎴 Generating flashcards for: {topic}\n")

    flashcards = generate_flashcards(topic, num_cards=3)

    if flashcards:
        for i, card in enumerate(flashcards, 1):
            print(f"\nCard {i}:")
            print(f"  Question: {card.question}")
            print(f"  Answer: {card.answer}")
            print(f"  Difficulty: {card.difficulty}")


def example_3_quiz_yourself():
    """Example 3: Take a quiz on a topic."""
    print("\n" + "=" * 60)
    print("Example 3: Quiz Yourself")
    print("=" * 60)

    topic = "photosynthesis"
    print(f"\n📝 Generating quiz for: {topic}\n")

    questions = generate_quiz(topic, num_questions=2)

    if questions:
        print(f"Generated {len(questions)} questions:\n")
        for i, q in enumerate(questions, 1):
            print(f"Q{i}: {q.question}")
            for j, opt in enumerate(q.options, 1):
                print(f"  {j}. {opt}")
            print(f"  ➡️  Correct: {q.correct_answer}")
            print(f"  ℹ️  {q.explanation}\n")


def example_4_chat_based_learning():
    """Example 4: Natural conversation with the agent."""
    print("\n" + "=" * 60)
    print("Example 4: Chat-Based Learning")
    print("=" * 60)

    conversations = [
        "Teach me about gravity in simple terms",
        "Create some flashcards for gravity",
    ]

    for msg in conversations:
        print(f"\n👤 You: {msg}")
        response = study_agent.chat(msg)
        print(f"🤖 Agent: {response.message}")

        if response.explanation:
            print(f"\n📖 Explanation:\n{response.explanation}")

        if response.flashcards:
            print(f"\n🎴 Generated {len(response.flashcards)} flashcards")


def example_5_track_progress():
    """Example 5: Track learning progress."""
    print("\n" + "=" * 60)
    print("Example 5: Track Learning Progress")
    print("=" * 60)

    from app.services.database import get_learning_progress
    from app.services.agent import get_study_recommendations

    progress = get_learning_progress()
    if progress:
        print("\n📊 Your Learning Progress:")
        print(f"  Total Sessions: {progress.total_sessions}")
        print(f"  Topics Studied: {progress.topics_studied}")
        print(f"  Average Score: {progress.average_quiz_score}%")
        print(f"  Weak Areas: {progress.weak_areas}")

        print("\n" + get_study_recommendations(progress))
    else:
        print("\n📊 No progress data yet. Start studying to track progress!")


def main():
    """Run all examples."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print(
        "║" + "  🎓 PERSONAL STUDY AGENT - USAGE EXAMPLES  ".center(58) + "║"
    )
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")

    try:
        example_1_simple_explanation()
        example_2_flashcards_for_learning()
        example_3_quiz_yourself()
        example_4_chat_based_learning()
        example_5_track_progress()

        print("\n" + "=" * 60)
        print("✅ All examples completed successfully!")
        print("=" * 60 + "\n")

    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback

        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
