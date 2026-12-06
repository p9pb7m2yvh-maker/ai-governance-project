"""ORIGINAL (unmodified) customer support assistant - no governance controls.

Local substitute for a GitHub project (no network access was available).
The "AI model" is a simulated function so the demo runs offline.
"""


def call_ai_model(prompt: str) -> str:
    """Simulated LLM call. In a real app this would be an API request."""
    return f"[AI] Thank you for your message. I received: {prompt}"


def handle_message(user_message: str) -> str:
    # The raw user message (including any email / phone) goes straight to the model.
    return call_ai_model(user_message)


if __name__ == "__main__":
    import sys
    print(handle_message(" ".join(sys.argv[1:]) or "Hello"))
