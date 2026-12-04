
import re
from typing import Any


def preprocess_call(
    call_record: dict[str, Any],
) -> dict[str, Any]:
    """
    Create a normalized copy of a call record.

    Original transcript text is preserved in 'original_text'.
    Normalized text is stored in 'normalized_text' for detection.
    """

    processed_record = {
        **call_record,
        "transcript": [],
    }

    for message in call_record["transcript"]:

        original_text = message["text"]

        normalized_text = re.sub(
            r"\s+",
            " ",
            original_text,
        ).strip()

        processed_message = {
            **message,
            "original_text": original_text,
            "normalized_text": normalized_text,
        }

        processed_record["transcript"].append(processed_message)

    return processed_record
