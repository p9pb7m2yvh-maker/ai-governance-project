"""PII protection: detect and mask e-mail addresses and phone numbers."""
import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
# Optional +, then 7-15 digits that may be separated by spaces, dots, dashes or brackets.
PHONE_RE = re.compile(r"(?<![\w])\+?\d(?:[\s().\-]?\d){6,14}(?![\w])")


def detect_pii(text: str) -> dict:
    """Return a dict with the number of detected e-mails and phones."""
    emails = EMAIL_RE.findall(text)
    text_wo_email = EMAIL_RE.sub(" ", text)
    phones = PHONE_RE.findall(text_wo_email)
    return {"EMAIL": len(emails), "PHONE": len(phones)}


def mask_pii(text: str):
    """Mask e-mails and phones. Returns (masked_text, detected_counts)."""
    counts = detect_pii(text)
    masked = EMAIL_RE.sub("[EMAIL]", text)
    masked = PHONE_RE.sub("[PHONE]", masked)
    return masked, counts


def has_pii(text: str) -> bool:
    return any(detect_pii(text).values())
