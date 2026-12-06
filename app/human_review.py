"""Human oversight: route sensitive requests to a (simulated) human reviewer."""
import re
from dataclasses import dataclass

PENDING_REVIEW = "PENDING_REVIEW"
AUTO_APPROVED = "AUTO_APPROVED"

REVIEW_MESSAGE = "This request requires human review."

# Conditions that trigger human review (financial / credit / legal / account decisions).
TRIGGER_PATTERNS = [
    r"\bloan\b", r"\bcredit\b", r"\bmortgage\b", r"\brefund\b",
    r"\bapprove\b", r"\bapproval\b", r"\bfraud\b", r"\blegal\b",
    r"\blawsuit\b", r"\bterminate\b", r"\bclose (my|the|this) account\b",
    r"\bdiscipline\b", r"\bfire\b.*\bemployee\b",
]
_COMPILED = [re.compile(p, re.IGNORECASE) for p in TRIGGER_PATTERNS]

# Simulated review queue (in-memory). A real system would use a ticketing tool.
REVIEW_QUEUE = []


@dataclass
class ReviewResult:
    status: str
    reason: str = ""
    message: str = ""


def requires_human_review(text: str) -> bool:
    return any(p.search(text) for p in _COMPILED)


def check_request(text: str) -> ReviewResult:
    """Return PENDING_REVIEW for sensitive requests, otherwise AUTO_APPROVED."""
    for p in _COMPILED:
        m = p.search(text)
        if m:
            REVIEW_QUEUE.append({"request": text, "trigger": m.group(0), "status": PENDING_REVIEW})
            return ReviewResult(PENDING_REVIEW, f"trigger: {m.group(0)}", REVIEW_MESSAGE)
    return ReviewResult(AUTO_APPROVED)
