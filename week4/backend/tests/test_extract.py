from backend.app.services.extract import extract_action_items, extract_tags

# ---------------------------------------------------------------------------
# extract_action_items
# ---------------------------------------------------------------------------


def test_extract_action_items_basic():
    text = "This is a note\n- TODO: write tests\n- Ship it!\nNot actionable"
    items = extract_action_items(text)
    assert "TODO: write tests" in items
    assert "Ship it!" in items


def test_extract_action_items_case_insensitive_todo():
    text = "todo: lower case\nTODO: upper case"
    items = extract_action_items(text)
    assert len(items) == 2


def test_extract_action_items_empty_text():
    assert extract_action_items("") == []


def test_extract_action_items_no_matches():
    assert extract_action_items("Just a plain note with nothing actionable") == []


def test_extract_action_items_excludes_non_matching():
    text = "Not actionable\nAlso not actionable"
    assert extract_action_items(text) == []


# ---------------------------------------------------------------------------
# extract_tags
# ---------------------------------------------------------------------------


def test_extract_tags_basic():
    tags = extract_tags("This is #urgent and #backend work")
    assert "urgent" in tags
    assert "backend" in tags


def test_extract_tags_deduplicates():
    tags = extract_tags("#bug #bug #bug")
    assert tags == ["bug"]


def test_extract_tags_lowercased():
    tags = extract_tags("#BUG #Bug")
    assert tags == ["bug"]


def test_extract_tags_empty_text():
    assert extract_tags("") == []


def test_extract_tags_no_tags():
    assert extract_tags("no hashtags here") == []


def test_extract_tags_with_numbers_and_underscores():
    tags = extract_tags("#task_1 #week2")
    assert "task_1" in tags
    assert "week2" in tags
