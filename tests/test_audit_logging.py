import os
import tempfile
import unittest
from unittest.mock import patch

from app import audit_logger as audit


class TestAuditLogging(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "audit.log")

    def test_event_has_timestamp_and_type(self):
        audit.log_event(audit.REQUEST_RECEIVED, {"length": 5}, log_file=self.path)
        ev = audit.read_events(self.path)[0]
        self.assertEqual(ev["event_type"], audit.REQUEST_RECEIVED)
        self.assertIn("timestamp", ev)

    def test_secrets_not_stored(self):
        audit.log_event("TEST", {"password": "hunter2", "api_key": "sk-123", "note": "token=abc123"},
                        log_file=self.path)
        content = open(self.path, encoding="utf-8").read()
        for secret in ("hunter2", "sk-123", "abc123"):
            self.assertNotIn(secret, content)

    def test_full_flow_records_required_events(self):
        from app import main
        with patch.object(audit, "LOG_FILE", self.path):
            main.handle_message("Contact me at john@example.com")
            main.handle_message("Should this customer receive a loan?")
        types = {e["event_type"] for e in audit.read_events(self.path)}
        for required in (audit.REQUEST_RECEIVED, audit.PII_MASKED, audit.HUMAN_REVIEW_REQUESTED,
                         audit.AI_RESPONSE_GENERATED, audit.GOVERNANCE_CONTROL_TRIGGERED):
            self.assertIn(required, types)

    def test_raw_pii_not_in_log(self):
        from app import main
        with patch.object(audit, "LOG_FILE", self.path):
            main.handle_message("Contact me at john@example.com or +123456789")
        content = open(self.path, encoding="utf-8").read()
        self.assertNotIn("john@example.com", content)
        self.assertNotIn("123456789", content)


if __name__ == "__main__":
    unittest.main()
