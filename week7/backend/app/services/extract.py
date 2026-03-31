import re


ACTION_PREFIX_PATTERN = re.compile(r"^(todo|action|next|follow(?:-|\s)?up)\s*[:\-]\s+.+", re.IGNORECASE)
CHECKBOX_PATTERN = re.compile(r"^(?:[-*]\s*)?\[\s*[xX ]\s*\]\s*(.+)$")
INTENT_PHRASE_PATTERN = re.compile(
    r"\b(need to|must|should|remember to|please|let'?s)\b", re.IGNORECASE
)


def _normalize_line(line: str) -> str:
    stripped = line.strip()
    stripped = re.sub(r"^[-*]\s+", "", stripped)
    checkbox_match = CHECKBOX_PATTERN.match(stripped)
    if checkbox_match:
        stripped = checkbox_match.group(1)
    stripped = re.sub(r"\s+", " ", stripped).strip()
    return stripped


def extract_action_items(text: str) -> list[str]:
    results: list[str] = []
    for raw_line in text.splitlines():
        normalized_line = _normalize_line(raw_line)
        if not normalized_line:
            continue

        lowered = normalized_line.lower()
        if ACTION_PREFIX_PATTERN.match(normalized_line):
            results.append(normalized_line)
            continue

        if CHECKBOX_PATTERN.match(raw_line.strip()):
            results.append(normalized_line)
            continue

        if INTENT_PHRASE_PATTERN.search(normalized_line):
            results.append(normalized_line)
            continue

        if normalized_line.endswith("!") and any(char.isalpha() for char in normalized_line):
            if lowered not in {"ok!", "nice!"}:
                results.append(normalized_line)

    return results


