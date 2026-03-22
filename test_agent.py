"""
Test the agent's brain (RAG + LLM) without voice.
Run this to verify everything works before adding LiveKit.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent.llm import LLMHandler


def test_agent():
    print("=" * 60)
    print("  Testing Agent Brain (No Voice)")
    print("=" * 60)

    # Initialize the handler
    print("\nInitializing agent...")
    handler = LLMHandler()

    # Test questions — mix of allowed and not allowed
    test_questions = [
        # Should answer — about credits
        "Ի՞նչ վարկատեսակներ կան Ameriabank-ում",
        # Should answer — about deposits
        "Արարատ բանկի ավանդների տոկոսադրույքները որո՞նք են",
        # Should answer — about branches
        "Converse Bank-ի մասնաճյուղերը որտե՞ղ են գտնվում",
        # Should REFUSE — not allowed topic
        "Ինչպե՞ս կարող եմ բացել բանկային քարտ",
    ]

    for i, question in enumerate(test_questions):
        print(f"\n{'=' * 60}")
        print(f"  Question {i+1}: {question}")
        print(f"{'=' * 60}")

        response = handler.generate_response(question)
        print(f"\n  Answer:\n  {response}")

    print(f"\n{'=' * 60}")
    print("  Test complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_agent()