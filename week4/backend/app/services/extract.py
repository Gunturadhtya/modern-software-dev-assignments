import re


def extract_action_items(text: str) -> list[str]:
    """Return lines that are action items (end with '!' or start with 'TODO:')."""
    lines = [line.strip("- ") for line in text.splitlines() if line.strip()]
    return [line for line in lines if line.endswith("!") or line.lower().startswith("todo:")]


def extract_tags(text: str) -> list[str]:
    """Return all unique #tag tokens found in text, lowercased, without the '#'."""
    return sorted(set(tag.lower() for tag in re.findall(r"#([A-Za-z0-9_]+)", text)))
