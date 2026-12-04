
from datetime import datetime
from typing import Any

from src.config import (
    MAX_TRANSCRIPT_CHARS,
    SUPPORTED_SPEAKER_ROLES,
)


class IngestionError(ValueError):
    """Raised when an incoming call record is invalid."""


def ingest_call(record: dict[str, Any]) -> dict[str, Any]:
    """
    Validate an incoming voice-agent call record.

    Returns a copy of the validated record.
    Raises IngestionError if validation fails.
    """

    # 1. Validate input type
    if not isinstance(record, dict):
        raise IngestionError("Call record must be a dictionary.")

    # 2. Validate required fields
    required_fields = ["call_id", "agent_id", "timestamp", "transcript"]

    for field in required_fields:
        if field not in record:
            raise IngestionError(f"Missing required field: {field}")

    # 3. Validate identifiers
    for field in ["call_id", "agent_id"]:
        value = record[field]

        if not isinstance(value, str) or not value.strip():
            raise IngestionError(f"{field} must be a non-empty string.")

    # 4. Validate timestamp
    timestamp = record["timestamp"]

    if not isinstance(timestamp, str):
        raise IngestionError("Timestamp must be a string.")

    try:
        parsed_timestamp = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )
    except ValueError:
        raise IngestionError(
            "Timestamp must use a valid ISO 8601 format."
        ) from None

    if (
        parsed_timestamp.tzinfo is None
        or parsed_timestamp.utcoffset() is None
    ):
        raise IngestionError(
            "Timestamp must include timezone information."
        )

    # 5. Validate transcript
    transcript = record["transcript"]

    if not isinstance(transcript, list) or not transcript:
        raise IngestionError("Transcript must be a non-empty list.")

    total_characters = 0

    for index, message in enumerate(transcript):

        if not isinstance(message, dict):
            raise IngestionError(
                f"Transcript message {index} must be a dictionary."
            )

        speaker = message.get("speaker")
        message_text = message.get("text")

        if (
            not isinstance(speaker, str)
            or speaker not in SUPPORTED_SPEAKER_ROLES
        ):
            raise IngestionError(
                f"Unsupported speaker at message {index}: {speaker}"
            )

        if not isinstance(message_text, str) or not message_text.strip():
            raise IngestionError(
                f"Message {index} must contain non-empty text."
            )

        total_characters += len(message_text)

    # 6. Validate transcript size
    if total_characters > MAX_TRANSCRIPT_CHARS:
        raise IngestionError(
            f"Transcript exceeds the {MAX_TRANSCRIPT_CHARS} character limit."
        )

    # 7. Return a copy without modifying the original record
    validated_record = {
        **record,
        "transcript": [message.copy() for message in transcript],
    }

    return validated_record
