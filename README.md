# AI Governance Project (Lab 7)

Customer-support assistant with governance controls: PII masking (`app/privacy.py`), human oversight (`app/human_review.py`), audit logging (`app/audit_logger.py`).
`original_app/` is the version without controls (local substitute for a GitHub project, see report).

## Run
    python3 -m original_app.chatbot "Contact me at john@example.com"   # before
    python3 -m app.main "Contact me at john@example.com or +123456789"  # after
    python3 -m app.main "Should this customer receive a loan?"          # PENDING_REVIEW
    cat logs/audit.log
    python3 -m unittest discover -s tests -t . -v

## Publish to GitHub
    git init && git add . && git commit -m "Lab 7"
    git branch -M main
    git remote add origin https://github.com/<your-login>/ai-governance-project.git
    git push -u origin main
Then open the Actions tab: workflow "Governance Checks" runs automatically.

## Demo failure
Rename tests/test_privacy.py assertion or delete governance/risk-register.csv, push, show red run; restore and push again.
