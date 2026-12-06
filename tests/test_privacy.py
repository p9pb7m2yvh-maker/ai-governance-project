import unittest

from app.privacy import detect_pii, has_pii, mask_pii


class TestPrivacy(unittest.TestCase):
    def test_email_detected_and_masked(self):
        masked, counts = mask_pii("Write to john@example.com please")
        self.assertEqual(counts["EMAIL"], 1)
        self.assertIn("[EMAIL]", masked)
        self.assertNotIn("john@example.com", masked)

    def test_phone_detected_and_masked(self):
        masked, counts = mask_pii("Call +123456789 now")
        self.assertEqual(counts["PHONE"], 1)
        self.assertIn("[PHONE]", masked)
        self.assertNotIn("123456789", masked)

    def test_formatted_phone(self):
        masked, _ = mask_pii("Phone: +7 (727) 123-45-67")
        self.assertIn("[PHONE]", masked)

    def test_example_from_assignment(self):
        masked, _ = mask_pii("My name is John. Contact me at john@example.com or +123456789.")
        self.assertEqual(masked, "My name is John. Contact me at [EMAIL] or [PHONE].")

    def test_no_pii_unchanged(self):
        text = "How do I reset my order? I have 3 items."
        masked, counts = mask_pii(text)
        self.assertEqual(masked, text)
        self.assertFalse(has_pii(text))
        self.assertEqual(detect_pii(text), {"EMAIL": 0, "PHONE": 0})

    def test_masked_text_reaches_model(self):
        from unittest.mock import patch
        from app import main
        seen = []
        with patch.object(main, "call_ai_model", side_effect=lambda p: seen.append(p) or "ok"), \
             patch.object(main.audit, "log_event"):
            main.handle_message("Mail me at a@b.com or +123456789")
        self.assertEqual(seen, ["Mail me at [EMAIL] or [PHONE]"])


if __name__ == "__main__":
    unittest.main()
