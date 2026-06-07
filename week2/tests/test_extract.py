import os
import pytest

from ..app.services.extract import extract_action_items

from typing import List

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def any_item_contains(items: List[str], *keywords: str) -> bool:
    """Return True if any item in *items* contains ALL of *keywords* (case-insensitive)."""
    lowered_items = [i.lower() for i in items]
    return any(all(kw.lower() in item for kw in keywords) for item in lowered_items)


# ---------------------------------------------------------------------------
# Original test — kept intact
# ---------------------------------------------------------------------------


def test_extract_bullets_and_checkboxes():
    text = """
    Notes from meeting:
    - [ ] Set up database
    * implement API extract endpoint
    1. Write tests
    Some narrative sentence.
    """.strip()
    items = extract_action_items(text)
    assert any_item_contains(items, "database"), f"Expected a database setup item, got: {items}"
    assert any_item_contains(items, "api") or any_item_contains(
        items, "endpoint"
    ), f"Expected an API/endpoint item, got: {items}"
    assert any_item_contains(items, "test"), f"Expected a write-tests item, got: {items}"


# ---------------------------------------------------------------------------
# Provided testcase — military memo with implicit prose tasks
# ---------------------------------------------------------------------------


def test_extract_implicit_tasks_from_prose():
    """Tasks embedded in commanding prose with no bullet points."""
    text = """
    Dear Private Ryan,
    I have to go report at the command center, so do your usual tasks. I will not accept ANY EXCUSES!!!
    Truck 9939 oil tank needs a refill. Truck 9949 needs a look at the engine. The engine sound seemed unusual.
    Now when you see this, GET MOVING!!!
    Sergeant Max
    """.strip()

    items = extract_action_items(text)

    assert len(items) >= 2, f"Expected at least 2 action items, got: {items}"
    assert any_item_contains(
        items, "9939"
    ), f"Expected an item about Truck 9939 (oil/refill), got: {items}"
    assert any_item_contains(
        items, "9949"
    ), f"Expected an item about Truck 9949 (engine), got: {items}"


# ---------------------------------------------------------------------------
# Generated testcase 1 — email with mixed bullets and prose
# ---------------------------------------------------------------------------


def test_extract_mixed_bullets_and_prose_email():
    """Realistic work e-mail: some tasks in bullets, one buried in prose."""
    text = """
    Hi everyone,
 
    Quick update before the weekend. The client confirmed the deadline is Friday,
    so we need to move fast. Lisa, can you take care of the staging deployment?
 
    Remaining items:
    - Update the README with the new environment variables
    - Fix the broken pagination on the search results page
    - Send the invoice to accounting
 
    Also, don't forget that Tom is waiting on the API credentials.
 
    Thanks
    """.strip()

    items = extract_action_items(text)

    assert len(items) >= 4, f"Expected at least 4 action items, got: {items}"
    assert any_item_contains(items, "readme"), f"Expected README update item, got: {items}"
    assert any_item_contains(items, "pagination"), f"Expected pagination fix item, got: {items}"
    assert any_item_contains(items, "invoice"), f"Expected invoice item, got: {items}"
    assert any_item_contains(items, "api", "credentials") or any_item_contains(
        items, "tom"
    ), f"Expected API credentials / Tom item, got: {items}"


# ---------------------------------------------------------------------------
# Generated testcase 2 — grocery / errand note with sub-details
# ---------------------------------------------------------------------------


def test_extract_errand_note_with_sub_details():
    """Short personal note where sub-details should be merged into the parent item."""
    text = """
    Before you head out:
    * Pick up the dry cleaning. The ticket is on the fridge.
    * Buy milk — we need at least 2 litres.
    - Call the landlord about the leaky faucet in the bathroom.
    """.strip()

    items = extract_action_items(text)

    assert len(items) >= 3, f"Expected at least 3 action items, got: {items}"
    assert any_item_contains(items, "dry cleaning"), f"Expected dry-cleaning item, got: {items}"
    assert any_item_contains(items, "milk"), f"Expected milk item, got: {items}"
    assert any_item_contains(items, "landlord") or any_item_contains(
        items, "faucet"
    ), f"Expected landlord/faucet item, got: {items}"


# ---------------------------------------------------------------------------
# Generated testcase 3 — text with already-completed items that must be excluded
# ---------------------------------------------------------------------------


def test_exclude_completed_items():
    """Completed tasks (marked or stated as done) must NOT appear in output."""
    text = """
    Project status:
    - [x] Deploy to staging         <- already done
    - [x] Write unit tests          <- already done
    - [ ] Schedule user interviews
    - [ ] Update onboarding docs
    I've already sent the invoices, so that's off the list.
    """.strip()

    items = extract_action_items(text)

    # Pending items must be present
    assert any_item_contains(
        items, "interview"
    ), f"Expected 'schedule user interviews' item, got: {items}"
    assert any_item_contains(items, "onboarding") or any_item_contains(
        items, "docs"
    ), f"Expected 'update onboarding docs' item, got: {items}"

    # Completed items must NOT appear
    assert not any_item_contains(
        items, "staging"
    ), f"'Deploy to staging' is done and should be excluded, got: {items}"
    assert not any_item_contains(
        items, "unit test"
    ), f"'Write unit tests' is done and should be excluded, got: {items}"
    assert not any_item_contains(
        items, "invoice"
    ), f"'Send invoices' is done and should be excluded, got: {items}"


# ---------------------------------------------------------------------------
# Generated testcase 4 — purely informational text with no action items
# ---------------------------------------------------------------------------


def test_no_action_items_in_informational_text():
    """Purely factual/informational text should yield no action items."""
    text = """
    The Eiffel Tower was completed in 1889 and stands 330 metres tall.
    It was designed by Gustave Eiffel and attracts millions of visitors each year.
    Paris is the capital of France.
    """.strip()

    items = extract_action_items(text)

    assert items == [], f"Expected no action items from informational text, got: {items}"
