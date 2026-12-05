
import re

from src.policy_engine.rules import RULES


NEGATION_PATTERN = re.compile(
    r"\b(?:not|never|cannot|can't|isn't|aren't|won't|no longer)\b"
    r"(?:\W+\w+){0,3}\W*$",
    re.IGNORECASE
)


def is_negated(text, start):
    prefix = text[max(0, start - 60):start]
    return bool(NEGATION_PATTERN.search(prefix))


def evaluate_transcript(transcript: str):
    if not isinstance(transcript, str) or not transcript.strip():
        return []

    normalized_text = transcript.lower()
    violations = []

    for rule in RULES:
        for keyword in rule["keywords"]:
            for match in re.finditer(re.escape(keyword), normalized_text):
                if is_negated(normalized_text, match.start()):
                    continue

                violations.append({
                    "rule_id": rule["id"],
                    "rule_name": rule["name"],
                    "severity": rule["severity"],
                    "evidence": keyword
                })
                break

            else:
                continue

            break

    return violations
