
import json
import re
from pathlib import Path
from typing import Any

from src.config import POLICY_FILE


class PolicyLoadError(RuntimeError):
    """Raised when the policy configuration cannot be loaded."""


def load_policies() -> list[dict[str, Any]]:
    """Load and validate enabled policies from the JSON configuration."""

    try:
        with Path(POLICY_FILE).open("r", encoding="utf-8") as file:
            data = json.load(file)

    except (OSError, json.JSONDecodeError) as error:
        raise PolicyLoadError(
            f"Unable to load policy configuration: {error}"
        ) from error

    if not isinstance(data, dict):
        raise PolicyLoadError(
            "Policy configuration must be a JSON object."
        )

    policies = data.get("policies")

    if not isinstance(policies, list):
        raise PolicyLoadError("'policies' must be a list.")

    enabled_policies = []
    seen_policy_ids = set()

    for index, policy in enumerate(policies):

        if not isinstance(policy, dict):
            raise PolicyLoadError(
                f"Policy at index {index} must be an object."
            )

        required_fields = [
            "policy_id",
            "name",
            "category",
            "severity",
            "enabled",
            "applies_to",
            "detection_phrases",
        ]

        for field in required_fields:
            if field not in policy:
                raise PolicyLoadError(
                    f"Policy at index {index} is missing '{field}'."
                )

        policy_id = policy["policy_id"]

        if not isinstance(policy_id, str) or not policy_id.strip():
            raise PolicyLoadError(
                f"Policy at index {index} has an invalid policy_id."
            )

        if policy_id in seen_policy_ids:
            raise PolicyLoadError(
                f"Duplicate policy ID: {policy_id}"
            )

        seen_policy_ids.add(policy_id)

        if not isinstance(policy["enabled"], bool):
            raise PolicyLoadError(
                f"Policy {policy_id} has an invalid enabled value."
            )

        if not isinstance(policy["applies_to"], list):
            raise PolicyLoadError(
                f"Policy {policy_id} has invalid applies_to."
            )

        if not all(
            isinstance(role, str)
            and role in {"customer", "agent", "system"}
            for role in policy["applies_to"]
        ):
            raise PolicyLoadError(
                f"Policy {policy_id} contains an unsupported speaker role."
            )

        if not isinstance(policy["detection_phrases"], list):
            raise PolicyLoadError(
                f"Policy {policy_id} has invalid detection_phrases."
            )

        if not all(
            isinstance(phrase, str) and phrase.strip()
            for phrase in policy["detection_phrases"]
        ):
            raise PolicyLoadError(
                f"Policy {policy_id} contains an invalid detection phrase."
            )

        if policy["enabled"]:
            enabled_policies.append(policy)

    return enabled_policies


def _find_evidence(
    text: str,
    detection_phrases: list[str],
) -> list[str]:
    """
    Find configured phrases using case-insensitive whole-phrase matching.

    Ignore matches preceded by common negation expressions
    within the same sentence.
    """

    normalized_text = re.sub(r"\s+", " ", text.casefold())

    sentences = re.split(r"[.!?;]+", normalized_text)

    matched_phrases = []

    negation_pattern = re.compile(
        r"\b(?:never|not|don't|do not|won't|will not|"
        r"wouldn't|would not|cannot|can't)\b"
        r"(?:\s+\w+){0,5}\s*$"
    )

    for phrase in detection_phrases:

        normalized_phrase = re.sub(
            r"\s+",
            " ",
            phrase.casefold()
        )

        phrase_pattern = re.compile(
            r"(?<!\w)"
            + re.escape(normalized_phrase)
            + r"(?!\w)"
        )

        for sentence in sentences:

            matches = phrase_pattern.finditer(sentence)

            for match in matches:

                preceding_text = sentence[:match.start()]

                # Ignore a phrase if a common negation
                # expression immediately precedes it.
                if negation_pattern.search(preceding_text):
                    continue

                matched_phrases.append(phrase)
                break

            if phrase in matched_phrases:
                break

    return matched_phrases


def detect_violations(
    call_record: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Detect configured policy phrases in a validated call record.

    Returns findings with policy details and transcript evidence.
    """

    policies = load_policies()
    findings = []

    for policy in policies:

        for message_index, message in enumerate(
            call_record["transcript"]
        ):

            speaker = message["speaker"]
            message_text = message["text"]

            if speaker not in policy["applies_to"]:
                continue

            matched_phrases = _find_evidence(
                message_text,
                policy["detection_phrases"],
            )

            if not matched_phrases:
                continue

            findings.append({
                "call_id": call_record["call_id"],
                "agent_id": call_record["agent_id"],
                "policy_id": policy["policy_id"],
                "policy_name": policy["name"],
                "category": policy["category"],
                "severity": policy["severity"],
                "speaker": speaker,
                "message_index": message_index,
                "evidence": message_text,
                "matched_actions": matched_phrases,
                "detection_method": "deterministic_phrase_match",
            })

    return findings
