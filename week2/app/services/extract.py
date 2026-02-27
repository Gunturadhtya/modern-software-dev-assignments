from __future__ import annotations

import os
import re
from typing import List
import json
from typing import Any
from ollama import chat
from dotenv import load_dotenv

load_dotenv()

BULLET_PREFIX_PATTERN = re.compile(r"^\s*([-*•]|\d+\.)\s+")
KEYWORD_PREFIXES = (
    "todo:",
    "action:",
    "next:",
)


def _is_action_line(line: str) -> bool:
    stripped = line.strip().lower()
    if not stripped:
        return False
    if BULLET_PREFIX_PATTERN.match(stripped):
        return True
    if any(stripped.startswith(prefix) for prefix in KEYWORD_PREFIXES):
        return True
    if "[ ]" in stripped or "[todo]" in stripped:
        return True
    return False


def extract_action_items(text: str) -> List[str]:
    lines = text.splitlines()
    extracted: List[str] = []
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if _is_action_line(line):
            cleaned = BULLET_PREFIX_PATTERN.sub("", line)
            cleaned = cleaned.strip()
            # Trim common checkbox markers
            cleaned = cleaned.removeprefix("[ ]").strip()
            cleaned = cleaned.removeprefix("[todo]").strip()
            extracted.append(cleaned)
    # Fallback: if nothing matched, heuristically split into sentences and pick imperative-like ones
    if not extracted:
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        for sentence in sentences:
            s = sentence.strip()
            if not s:
                continue
            if _looks_imperative(s):
                extracted.append(s)
    # Deduplicate while preserving order
    seen: set[str] = set()
    unique: List[str] = []
    for item in extracted:
        lowered = item.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        unique.append(item)
    return unique

def _looks_imperative(sentence: str) -> bool:
    words = re.findall(r"[A-Za-z']+", sentence)
    if not words:
        return False
    first = words[0]
    # Crude heuristic: treat these as imperative starters
    imperative_starters = {
        "add",
        "create",
        "implement",
        "fix",
        "update",
        "write",
        "check",
        "verify",
        "refactor",
        "document",
        "design",
        "investigate",
    }
    return first.lower() in imperative_starters


def extract_action_items_llm(text: str) -> List[str]:
    """Use an LLM (via Ollama) to extract action items from *text*.

    The function will attempt to prompt the model to emit a **JSON array of
    strings**.  We strip/parse the response and return a list of extracted
    items.  If anything goes wrong (invalid JSON, network error, etc.) we
    gracefully fall back to the heuristic ``extract_action_items`` defined
    earlier in this module.

    The model to use can be overridden with the ``OLLAMA_MODEL`` environment
    variable; by default we pick a relatively small local model so unit tests
    and development don't require a ton of resources.
    """

    # guard against trivial input early
    if not text or not text.strip():
        return []

    model = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

    # instruct the model to return a plain JSON array with no surrounding
    # prose; the structured output docs linked in the assignment encourage
    # exactly this style.
    system_prompt = (
        "You are a helpful assistant that reads meeting notes or free-form text "
        "and returns a JSON array containing any action items you find.  Output "
        "*only* the JSON array, with no additional explanation.  Each element "
        "should be a short string describing one action item."
    )

    user_prompt = f"Extract action items from the following text:\n\n{text.strip()}"

    try:
        response = chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            options={"temperature": 0.0},
        )
        content = response.message.content.strip()
    except Exception:  # network problems, missing model, etc.
        # fall back to heuristic method
        return extract_action_items(text)

    # parse JSON; the model might include noise before/after the array so we
    # try a few strategies.
    try:
        items = json.loads(content)
    except Exception:
        # attempt to extract the first [...] block
        m = re.search(r"\[.*\]", content, flags=re.DOTALL)
        if m:
            try:
                items = json.loads(m.group(0))
            except Exception:
                items = None
        else:
            items = None

    if isinstance(items, list):
        # ensure everything is stringified
        string_items = [str(i) for i in items]
        # if the LLM returned an empty list it's often more useful to fall
        # back to the deterministic heuristics rather than propagate an
        # empty result.  This avoids the situation where the model simply
        # replies ``[]`` (which can happen for short/bland input) and the
        # user sees nothing despite the heuristics being able to find
        # obvious bullet points.
        if not string_items:
            return extract_action_items(text)
        return string_items

    # if parsing failed, fall back to the heuristic extractor
    return extract_action_items(text)
