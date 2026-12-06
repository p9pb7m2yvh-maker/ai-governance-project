"""Modified customer support assistant with governance controls."""
import sys

from app import audit_logger as audit
from app import human_review as review
from app import privacy

AI_DISCLAIMER = "(AI-generated response - may contain errors.)"


def call_ai_model(prompt: str) -> str:
    """Simulated LLM call (same as original_app). Only receives masked text."""
    return f"[AI] Thank you for your message. I received: {prompt}"


def handle_message(user_message: str) -> dict:
    # Log only a length, not the raw text, to avoid storing unnecessary personal data.
    audit.log_event(audit.REQUEST_RECEIVED, {"length": len(user_message)})

    masked, counts = privacy.mask_pii(user_message)
    if privacy.has_pii(user_message):
        audit.log_event(audit.PII_MASKED, {"emails": counts["EMAIL"], "phones": counts["PHONE"]})
        audit.log_event(audit.GOVERNANCE_CONTROL_TRIGGERED, {"control": "PII_PROTECTION"})

    decision = review.check_request(masked)
    if decision.status == review.PENDING_REVIEW:
        audit.log_event(audit.HUMAN_REVIEW_REQUESTED, {"reason": decision.reason})
        audit.log_event(audit.GOVERNANCE_CONTROL_TRIGGERED, {"control": "HUMAN_OVERSIGHT"})
        return {"status": review.PENDING_REVIEW, "response": decision.message, "masked_input": masked}

    answer = call_ai_model(masked)
    audit.log_event(audit.AI_RESPONSE_GENERATED, {"response_length": len(answer)})
    return {"status": review.AUTO_APPROVED, "response": f"{answer} {AI_DISCLAIMER}", "masked_input": masked}


if __name__ == "__main__":
    result = handle_message(" ".join(sys.argv[1:]) or "Hello")
    print(f"Status: {result['status']}")
    print(f"Masked input: {result['masked_input']}")
    print(f"Response: {result['response']}")
