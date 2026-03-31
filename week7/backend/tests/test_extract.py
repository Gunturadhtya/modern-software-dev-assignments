from backend.app.services.extract import extract_action_items


def test_extract_action_items():
    text = """
    This is a note
    - TODO: write tests
    - ACTION: review PR
    - Ship it!
    Not actionable
    """.strip()
    items = extract_action_items(text)
    assert "TODO: write tests" in items
    assert "ACTION: review PR" in items
    assert "Ship it!" in items


def test_extract_action_items_extended_patterns_and_normalization():
    text = """
    - [ ]   prepare release notes
    * [x] close stale issue
    Next: align API contract
    follow-up: confirm QA signoff
    Please update the docs by noon
    We need to add retry logic
    """.strip()

    items = extract_action_items(text)

    assert "prepare release notes" in items
    assert "close stale issue" in items
    assert "Next: align API contract" in items
    assert "follow-up: confirm QA signoff" in items
    assert "Please update the docs by noon" in items
    assert "We need to add retry logic" in items


def test_extract_action_items_avoids_obvious_false_positives():
    text = """
    
    This is just context.
    12345
    ---
    ok!
    nice!
    """.strip()

    items = extract_action_items(text)

    assert items == []


