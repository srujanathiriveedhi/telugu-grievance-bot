def ask_clarification(question: str) -> dict:
    return {
        "status":   "clarification_needed",
        "question": question
    }