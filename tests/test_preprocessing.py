
import unittest

from src.preprocessing import preprocess_call


class TestPreprocessing(unittest.TestCase):

    def test_normalizes_extra_whitespace(self):
        call = {
            "call_id": "CALL-001",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "  Hello    customer.  ",
                }
            ],
        }

        result = preprocess_call(call)

        self.assertEqual(
            result["transcript"][0]["normalized_text"],
            "Hello customer.",
        )

    def test_preserves_original_text(self):
        original_text = "  Please   provide your password.  "

        call = {
            "call_id": "CALL-002",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": original_text,
                }
            ],
        }

        result = preprocess_call(call)

        self.assertEqual(
            result["transcript"][0]["original_text"],
            original_text,
        )

    def test_does_not_modify_original_record(self):
        call = {
            "call_id": "CALL-003",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "  Hello   there. ",
                }
            ],
        }

        original_text = call["transcript"][0]["text"]

        preprocess_call(call)

        self.assertEqual(
            call["transcript"][0]["text"],
            original_text,
        )

        self.assertNotIn(
            "normalized_text",
            call["transcript"][0],
        )

    def test_preserves_speaker_and_message_metadata(self):
        call = {
            "call_id": "CALL-004",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "  Hello   there. ",
                    "message_id": "MSG-001",
                }
            ],
        }

        result = preprocess_call(call)
        message = result["transcript"][0]

        self.assertEqual(message["speaker"], "agent")
        self.assertEqual(message["message_id"], "MSG-001")

    def test_handles_multiple_messages(self):
        call = {
            "call_id": "CALL-005",
            "transcript": [
                {"speaker": "agent", "text": " Hello   there. "},
                {"speaker": "customer", "text": " I need   help. "},
            ],
        }

        result = preprocess_call(call)

        self.assertEqual(len(result["transcript"]), 2)
        self.assertEqual(
            result["transcript"][0]["normalized_text"],
            "Hello there.",
        )
        self.assertEqual(
            result["transcript"][1]["normalized_text"],
            "I need help.",
        )


if __name__ == "__main__":
    unittest.main()
