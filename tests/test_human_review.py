import unittest

from app.human_review import AUTO_APPROVED, PENDING_REVIEW, check_request, requires_human_review


class TestHumanReview(unittest.TestCase):
    def test_loan_request_pending(self):
        r = check_request("Should this customer receive a loan?")
        self.assertEqual(r.status, PENDING_REVIEW)
        self.assertEqual(r.message, "This request requires human review.")

    def test_other_sensitive_requests(self):
        for text in ["Please approve my refund", "I want to report fraud", "Increase my credit limit"]:
            self.assertTrue(requires_human_review(text), text)

    def test_normal_request_not_reviewed(self):
        self.assertEqual(check_request("What are your opening hours?").status, AUTO_APPROVED)

    def test_no_ai_answer_for_pending(self):
        from unittest.mock import patch
        from app import main
        with patch.object(main, "call_ai_model") as model, patch.object(main.audit, "log_event"):
            res = main.handle_message("Should this customer receive a loan?")
        self.assertEqual(res["status"], PENDING_REVIEW)
        model.assert_not_called()


if __name__ == "__main__":
    unittest.main()
